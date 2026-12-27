"""RSAES-OAEP de PKCS #1 v2.2 (RFC 8017, sección 7.1).  [Entrega 3]

RSA "de libro" (rsa.cifrar) es determinista y maleable: el mismo mensaje da
siempre el mismo criptograma, y c * 2^e descifra a 2m. El estándar exige, para
aplicaciones nuevas, cifrar con el relleno OAEP:

    EM = 0x00 || maskedSeed || maskedDB          (k bytes, k = tamaño de n)
    DB = lHash || PS (ceros) || 0x01 || M
    maskedDB   = DB   XOR MGF1(seed, k - hLen - 1)
    maskedSeed = seed XOR MGF1(maskedDB, hLen)

La semilla es aleatoria, así que el mismo mensaje da un criptograma distinto
cada vez. Este módulo reutiliza las primitivas propias de la biblioteca
(RSAEP = rsa.cifrar y RSADP = rsa.descifrar_crt); solo el hash (SHA-256) viene
de hashlib. Las pruebas comprueban la interoperabilidad con la biblioteca
``cryptography`` (OpenSSL) en ambos sentidos.

Mensaje máximo: k - 2*hLen - 2 bytes (190 bytes con n de 2048 bits y SHA-256).
"""
from __future__ import annotations

import hashlib
import hmac
import secrets

from .rsa import ClavePrivada, ClavePublica, cifrar, descifrar_crt

HASH_POR_DEFECTO = "sha256"


class ErrorDescifrado(ValueError):
    """Error único de descifrado (RFC 8017 pide no distinguir la causa)."""

    def __init__(self) -> None:
        super().__init__("decryption error")


# ---------------------------------------------------------------- primitivas
def i2osp(x: int, longitud: int) -> bytes:
    """Integer-to-Octet-String (RFC 8017, 4.1)."""
    if x < 0 or x >= 256 ** longitud:
        raise ValueError("integer too large")
    return x.to_bytes(longitud, "big")


def os2ip(octetos: bytes) -> int:
    """Octet-String-to-Integer (RFC 8017, 4.2)."""
    return int.from_bytes(octetos, "big")


def mgf1(semilla: bytes, longitud: int, hash_nombre: str = HASH_POR_DEFECTO) -> bytes:
    """Función de generación de máscara MGF1 (RFC 8017, apéndice B.2.1)."""
    h_len = hashlib.new(hash_nombre).digest_size
    if longitud > (2 ** 32) * h_len:
        raise ValueError("mask too long")
    salida = bytearray()
    contador = 0
    while len(salida) < longitud:
        salida += hashlib.new(hash_nombre, semilla + i2osp(contador, 4)).digest()
        contador += 1
    return bytes(salida[:longitud])


def _xor(a: bytes, b: bytes) -> bytes:
    return bytes(x ^ y for x, y in zip(a, b))


def _k(n: int) -> int:
    return (n.bit_length() + 7) // 8


def longitud_maxima(publica: ClavePublica, hash_nombre: str = HASH_POR_DEFECTO) -> int:
    """Bytes máximos de mensaje que admite la clave: k - 2 hLen - 2."""
    h_len = hashlib.new(hash_nombre).digest_size
    return _k(publica.n) - 2 * h_len - 2


# ---------------------------------------------------------------- esquema
def cifrar_oaep(mensaje: bytes, publica: ClavePublica, etiqueta: bytes = b"",
                hash_nombre: str = HASH_POR_DEFECTO,
                semilla: bytes | None = None) -> bytes:
    """RSAES-OAEP-ENCRYPT. Devuelve el criptograma de k bytes.

    ``semilla`` solo debe fijarse en pruebas (reproducibilidad); por defecto
    se toma de ``secrets`` (generador del sistema operativo).
    """
    h_len = hashlib.new(hash_nombre).digest_size
    k = _k(publica.n)
    m_len = len(mensaje)
    if m_len > k - 2 * h_len - 2:
        raise ValueError(f"message too long: máximo {k - 2 * h_len - 2} bytes con esta clave")
    l_hash = hashlib.new(hash_nombre, etiqueta).digest()
    ps = b"\x00" * (k - m_len - 2 * h_len - 2)
    db = l_hash + ps + b"\x01" + mensaje
    if semilla is None:
        semilla = secrets.token_bytes(h_len)
    if len(semilla) != h_len:
        raise ValueError("la semilla debe tener hLen bytes")
    masked_db = _xor(db, mgf1(semilla, k - h_len - 1, hash_nombre))
    masked_seed = _xor(semilla, mgf1(masked_db, h_len, hash_nombre))
    em = b"\x00" + masked_seed + masked_db
    c = cifrar(os2ip(em), publica)                       # RSAEP
    return i2osp(c, k)


def descifrar_oaep(criptograma: bytes, privada: ClavePrivada, etiqueta: bytes = b"",
                   hash_nombre: str = HASH_POR_DEFECTO) -> bytes:
    """RSAES-OAEP-DECRYPT. Cualquier fallo produce el mismo ErrorDescifrado."""
    h_len = hashlib.new(hash_nombre).digest_size
    k = _k(privada.n)
    if len(criptograma) != k or k < 2 * h_len + 2:
        raise ErrorDescifrado()
    c = os2ip(criptograma)
    if c >= privada.n:
        raise ErrorDescifrado()
    em = i2osp(descifrar_crt(c, privada), k)             # RSADP
    l_hash = hashlib.new(hash_nombre, etiqueta).digest()
    y, masked_seed, masked_db = em[0], em[1:1 + h_len], em[1 + h_len:]
    semilla = _xor(masked_seed, mgf1(masked_db, h_len, hash_nombre))
    db = _xor(masked_db, mgf1(semilla, k - h_len - 1, hash_nombre))
    l_hash2, resto = db[:h_len], db[h_len:]
    # Se buscan todas las condiciones antes de decidir (no revelar cuál falló)
    indice = resto.find(b"\x01")
    ceros_ok = indice >= 0 and resto[:indice] == b"\x00" * indice
    valido = (y == 0) & hmac.compare_digest(l_hash, l_hash2) & ceros_ok
    if not valido:
        raise ErrorDescifrado()
    return resto[indice + 1:]


def cifrar_texto_oaep(texto: str, publica: ClavePublica, etiqueta: bytes = b"") -> list[bytes]:
    """Texto UTF-8 de cualquier longitud, en bloques OAEP independientes."""
    datos = texto.encode("utf-8")
    t = longitud_maxima(publica)
    if t < 1:
        raise ValueError("la clave es demasiado pequeña para OAEP-SHA256 (use >= 1024 bits)")
    return [cifrar_oaep(datos[i:i + t], publica, etiqueta)
            for i in range(0, max(len(datos), 1), t)]


def descifrar_texto_oaep(bloques: list[bytes], privada: ClavePrivada,
                         etiqueta: bytes = b"") -> str:
    return b"".join(descifrar_oaep(b, privada, etiqueta) for b in bloques).decode("utf-8")
