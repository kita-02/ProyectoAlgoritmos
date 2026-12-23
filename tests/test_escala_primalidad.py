"""Casos S-P1 a S-P7 (Avance 9): primalidad a gran escala y técnica avanzada.

Primos de Mersenne de hasta 2281 bits, compuestos con factores grandes,
el pseudoprimo fuerte psi_12 que engaña a las 12 bases fijas, generación de
primos de 2048 bits y la tasa de error empírica de Miller-Rabin con una
ronda. Referencia independiente: sympy.isprime. Se ejecutan con: pytest -m escala
"""
from __future__ import annotations

import random
import subprocess
import sys
from pathlib import Path

import pytest
from sympy import isprime

from rsa_edu.contador import Contador
from rsa_edu.primalidad import (BASES_DETERMINISTAS, LIMITE_DETERMINISTA, descomponer,
                                es_primo, es_testigo, generar_primo, miller_rabin,
                                miller_rabin_determinista)

pytestmark = pytest.mark.escala
RAIZ = Path(__file__).resolve().parents[1]

EXPONENTES_MERSENNE = [521, 607, 1279, 2203, 2281]      # 2^p - 1 es primo
EXPONENTES_COMPUESTOS = [523, 541, 1277, 2207]          # p primo pero 2^p - 1 compuesto


# S-P1 - primos de Mersenne de 521 a 2281 bits
@pytest.mark.parametrize("p", EXPONENTES_MERSENNE)
def test_SP1_mersenne_primos(p):
    assert es_primo(2 ** p - 1, rng=random.Random(p))


# S-P2 - números de Mersenne compuestos (sin factores pequeños obvios)
@pytest.mark.parametrize("p", EXPONENTES_COMPUESTOS)
def test_SP2_mersenne_compuestos(p):
    n = 2 ** p - 1
    assert not isprime(n)
    assert not es_primo(n, rng=random.Random(p))


# S-P3 - semiprimos tipo RSA (producto de dos primos de 512 y 1024 bits)
@pytest.mark.parametrize("bits", [512, 1024])
def test_SP3_semiprimo_rsa(bits):
    rng = random.Random(bits)
    p, q = generar_primo(bits, rng), generar_primo(bits, rng)
    assert not es_primo(p * q, rng=rng)
    assert not miller_rabin(p * q, rondas=1, rng=rng)


# S-P4 - psi_12 engaña a las 12 bases: el modo determinista no responde y el aleatorio lo detecta
def test_SP4_limite_determinista():
    L = LIMITE_DETERMINISTA
    assert not isprime(L)
    s, d = descomponer(L)
    assert all(not es_testigo(b, s, d, L) for b in BASES_DETERMINISTAS)
    with pytest.raises(ValueError):
        miller_rabin_determinista(L)
    assert not es_primo(L, rng=random.Random(2026))


# S-P5 - generación de primos de 2048 bits: exactos en bits, primos según sympy, misma salida con y sin criba
def test_SP5_generar_primo_2048():
    con, sin = Contador(), Contador()
    p = generar_primo(2048, random.Random(2026), criba=True, cont=con)
    q = generar_primo(2048, random.Random(2026), criba=False, cont=sin)
    assert p == q and p.bit_length() == 2048 and isprime(p)
    assert con.mult_mod < sin.mult_mod


# S-P6 - tasa de error empírica de MR con UNA ronda en compuestos impares: muy por debajo de 1/4
def test_SP6_tasa_de_error_una_ronda():
    rng = random.Random(2026)
    compuestos = [n for n in range(9, 200_001, 2) if not isprime(n)]
    errores = sum(miller_rabin(n, rondas=1, rng=rng) for n in compuestos)
    tasa = errores / len(compuestos)
    assert tasa < 0.25
    assert tasa < 0.01           # en la práctica es mucho menor que la cota del peor caso


# S-P7 - el script de demostración de la técnica avanzada termina bien
def test_SP7_demo_tecnica_avanzada():
    r = subprocess.run([sys.executable, str(RAIZ / "scripts" / "demo_tecnica_avanzada.py"),
                        "--bits", "256", "512"], capture_output=True, text=True, encoding="utf-8")
    assert r.returncode == 0, r.stdout + r.stderr
    assert "todas las comprobaciones correctas" in r.stdout
