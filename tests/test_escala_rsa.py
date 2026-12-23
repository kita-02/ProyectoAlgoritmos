"""Casos S-R1 a S-R5 (Avance 9): RSA de extremo a extremo a gran escala.

Claves FIPS 186-5 de 2048, 3072 y 4096 bits, textos largos en bloques,
equivalencia de las configuraciones del pipeline a 2048 bits y la mejora del
TCR a escala. Referencia: pow() y math.lcm. Se ejecutan con: pytest -m escala
"""
from __future__ import annotations

import random
import time
from math import gcd, lcm

import pytest

from rsa_edu.pipeline import ConfigPipeline, ejecutar_pipeline
from rsa_edu.rsa import (cifrar, cifrar_texto, descifrar, descifrar_crt, descifrar_texto,
                         generar_claves_aleatorias)

pytestmark = pytest.mark.escala


@pytest.fixture(scope="module")
def claves():
    return {b: generar_claves_aleatorias(b, rng=random.Random(b)) for b in (2048, 3072, 4096)}


# S-R1 - condiciones FIPS 186-5 y tamaño exacto para 2048, 3072 y 4096 bits
@pytest.mark.parametrize("bits", [2048, 3072, 4096])
def test_SR1_claves_fips(claves, bits):
    pub, priv = claves[bits].publica, claves[bits].privada
    p, q, e, d = priv.p, priv.q, pub.e, priv.d
    assert pub.n.bit_length() == bits and p * q == pub.n
    assert gcd(e, p - 1) == gcd(e, q - 1) == 1
    assert abs(p - q) > 2 ** (bits // 2 - 100)
    assert d > 2 ** (bits // 2)
    assert e * d % lcm(p - 1, q - 1) == 1


# S-R2 - ida y vuelta con mensajes aleatorios y extremos, directo y TCR, contra pow
@pytest.mark.parametrize("bits", [2048, 4096])
def test_SR2_ida_y_vuelta(claves, bits):
    pub, priv = claves[bits].publica, claves[bits].privada
    rng = random.Random(bits)
    for m in [0, 1, pub.n - 1] + [rng.randrange(pub.n) for _ in range(3)]:
        c = cifrar(m, pub)
        assert c == pow(m, pub.e, pub.n)
        assert descifrar_crt(c, priv) == m
    assert descifrar(cifrar(42, pub), priv) == 42


# S-R3 - texto largo (≈ 20 KB, UTF-8) en bloques con clave de 2048 bits
def test_SR3_texto_largo(claves):
    texto = ("Cusco — ñandú — 🚀 RSA educativo. " * 600)
    kp = claves[2048]
    bloques = cifrar_texto(texto, kp.publica)
    assert len(bloques) > 50
    assert descifrar_texto(bloques, kp.privada, crt=True) == texto


# S-R4 - las configuraciones del pipeline a 2048 bits dan la misma clave y recuperan todo
def test_SR4_pipeline_2048():
    base = ejecutar_pipeline(ConfigPipeline(2048, semilla=2026, criba=False), cantidad=3)
    opt = ejecutar_pipeline(ConfigPipeline(2048, semilla=2026, crt=True, ventana=True), cantidad=3)
    assert base.correcto and opt.correcto
    assert base.claves == opt.claves and base.cifrados == opt.cifrados


# S-R5 - a 4096 bits el TCR es al menos 2 veces más rápido que el descifrado directo
def test_SR5_tcr_a_escala(claves):
    pub, priv = claves[4096].publica, claves[4096].privada
    c = cifrar(123456789, pub)

    def medir(f):
        tiempos = []
        for _ in range(3):
            t0 = time.perf_counter()
            assert f(c, priv) == 123456789
            tiempos.append(time.perf_counter() - t0)
        return min(tiempos)

    assert medir(descifrar) / medir(descifrar_crt) > 2.0
