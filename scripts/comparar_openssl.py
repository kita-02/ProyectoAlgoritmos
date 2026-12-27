"""Comparación de rendimiento con OpenSSL (biblioteca cryptography) para RSA-2048.

Uso (desde la raíz del repositorio):
    python scripts/comparar_openssl.py                 # 5 repeticiones, semilla 2026
    python scripts/comparar_openssl.py --rep 9

Mide, con la misma clave y los mismos mensajes, la mediana de:
  * generar la clave (rsa_edu con criba frente a OpenSSL);
  * la primitiva RSADP: c^d mod n directo, por TCR y por TCR + ventana (rsa_edu),
    frente al descifrado de OpenSSL sin relleno;
  * cifrar y descifrar con RSAES-OAEP SHA-256 (rsa_edu.oaep frente a OpenSSL).
Antes de medir, cada resultado se verifica contra el de OpenSSL.

Salida: resultados/openssl/comparacion.csv y comparacion.md, y metadatos.json.
Requiere la biblioteca cryptography (pip install cryptography).
"""
from __future__ import annotations

import argparse
import json
import platform
import random
import statistics
import sys
import time
from datetime import datetime
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "src"))

from rsa_edu import __version__  # noqa: E402
from rsa_edu.oaep import cifrar_oaep, descifrar_oaep  # noqa: E402
from rsa_edu.rsa import descifrar, descifrar_crt, generar_claves_aleatorias  # noqa: E402


def mediana_ms(f, rep: int) -> float:
    f()                                          # calentamiento
    tiempos = []
    for _ in range(rep):
        t0 = time.perf_counter()
        f()
        tiempos.append((time.perf_counter() - t0) * 1000)
    return statistics.median(tiempos)


def comparar(rep: int = 5, semilla: int = 2026, bits: int = 2048) -> list[dict]:
    from cryptography.hazmat.primitives import hashes
    from cryptography.hazmat.primitives.asymmetric import padding, rsa

    rng = random.Random(semilla)
    par = generar_claves_aleatorias(bits, rng=rng)
    pub, priv = par.publica, par.privada
    clave = rsa.RSAPrivateNumbers(priv.p, priv.q, priv.d, priv.dp, priv.dq, priv.qinv,
                                  rsa.RSAPublicNumbers(pub.e, pub.n)).private_key()
    oaep = padding.OAEP(mgf=padding.MGF1(algorithm=hashes.SHA256()),
                        algorithm=hashes.SHA256(), label=None)
    msg = b"Grupo 6 - Algoritmos Avanzados - UNSAAC"
    ct_ossl = clave.public_key().encrypt(msg, oaep)
    c = int.from_bytes(ct_ossl, "big")

    # Verificaciones antes de medir: los mismos resultados que OpenSSL
    m_ref = pow(c, priv.d, pub.n)
    assert descifrar(c, priv) == descifrar_crt(c, priv) == descifrar_crt(c, priv, True) == m_ref
    assert clave.decrypt(cifrar_oaep(msg, pub), oaep) == msg
    assert descifrar_oaep(ct_ossl, priv) == msg

    filas: list[dict] = []

    def fila(operacion: str, alternativa: str, ms: float, ref: float | None) -> None:
        filas.append({"operacion": operacion, "alternativa": alternativa,
                      "ms_mediana": round(ms, 3),
                      "veces_openssl": round(ms / ref, 1) if ref else 1.0})

    rep_claves = max(3, rep // 2 + 1)
    ref = mediana_ms(lambda: rsa.generate_private_key(public_exponent=65537, key_size=bits),
                     rep_claves)
    fila("generar clave", "OpenSSL", ref, None)
    semillas = iter(range(1, 10 ** 6))
    fila("generar clave", "rsa_edu (criba + Miller-Rabin)",
         mediana_ms(lambda: generar_claves_aleatorias(bits, rng=random.Random(next(semillas))),
                    rep_claves), ref)

    ref = mediana_ms(lambda: clave.public_key().encrypt(msg, oaep), rep)
    fila("cifrar OAEP", "OpenSSL", ref, None)
    fila("cifrar OAEP", "rsa_edu", mediana_ms(lambda: cifrar_oaep(msg, pub), rep), ref)

    ref = mediana_ms(lambda: clave.decrypt(ct_ossl, oaep), rep)
    fila("descifrar OAEP", "OpenSSL (TCR)", ref, None)
    fila("descifrar OAEP", "rsa_edu (TCR)", mediana_ms(lambda: descifrar_oaep(ct_ossl, priv), rep),
         ref)
    # La primitiva RSADP (c^d mod n) es casi todo el costo del descifrado OAEP;
    # se compara con el descifrado OAEP de OpenSSL (cryptography no ofrece RSA sin relleno).
    fila("RSADP (c^d mod n)", "rsa_edu directo", mediana_ms(lambda: descifrar(c, priv), rep), ref)
    fila("RSADP (c^d mod n)", "rsa_edu TCR", mediana_ms(lambda: descifrar_crt(c, priv), rep), ref)
    fila("RSADP (c^d mod n)", "rsa_edu TCR + ventana",
         mediana_ms(lambda: descifrar_crt(c, priv, True), rep), ref)
    fila("RSADP (c^d mod n)", "pow() de Python (en C, sin TCR)",
         mediana_ms(lambda: pow(c, priv.d, pub.n), rep), ref)
    return filas


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--rep", type=int, default=5)
    ap.add_argument("--semilla", type=int, default=2026)
    ap.add_argument("--salida", default=str(RAIZ / "resultados" / "openssl"))
    a = ap.parse_args(argv)
    try:
        import cryptography
    except ImportError:
        print("error: falta la biblioteca cryptography (pip install cryptography)", file=sys.stderr)
        return 1
    filas = comparar(a.rep, a.semilla)
    salida = Path(a.salida)
    salida.mkdir(parents=True, exist_ok=True)
    columnas = list(filas[0])
    with open(salida / "comparacion.csv", "w", encoding="utf-8", newline="") as f:
        f.write(",".join(columnas) + "\n")
        for r in filas:
            f.write(",".join(str(r[c]) for c in columnas) + "\n")
    md = ["| Operación (RSA-2048) | Alternativa | ms (mediana) | Veces el tiempo de OpenSSL |",
          "|---|---|---:|---:|"]
    md += [f"| {r['operacion']} | {r['alternativa']} | {r['ms_mediana']:.3f} | "
           f"{r['veces_openssl']:.1f} |" for r in filas]
    (salida / "comparacion.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    meta = {"fecha": datetime.now().isoformat(timespec="seconds"), "semilla": a.semilla,
            "repeticiones": a.rep, "rsa_edu": __version__, "cryptography": cryptography.__version__,
            "python": platform.python_version(), "sistema": platform.platform()}
    from cryptography.hazmat.backends.openssl import backend
    meta["openssl"] = backend.openssl_version_text()
    (salida / "metadatos.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n",
                                           encoding="utf-8")
    print("\n".join(md))
    print(f"\nOpenSSL: {meta['openssl']} · resultados en {salida}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
