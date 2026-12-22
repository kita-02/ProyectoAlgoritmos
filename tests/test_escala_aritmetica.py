"""Casos S-A1 a S-A5 (Avance 9): aritmética modular a gran escala.

Operandos de 2048 a 8192 bits. Referencia independiente: pow() de Python
(implementado en C) y math.gcd. Se ejecutan con:  pytest -m escala
"""
from __future__ import annotations

import math
import random

import pytest

from rsa_edu.aritmetica import (euclides_extendido, exp_modular_rapida,
                                exp_modular_ventana, inverso_modular, mcd, ventana_optima)
from rsa_edu.contador import Contador

pytestmark = pytest.mark.escala
RNG = random.Random(2026)


def _impar(bits: int) -> int:
    return RNG.getrandbits(bits) | (1 << (bits - 1)) | 1


# S-A1 - exponenciación binaria y por ventana con módulos de 2048 a 8192 bits
@pytest.mark.parametrize("bits", [2048, 4096, 8192])
def test_SA1_exponenciacion_grande(bits):
    n = _impar(bits)
    b, e = RNG.randrange(2, n), RNG.getrandbits(bits)
    ref = pow(b, e, n)
    assert exp_modular_rapida(b, e, n) == ref
    assert exp_modular_ventana(b, e, n) == ref


# S-A2 - cota de multiplicaciones: binaria <= 2·bits; la ventana hace menos
@pytest.mark.parametrize("bits", [2048, 4096])
def test_SA2_cotas_de_operaciones(bits):
    n = _impar(bits)
    e = RNG.getrandbits(bits) | (1 << (bits - 1))
    cb, cv = Contador(), Contador()
    exp_modular_rapida(3, e, n, cb)
    exp_modular_ventana(3, e, n, cont=cv)
    assert cb.mult_mod <= 2 * e.bit_length()
    k = ventana_optima(e.bit_length())
    assert cv.mult_mod <= e.bit_length() + e.bit_length() // (k + 1) + 2 ** (k - 1) + k
    assert cv.mult_mod < cb.mult_mod


# S-A3 - Euclides extendido e inverso con números de 4096 bits
@pytest.mark.parametrize("semilla", range(5))
def test_SA3_inverso_grande(semilla):
    rng = random.Random(semilla)
    m = rng.getrandbits(4096) | 1
    a = rng.randrange(2, m)
    g, x, y = euclides_extendido(a, m)
    assert g == math.gcd(a, m) and a * x + m * y == g
    if g == 1:
        assert inverso_modular(a, m) == pow(a, -1, m)


# S-A4 - el número de iteraciones de Euclides crece con los bits (Lamé: O(log n))
def test_SA4_euclides_logaritmico():
    c = Contador()
    a, b = RNG.getrandbits(4096), RNG.getrandbits(4096)
    mcd(a, b, c)
    assert c.iteraciones <= 2 * 4096 // 1.44 + 2     # ≈ log_φ(2^4096)


# S-A5 - peor caso de Euclides: números de Fibonacci consecutivos
def test_SA5_fibonacci():
    f = [1, 1]
    while f[-1].bit_length() < 2048:
        f.append(f[-1] + f[-2])
    c = Contador()
    assert mcd(f[-1], f[-2], c) == 1
    assert c.iteraciones == len(f) - 2
