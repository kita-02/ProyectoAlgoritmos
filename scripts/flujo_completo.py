"""Flujo de ejecución completo del sistema, de la instancia al resultado validado.

Uso (desde la raíz del repositorio):
    python scripts/flujo_completo.py                       # clave de 1024 bits, semilla 2026
    python scripts/flujo_completo.py --bits 2048 --semilla 7 --salida resultados/flujo

Recorre el flujo completo del proyecto y verifica cada paso:
  1. Preparar la instancia: genera una clave FIPS 186-5 y mensajes (semilla fija)
     y los guarda en JSON (formatos.guardar_claves / guardar_instancias).
  2. Cargar y validar: vuelve a leer los archivos con formatos.cargar_claves y
     cargar_instancias (que rechazan archivos alterados).
  3. Ejecutar las alternativas de cada etapa con el mismo dato:
        primalidad de p y q (división de prueba no aplica: MR det./aleatorio),
        exponenciación (binaria / ventana), descifrado (directo / TCR).
  4. Verificar contra referencias externas: pow(), y sympy.isprime si está instalado.
  5. Ataque: con una clave pequeña (48 bits) factoriza n y recupera d.
  6. Registrar métricas (tiempo y operaciones) en CSV y un resumen en Markdown.
Termina con código 0 solo si todas las verificaciones son correctas.
"""
from __future__ import annotations

import argparse
import random
import sys
import time
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "src"))
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from rsa_edu.aritmetica import exp_modular_rapida, exp_modular_ventana  # noqa: E402
from rsa_edu.ataque import romper_clave  # noqa: E402
from rsa_edu.contador import Contador  # noqa: E402
from rsa_edu.formatos import (cargar_claves, cargar_instancias, escribir_resultados,  # noqa: E402
                              guardar_claves, guardar_instancias)
from rsa_edu.primalidad import miller_rabin, miller_rabin_determinista, es_primo  # noqa: E402
from rsa_edu.rsa import (cifrar, descifrar, descifrar_crt,  # noqa: E402
                         generar_claves_aleatorias)

try:
    from sympy import isprime as _isprime_ref
except ImportError:                       # pragma: no cover - sympy es opcional aquí
    _isprime_ref = None


