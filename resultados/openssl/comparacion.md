| Operación (RSA-2048) | Alternativa | ms (mediana) | Veces el tiempo de OpenSSL |
|---|---|---:|---:|
| generar clave | OpenSSL | 178.150 | 1.0 |
| generar clave | rsa_edu (criba + Miller-Rabin) | 546.287 | 3.1 |
| cifrar OAEP | OpenSSL | 0.051 | 1.0 |
| cifrar OAEP | rsa_edu | 0.214 | 4.2 |
| descifrar OAEP | OpenSSL (TCR) | 0.394 | 1.0 |
| descifrar OAEP | rsa_edu (TCR) | 11.534 | 29.2 |
| RSADP (c^d mod n) | rsa_edu directo | 36.073 | 91.5 |
| RSADP (c^d mod n) | rsa_edu TCR | 11.464 | 29.1 |
| RSADP (c^d mod n) | rsa_edu TCR + ventana | 8.689 | 22.0 |
| RSADP (c^d mod n) | pow() de Python (en C, sin TCR) | 26.400 | 66.9 |
