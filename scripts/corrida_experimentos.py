"""Corre los experimentos E1-E6 de principio a fin: mediciones, gráficos y ajustes.

Es lo que ejecuta el botón «Correr experimentos» de la pestaña Experimentos (A10)
de la interfaz, y también se puede usar desde la terminal:

    python scripts/corrida_experimentos.py --modo rapida     # ~2-3 min, tamaños reducidos
    python scripts/corrida_experimentos.py --modo completa   # ~55 min, la corrida definitiva

Pasos:
    1. scripts/benchmark.py  -> E1.csv ... E6.csv y metadatos.json
       (completa: config/experimentos.json para E1-E5 y config/definitivo_e6.json para E6,
        igual que la corrida de resultados/definitivo/)
    2. scripts/graficar.py   -> figuras/E*.png y .pdf, tablas/E*.md y .tex
    3. scripts/ajuste_complejidad.py -> ajustes.csv y ajustes.md (teoría frente a medición)

Por defecto guarda en resultados/corrida_rapida/ o resultados/corrida_completa/;
nunca sobrescribe resultados/definitivo/, que es la evidencia del informe.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "src"))
sys.path.insert(0, str(RAIZ / "scripts"))

MODOS = {
    "rapida": {"carpeta": "corrida_rapida", "minutos": "2 a 3",
               "corridas": [("config/rapido.json", None)]},
    "completa": {"carpeta": "corrida_completa", "minutos": "unos 55",
                 "corridas": [("config/experimentos.json", ["E1", "E2", "E3", "E4", "E5"]),
                              ("config/definitivo_e6.json", ["E6"])]},
}
DEPENDENCIAS = ("sympy", "pandas", "matplotlib")


def faltantes() -> list[str]:
    """Bibliotecas que necesitan los experimentos y no están instaladas."""
    import importlib.util
    return [m for m in DEPENDENCIAS if importlib.util.find_spec(m) is None]


def paso(i: int, total: int, texto: str) -> None:
    print(f"[paso {i}/{total}] {texto}", flush=True)


def correr(modo: str, salida: Path | None = None, config: str | None = None) -> Path:
    """config: otra configuración (una sola corrida); la usan las pruebas automáticas."""
    if modo not in MODOS:
        raise ValueError(f"modo desconocido: {modo} (use rapida o completa)")
    falta = faltantes()
    if falta:
        raise RuntimeError("faltan bibliotecas: " + ", ".join(falta) +
                           ". Instálelas con: py -m pip install -r requirements.txt")
    import ajuste_complejidad
    import benchmark
    import graficar

    m = dict(MODOS[modo])
    if config:
        m["corridas"] = [(config, None)]
    salida = Path(salida) if salida else RAIZ / "resultados" / m["carpeta"]
    salida.mkdir(parents=True, exist_ok=True)
    total = len(m["corridas"]) + 2
    inicio = time.perf_counter()
    print(f"Corrida {modo} (tiempo estimado: {m['minutos']} minutos)", flush=True)
    print(f"Los resultados se guardan en {salida}", flush=True)

    metas = []
    for i, (cfg, solo) in enumerate(m["corridas"], 1):
        cual = ", ".join(solo) if solo else "E1 a E6"
        paso(i, total, f"Medir {cual} con {cfg} (benchmark.py)")
        benchmark.ejecutar((RAIZ / cfg).resolve(), salida, solo)
        metas.append(json.loads((salida / "metadatos.json").read_text(encoding="utf-8")))
    if len(metas) > 1:      # una sola metadatos.json para toda la corrida
        meta = metas[0]
        for otra in metas[1:]:
            meta["experimentos"].update(otra["experimentos"])
        meta["configuracion"] = " + ".join(c for c, _ in m["corridas"])
        meta["segundos_total"] = round(sum(x.get("segundos_total", 0) for x in metas), 1)
        (salida / "metadatos.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False)
                                               + "\n", encoding="utf-8")

    paso(total - 1, total, "Generar gráficos y tablas (graficar.py)")
    graficar.main([str(salida)])
    paso(total, total, "Comparar con la complejidad teórica (ajuste_complejidad.py)")
    ajuste_complejidad.main([str(salida)])

    meta = json.loads((salida / "metadatos.json").read_text(encoding="utf-8"))
    filas = sum(e["filas"] for e in meta["experimentos"].values())
    fallas = sum(e["fallas"] for e in meta["experimentos"].values())
    print(f"FIN: {filas} mediciones, {fallas} fallas, "
          f"{time.perf_counter() - inicio:.0f} s. Resultados en {salida}", flush=True)
    return salida


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--modo", choices=list(MODOS), default="rapida")
    ap.add_argument("--salida", help="carpeta de salida (por defecto resultados/corrida_<modo>)")
    ap.add_argument("--config", help="usar otra configuración en lugar de las del modo")
    a = ap.parse_args(argv)
    try:
        correr(a.modo, a.salida, a.config)
    except (RuntimeError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
