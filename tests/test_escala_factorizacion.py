"""Casos S-F1 a S-F5 (Avance 9): factorización a gran escala y límites del ataque.

Semiprimos balanceados de 64 a 80 bits con Pollard-Rho-Brent, números
famosos (2^64 + 1, números de Fermat), muchos factores repetidos y la
comprobación de que el ataque deja de ser viable con claves grandes (el
límite de iteraciones se agota). Referencia: sympy.factorint. Se ejecutan con: pytest -m escala
"""
from __future__ import annotations

import random
from math import prod

import pytest
from sympy import factorint, nextprime

from rsa_edu.ataque import romper_clave
from rsa_edu.factorizacion import factorizar, pollard_rho_brent
from rsa_edu.primalidad import generar_primo

pytestmark = pytest.mark.escala


def oraculo(n: int) -> list[int]:
    return sorted(factorint(n, multiple=True))


# S-F1 - semiprimos balanceados de 64, 72 y 80 bits con Brent
@pytest.mark.parametrize("bits", [64, 72, 80])
def test_SF1_semiprimos_balanceados(bits):
    p = nextprime(2 ** (bits // 2 - 1) + 987654321)
    q = nextprime(p + 10 ** 6)
    assert factorizar(p * q, "brent", rng=random.Random(bits)) == [p, q]


# S-F2 - números conocidos con factores grandes
@pytest.mark.parametrize("n", [2 ** 64 + 1,            # 274177 x 67280421310721
                               2 ** 32 + 1,            # F5 = 641 x 6700417
                               2 ** 67 - 1,            # Mersenne compuesto (Cole, 1903)
                               10 ** 18 + 9])
def test_SF2_numeros_conocidos(n):
    f = factorizar(n, "brent", rng=random.Random(1))
    assert f == oraculo(n) and prod(f) == n


# S-F3 - muchos factores y potencias altas
@pytest.mark.parametrize("n", [2 ** 100, 3 ** 50 * 5 ** 20, prod(range(1, 31))])
def test_SF3_muchos_factores(n):
    assert factorizar(n, "brent", rng=random.Random(2)) == oraculo(n)


# S-F4 - ataque a una clave de 64 bits: recupera d en segundos
def test_SF4_ataque_clave_64_bits():
    rng = random.Random(2026)
    p, q = generar_primo(32, rng), generar_primo(32, rng)
    while q == p:
        q = generar_primo(32, rng)
    e = 65537
    from math import gcd
    phi = (p - 1) * (q - 1)
    if gcd(e, phi) != 1:
        e = 3
        while gcd(e, phi) != 1:
            e += 2
    r = romper_clave(p * q, e, rng=rng)
    assert {r.p, r.q} == {p, q} and r.d == pow(e, -1, phi)


# S-F5 - con un módulo RSA de 256 bits el ataque NO termina dentro de un límite razonable
def test_SF5_clave_grande_resiste():
    rng = random.Random(7)
    n = generar_primo(128, rng) * generar_primo(128, rng)
    with pytest.raises(RuntimeError, match="max_iter"):
        pollard_rho_brent(n, rng=rng, max_iter=200_000, max_reintentos=1)
