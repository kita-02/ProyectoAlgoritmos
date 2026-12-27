"""Casos O1-O10: RSAES-OAEP (RFC 8017) e interoperabilidad con OpenSSL.

La biblioteca ``cryptography`` (que usa OpenSSL) actúa como implementación de
referencia INDEPENDIENTE: si un criptograma hecho por ella se descifra con
nuestro código, y viceversa, nuestra implementación sigue el estándar. Las
pruebas que la necesitan se omiten si no está instalada; las demás no.
"""
import random

import pytest

from rsa_edu.oaep import (ErrorDescifrado, cifrar_oaep, cifrar_texto_oaep, descifrar_oaep,
                          descifrar_texto_oaep, i2osp, longitud_maxima, mgf1, os2ip)
from rsa_edu.rsa import (ClavePrivada, ClavePublica, KeyPair, generar_claves,
                         generar_claves_aleatorias)

try:
    from cryptography.hazmat.primitives import hashes
    from cryptography.hazmat.primitives.asymmetric import padding, rsa
    HAY_CRYPTOGRAPHY = True
except ImportError:  # pragma: no cover - depende del entorno
    HAY_CRYPTOGRAPHY = False
con_openssl = pytest.mark.skipif(not HAY_CRYPTOGRAPHY,
                                 reason="requiere la biblioteca cryptography (OpenSSL)")


@pytest.fixture(scope="module")
def par_2048() -> KeyPair:
    return generar_claves_aleatorias(2048, rng=random.Random(2026))


def relleno(etiqueta=None):
    return padding.OAEP(mgf=padding.MGF1(algorithm=hashes.SHA256()),
                        algorithm=hashes.SHA256(), label=etiqueta)


def a_cryptography(par: KeyPair):
    """Convierte nuestra clave al objeto de cryptography (mismos números)."""
    pub, priv = par.publica, par.privada
    numeros = rsa.RSAPrivateNumbers(priv.p, priv.q, priv.d, priv.dp, priv.dq, priv.qinv,
                                    rsa.RSAPublicNumbers(pub.e, pub.n))
    return numeros.private_key()


# ------------------------------------------------------------ primitivas
def test_O1_i2osp_os2ip():
    assert i2osp(65, 2) == b"\x00A" and os2ip(b"\x00A") == 65
    assert os2ip(i2osp(2**100 + 7, 13)) == 2**100 + 7
    with pytest.raises(ValueError):
        i2osp(256, 1)
    with pytest.raises(ValueError):
        i2osp(-1, 4)


def test_O2_mgf1_longitudes_y_prefijo():
    a = mgf1(b"semilla", 100)
    assert len(a) == 100 and mgf1(b"semilla", 40) == a[:40]
    assert mgf1(b"semilla", 32) != mgf1(b"semillb", 32)


# ------------------------------------------------------------ interoperabilidad
@con_openssl
def test_O3_openssl_cifra_nosotros_desciframos(par_2048):
    clave = a_cryptography(par_2048)
    for msg in (b"", b"Hola UNSAAC", bytes(range(190))):
        ct = clave.public_key().encrypt(msg, relleno())
        assert descifrar_oaep(ct, par_2048.privada) == msg


@con_openssl
def test_O4_nosotros_ciframos_openssl_descifra(par_2048):
    clave = a_cryptography(par_2048)
    for msg in (b"", b"Algoritmos Avanzados 2026-II", b"\x00\x01" * 95):
        ct = cifrar_oaep(msg, par_2048.publica)
        assert clave.decrypt(ct, relleno()) == msg


@con_openssl
def test_O5_clave_generada_por_openssl():
    """Nuestro descifrado funciona con una clave que NO generamos nosotros."""
    clave = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    n = clave.private_numbers()
    priv = ClavePrivada(n.public_numbers.n, n.d, n.p, n.q)
    pub = ClavePublica(n.public_numbers.n, n.public_numbers.e)
    ct = clave.public_key().encrypt(b"interoperable", relleno())
    assert descifrar_oaep(ct, priv) == b"interoperable"
    assert clave.decrypt(cifrar_oaep(b"de vuelta", pub), relleno()) == b"de vuelta"


