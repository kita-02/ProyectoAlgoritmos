"""Demostración de la técnica avanzada central: primalidad probabilística
(Miller-Rabin) aplicada a la generación de primos para RSA (Avance 9).

Uso (desde la raíz del repositorio):
    python scripts/demo_tecnica_avanzada.py                 # 1024 y 2048 bits
    python scripts/demo_tecnica_avanzada.py --bits 512 --semilla 7

Muestra, con números verificables:
  1. Por qué no basta Fermat: 561 (Carmichael) engaña a Fermat, no a Miller-Rabin.
  2. Una base sola puede mentir: 2047 engaña a la base 2, no a la 3.
  3. El límite del modo determinista: psi_12 = 318665857834031151167461 es
     compuesto y engaña a las 12 bases fijas; por eso el modo determinista
     solo se usa por debajo de ese número y, por encima, bases aleatorias.
  4. Generación de primos grandes con criba + Miller-Rabin: candidatos
     probados, llamadas a Miller-Rabin evitadas por la criba, tiempo y cota de error.
Termina con código 0 si todas las comprobaciones son correctas.
"""
from __future__ import annotations

import argparse
import random
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

import rsa_edu.primalidad as primalidad  # noqa: E402
from rsa_edu.primalidad import (BASES_DETERMINISTAS, LIMITE_DETERMINISTA,  # noqa: E402
                                descomponer, es_primo, es_testigo, generar_primo,
                                miller_rabin, miller_rabin_determinista)


def ok(cond: bool) -> str:
    return "[OK]" if cond else "[FALLA]"


def fermat(n: int, a: int) -> bool:
    """Prueba de Fermat con base a: True = 'pasa' (parece primo)."""
    return pow(a, n - 1, n) == 1


def generar_contando(bits: int, semilla: int, criba: bool) -> tuple[int, int]:
    """Genera el primo y cuenta cuántas veces se llamó a Miller-Rabin (es_primo)."""
    original, llamadas = primalidad.es_primo, [0]

    def contar(*args, **kw):
        llamadas[0] += 1
        return original(*args, **kw)
    primalidad.es_primo = contar
    try:
        return generar_primo(bits, random.Random(semilla), criba=criba), llamadas[0]
    finally:
        primalidad.es_primo = original


def seccion(titulo: str) -> None:
    print(f"\n=== {titulo} ===")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--bits", type=int, nargs="*", default=[1024, 2048])
    ap.add_argument("--semilla", type=int, default=2026)
    a = ap.parse_args()
    todo_ok = True

    seccion("1. Fermat frente a Miller-Rabin en 561 = 3 x 11 x 17 (Carmichael)")
    s, d = descomponer(561)
    pasa_fermat = all(fermat(561, b) for b in (2, 5, 7, 13))
    testigo = es_testigo(2, s, d, 561)
    print(f"  Fermat con bases 2, 5, 7, 13: {'pasa (lo cree primo)' if pasa_fermat else 'no pasa'}")
    print(f"  561 - 1 = 2^{s} x {d};  Miller-Rabin base 2: "
          f"{'2 es TESTIGO -> compuesto' if testigo else 'pasa'}  {ok(pasa_fermat and testigo)}")
    todo_ok &= pasa_fermat and testigo

    seccion("2. Una base sola puede mentir: 2047 = 23 x 89")
    s, d = descomponer(2047)
    miente2 = not es_testigo(2, s, d, 2047)
    testigo3 = es_testigo(3, s, d, 2047)
    print(f"  base 2: {'pasa (mentiroso fuerte)' if miente2 else 'testigo'};  "
          f"base 3: {'testigo -> compuesto' if testigo3 else 'pasa'}  {ok(miente2 and testigo3)}")
    todo_ok &= miente2 and testigo3

    seccion("3. Límite del modo determinista (12 bases 2..37)")
    L = LIMITE_DETERMINISTA
    s, d = descomponer(L)
    mienten = [b for b in BASES_DETERMINISTAS if not es_testigo(b, s, d, L)]
    try:
        miller_rabin_determinista(L)
        rechaza = False
    except ValueError:
        rechaza = True
    aleatorio = miller_rabin(L, rng=random.Random(a.semilla))
    print(f"  psi_12 = {L} (compuesto)")
    print(f"  bases fijas que mienten: {len(mienten)}/12 -> por eso el modo determinista "
          f"{'se niega a responder' if rechaza else 'respondería mal'} {ok(rechaza)}")
    print(f"  Miller-Rabin aleatorio (20 rondas): {'compuesto' if not aleatorio else 'primo'} "
          f"{ok(not aleatorio)}")
    todo_ok &= len(mienten) == 12 and rechaza and not aleatorio

    seccion("4. Generación de primos para RSA: criba + Miller-Rabin")
    print(f"  {'bits':>5} {'candidatos':>10} {'MR con criba':>12} {'MR evitados':>11} {'ms':>9}"
          f"  cota de error")
    for bits in a.bits:
        t0 = time.perf_counter()
        p, mr_con = generar_contando(bits, a.semilla, criba=True)
        ms = (time.perf_counter() - t0) * 1000
        q, candidatos = generar_contando(bits, a.semilla, criba=False)   # sin criba: todos van a MR
        mismo = p == q and p.bit_length() == bits
        verif = es_primo(p, rng=random.Random(1))
        print(f"  {bits:>5} {candidatos:>10} {mr_con:>12} {1 - mr_con / candidatos:>10.1%} {ms:>9.1f}"
              f"  <= 4^-20 ~ 9.1e-13  mismo primo con/sin criba {ok(mismo and verif)}")
        todo_ok &= mismo and verif

    print("\nRequisitos: exponenciación modular rápida, n impar > 3, fuente aleatoria para las bases.")
    print("Limitaciones: probabilístico por encima de 3,18e23 (error <= 4^-r); no da un certificado")
    print("de primalidad; no factoriza; con bases fijas, un adversario puede construir compuestos que pasan.")
    print("Aplicación: generar p y q de RSA, validar primos recibidos, filtrar candidatos en factorización.")
    print(f"\nRESULTADO: {'todas las comprobaciones correctas' if todo_ok else 'HAY FALLAS'}")
    return 0 if todo_ok else 1


if __name__ == "__main__":
    sys.exit(main())