def medir(f):
    c = Contador()
    t0 = time.perf_counter()
    r = f(c)
    return r, (time.perf_counter() - t0) * 1000, c


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--bits", type=int, default=1024)
    ap.add_argument("--semilla", type=int, default=2026)
    ap.add_argument("--mensajes", type=int, default=5)
    ap.add_argument("--salida", default=str(RAIZ / "resultados" / "flujo"))
    a = ap.parse_args()
    salida = Path(a.salida)
    rng = random.Random(a.semilla)
    filas, verif = [], []

    def check(nombre: str, cond: bool) -> None:
        verif.append((nombre, cond))
        print(f"  {'[OK]   ' if cond else '[FALLA]'} {nombre}")

    print(f"1. Preparar la instancia (clave de {a.bits} bits, semilla {a.semilla})")
    t0 = time.perf_counter()
    kp = generar_claves_aleatorias(a.bits, rng=rng)
    t_claves = (time.perf_counter() - t0) * 1000
    mensajes = [rng.randrange(kp.publica.n) for _ in range(a.mensajes)]
    guardar_claves(salida / "clave.json", kp)
    guardar_instancias(salida / "mensajes.json", [{"n": m} for m in mensajes], "mixto",
                       {"semilla": a.semilla, "bits": a.bits})
    print(f"   clave y {len(mensajes)} mensajes guardados en {salida} ({t_claves:.0f} ms)")

    print("2. Cargar y validar los archivos")
    pub, priv = cargar_claves(salida / "clave.json")
    mensajes_leidos = [x["n"] for x in cargar_instancias(salida / "mensajes.json")]
    check("la clave leída es igual a la generada", pub == kp.publica and priv == kp.privada)
    check("los mensajes leídos son iguales", mensajes_leidos == mensajes)
    check(f"n tiene exactamente {a.bits} bits", pub.n.bit_length() == a.bits)

    print("3-4. Ejecutar las alternativas y verificar contra referencias")
    for nombre, x in (("p", priv.p), ("q", priv.q)):
        r_mr, ms, c = medir(lambda c, x=x: miller_rabin(x, rng=random.Random(a.semilla), cont=c))
        filas.append({"etapa": "primalidad", "alternativa": "miller_rabin", "dato": nombre,
                      "ms": f"{ms:.3f}", "mult_mod": c.mult_mod, "ok": r_mr})
        ref = _isprime_ref(x) if _isprime_ref else es_primo(x)
        check(f"{nombre} es primo (Miller-Rabin = referencia {'sympy' if _isprime_ref else 'es_primo'})",
              r_mr and ref)
    check("n NO es primo (Miller-Rabin determina compuesto)", not miller_rabin(pub.n, rng=rng))
    check("modo determinista exacto en 2^61 - 1", miller_rabin_determinista(2 ** 61 - 1))

    for i, m in enumerate(mensajes_leidos):
        cb, ms_b, kb = medir(lambda k, m=m: exp_modular_rapida(m, pub.e, pub.n, k))
        cv, ms_v, kv = medir(lambda k, m=m: exp_modular_ventana(m, pub.e, pub.n, cont=k))
        c = cifrar(m, pub)
        md, ms_d, kd = medir(lambda k, c=c: descifrar(c, priv, cont=k))
        mt, ms_t, kt = medir(lambda k, c=c: descifrar_crt(c, priv, cont=k))
        ok = cb == cv == c == pow(m, pub.e, pub.n) and md == mt == m
        for etapa, alt, ms, k in (("cifrado", "binaria", ms_b, kb), ("cifrado", "ventana", ms_v, kv),
                                  ("descifrado", "directo", ms_d, kd), ("descifrado", "tcr", ms_t, kt)):
            filas.append({"etapa": etapa, "alternativa": alt, "dato": f"m{i}", "ms": f"{ms:.3f}",
                          "mult_mod": k.mult_mod, "ok": ok})
        check(f"mensaje {i}: binaria = ventana = pow, y directo = TCR = m", ok)

    print("5. Ataque a una clave pequeña (48 bits)")
    chica = generar_claves_aleatorias(48, rng=random.Random(a.semilla))
    t0 = time.perf_counter()
    rota = romper_clave(chica.publica.n, chica.publica.e, rng=random.Random(a.semilla))
    ms_a = (time.perf_counter() - t0) * 1000
    m_prueba = 12345
    check(f"d recuperado descifra igual que la clave real ({ms_a:.1f} ms)",
          pow(cifrar(m_prueba, chica.publica), rota.d, chica.publica.n) == m_prueba)

    print("6. Registrar métricas")
    escribir_resultados(salida / "metricas.csv", filas)

    def mediana(etapa: str, alt: str) -> float:
        vals = sorted(float(f["ms"]) for f in filas if f["etapa"] == etapa and f["alternativa"] == alt)
        return vals[len(vals) // 2]

    d_dir, d_tcr = mediana("descifrado", "directo"), mediana("descifrado", "tcr")
    total_ok = all(c for _, c in verif)
    resumen = [f"# Flujo de ejecución completo ({a.bits} bits, semilla {a.semilla})", "",
               f"- Verificaciones correctas: {sum(c for _, c in verif)}/{len(verif)}",
               f"- Generación de claves: {t_claves:.0f} ms",
               f"- Descifrado directo (mediana): {d_dir:.2f} ms",
               f"- Descifrado TCR (mediana): {d_tcr:.2f} ms (mejora {d_dir / d_tcr:.2f}x)",
               f"- Métricas por mensaje: `metricas.csv`", "",
               "| Verificación | Resultado |", "|---|---|"]
    resumen += [f"| {n} | {'OK' if c else 'FALLA'} |" for n, c in verif]
    (salida / "resumen.md").write_text("\n".join(resumen) + "\n", encoding="utf-8")
    print(f"   {salida / 'metricas.csv'} y {salida / 'resumen.md'}")
    print(f"   descifrado: directo {d_dir:.2f} ms, TCR {d_tcr:.2f} ms ({d_dir / d_tcr:.2f}x)")
    print(f"\nRESULTADO: {sum(c for _, c in verif)}/{len(verif)} verificaciones correctas"
          f" -> {'SISTEMA VALIDADO' if total_ok else 'HAY FALLAS'}")
    return 0 if total_ok else 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ValueError, RuntimeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        sys.exit(1)