@con_openssl
def test_O6_etiqueta(par_2048):
    clave = a_cryptography(par_2048)
    ct = clave.public_key().encrypt(b"x", relleno(b"grupo6"))
    assert descifrar_oaep(ct, par_2048.privada, etiqueta=b"grupo6") == b"x"
    with pytest.raises(ErrorDescifrado):
        descifrar_oaep(ct, par_2048.privada, etiqueta=b"otro")


# ------------------------------------------------------------ propiedades de seguridad
def test_O7_aleatorizado(par_2048):
    """El mismo mensaje da criptogramas distintos (RSA de libro no lo hace)."""
    a = cifrar_oaep(b"mismo", par_2048.publica)
    b = cifrar_oaep(b"mismo", par_2048.publica)
    assert a != b
    semilla = bytes(32)
    assert cifrar_oaep(b"m", par_2048.publica, semilla=semilla) == \
        cifrar_oaep(b"m", par_2048.publica, semilla=semilla)


def test_O8_criptograma_alterado(par_2048):
    ct = bytearray(cifrar_oaep(b"integridad", par_2048.publica))
    for pos in (0, 100, 255):
        mal = bytearray(ct)
        mal[pos] ^= 0x01
        with pytest.raises(ErrorDescifrado, match="decryption error"):
            descifrar_oaep(bytes(mal), par_2048.privada)
    with pytest.raises(ErrorDescifrado):
        descifrar_oaep(bytes(ct[:-1]), par_2048.privada)          # longitud != k
    with pytest.raises(ErrorDescifrado):
        descifrar_oaep(b"\xff" * 256, par_2048.privada)          # c >= n


def test_O9_longitud_maxima(par_2048):
    assert longitud_maxima(par_2048.publica) == 256 - 2 * 32 - 2 == 190
    cifrar_oaep(bytes(190), par_2048.publica)
    with pytest.raises(ValueError, match="message too long"):
        cifrar_oaep(bytes(191), par_2048.publica)
    with pytest.raises(ValueError):
        cifrar_oaep(b"x", par_2048.publica, semilla=b"corta")


def test_O10_texto_largo_por_bloques(par_2048):
    texto = "Optimización del pipeline RSA – Grupo 6 ñ ✓ 🔐 " * 20
    bloques = cifrar_texto_oaep(texto, par_2048.publica)
    assert len(bloques) > 1
    assert descifrar_texto_oaep(bloques, par_2048.privada) == texto
    assert descifrar_texto_oaep(cifrar_texto_oaep("", par_2048.publica), par_2048.privada) == ""


def test_O10_clave_demasiado_pequena():
    par = generar_claves(61, 53, 17)
    with pytest.raises(ValueError):
        cifrar_texto_oaep("hola", par.publica)
    with pytest.raises(ErrorDescifrado):
        descifrar_oaep(b"\x00\x01", par.privada)


def test_O10_rsa_de_libro_es_maleable(par_2048):
    """Motivación de OAEP: sin relleno, c * 2^e descifra a 2m (ataque de maleabilidad)."""
    from rsa_edu.rsa import cifrar, descifrar_crt
    pub, priv = par_2048.publica, par_2048.privada
    m = random.Random(3).randrange(pub.n // 2)
    c = cifrar(m, pub)
    c_alterado = c * pow(2, pub.e, pub.n) % pub.n
    assert descifrar_crt(c_alterado, priv) == 2 * m


def test_O10_cli(tmp_path, capsys):
    from rsa_edu.__main__ import main
    claves = tmp_path / "k.json"
    assert main(["claves", "--bits", "1024", "--semilla", "1", "--salida", str(claves)]) == 0
    capsys.readouterr()
    assert main(["cifrar", "--claves", str(claves), "--texto", "Hola ñ", "--oaep"]) == 0
    bloques = capsys.readouterr().out.strip()
    assert main(["descifrar", "--claves", str(claves), "--texto", bloques, "--oaep"]) == 0
    assert capsys.readouterr().out.strip() == "Hola ñ"
    assert main(["descifrar", "--claves", str(claves), "--texto", "zz", "--oaep"]) == 1
    assert main(["cifrar", "--claves", str(claves), "--oaep"]) == 1
