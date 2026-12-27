"""Casos IO1-IO4 (Avance 9): interoperabilidad con OpenSSL.

Pruebas especializadas que comprueban que las claves de rsa_edu son claves
RSA válidas para una implementación profesional (OpenSSL, a través de la
biblioteca ``cryptography``) y que, al revés, rsa_edu acepta claves y primos
generados por OpenSSL. ``cryptography`` es opcional: si no está instalada,
estas pruebas se omiten.
"""
from __future__ import annotations

import random

import pytest

crypto = pytest.importorskip("cryptography")
from cryptography.hazmat.primitives import hashes, serialization  # noqa: E402
from cryptography.hazmat.primitives.asymmetric import padding, rsa  # noqa: E402

from rsa_edu.formatos import cargar_claves, guardar_claves  # noqa: E402
from rsa_edu.primalidad import es_primo  # noqa: E402
from rsa_edu.rsa import (ClavePrivada, ClavePublica, KeyPair, cifrar,  # noqa: E402
                         descifrar_crt, generar_claves_aleatorias)

OAEP = padding.OAEP(mgf=padding.MGF1(hashes.SHA256()), algorithm=hashes.SHA256(), label=None)


def a_openssl(kp: KeyPair) -> rsa.RSAPrivateKey:
    pr, pu = kp.privada, kp.publica
    numeros = rsa.RSAPrivateNumbers(p=pr.p, q=pr.q, d=pr.d, dmp1=pr.dp, dmq1=pr.dq, iqmp=pr.qinv,
                                    public_numbers=rsa.RSAPublicNumbers(pu.e, pu.n))
    return numeros.private_key()            # OpenSSL valida la consistencia de la clave


@pytest.fixture(scope="module")
def clave_propia():
    return generar_claves_aleatorias(2048, rng=random.Random(2026))


# IO1 - OpenSSL acepta como válida una clave generada por rsa_edu y la usa con OAEP y PSS
def test_IO1_openssl_acepta_nuestra_clave(clave_propia):
    k = a_openssl(clave_propia)
    msg = b"Grupo 6 - rsa_edu"
    assert k.decrypt(k.public_key().encrypt(msg, OAEP), OAEP) == msg
    firma = k.sign(msg, padding.PSS(mgf=padding.MGF1(hashes.SHA256()),
                                    salt_length=padding.PSS.MAX_LENGTH), hashes.SHA256())
    k.public_key().verify(firma, msg, padding.PSS(mgf=padding.MGF1(hashes.SHA256()),
                                                  salt_length=padding.PSS.MAX_LENGTH), hashes.SHA256())


# IO2 - la clave se exporta en PEM (PKCS#8) y al leerla de vuelta tiene los mismos números
def test_IO2_exportar_pem(clave_propia):
    pem = a_openssl(clave_propia).private_bytes(serialization.Encoding.PEM,
                                                serialization.PrivateFormat.PKCS8,
                                                serialization.NoEncryption())
    leida = serialization.load_pem_private_key(pem, password=None).private_numbers()
    assert (leida.p * leida.q, leida.public_numbers.e) == (clave_propia.publica.n, clave_propia.publica.e)


# IO3 - rsa_edu acepta una clave generada por OpenSSL: primos válidos, ida y vuelta, archivo
def test_IO3_nuestra_biblioteca_acepta_clave_openssl(tmp_path):
    k = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    nums = k.private_numbers()
    assert es_primo(nums.p) and es_primo(nums.q)
    pub = ClavePublica(nums.public_numbers.n, nums.public_numbers.e)
    priv = ClavePrivada(pub.n, nums.d, nums.p, nums.q)
    m = random.Random(1).randrange(pub.n)
    assert descifrar_crt(cifrar(m, pub), priv) == m
    guardar_claves(tmp_path / "openssl.json", KeyPair(pub, priv))
    assert cargar_claves(tmp_path / "openssl.json") == (pub, priv)


# IO4 - el cifrado "de libro" de rsa_edu coincide con la operación RSA cruda de OpenSSL
def test_IO4_operacion_cruda_coincide(clave_propia):
    k = a_openssl(clave_propia)
    n, e = clave_propia.publica.n, clave_propia.publica.e
    m = 123456789
    # OpenSSL no expone RSA sin relleno; se compara con sus números públicos y privados
    nums = k.private_numbers()
    assert cifrar(m, clave_propia.publica) == pow(m, nums.public_numbers.e, nums.public_numbers.n)
    assert pow(cifrar(m, clave_propia.publica), nums.d, n) == m and e == 65537


@pytest.mark.escala
def test_IO5_comparacion_de_rendimiento_con_openssl(tmp_path):
    """scripts/comparar_openssl.py: mismos resultados que OpenSSL y tabla de tiempos."""
    import sys
    from pathlib import Path
    raiz = Path(__file__).resolve().parents[1]
    sys.path.insert(0, str(raiz / "scripts"))
    import comparar_openssl
    assert comparar_openssl.main(["--rep", "1", "--salida", str(tmp_path)]) == 0
    texto = (tmp_path / "comparacion.md").read_text(encoding="utf-8")
    assert "descifrar OAEP" in texto and "RSADP" in texto
    assert (tmp_path / "metadatos.json").exists()
