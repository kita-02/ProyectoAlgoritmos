# Resultados experimentales definitivos y discusión técnica (Avance 10)

Todos los números de este documento salen de los archivos de
`resultados/definitivo/` y se pueden regenerar con los comandos de la
sección 1. **0 fallas en 373 mediciones**: cada resultado se verificó contra
una referencia externa (`sympy`, `pow` o el mensaje original) y fue igual en
todas las repeticiones (columnas `ok` y `estable` de los CSV).

## 1. Cómo reproducirlos

```bash
python scripts/benchmark.py --solo E1 E2 E3 E4 E5               # config/experimentos.json (~50 min)
python scripts/benchmark.py --config config/definitivo_e6.json \
       --salida resultados/definitivo                            # E6, 512-2048 bits (~5 min)
python scripts/graficar.py resultados/definitivo                 # figuras/ y tablas/
python scripts/ajuste_complejidad.py resultados/definitivo       # ajustes.md (teoría frente a medición)
```

Los tres pasos se encadenan con `python scripts/corrida_experimentos.py --modo completa`
(o `--modo rapida`: los mismos seis experimentos con tamaños reducidos,
`config/rapido.json`, en 2 a 3 minutos). Es lo que ejecuta el botón *Correr
experimentos* de la pestaña **Experimentos (A10)** de la interfaz. Esas corridas
se guardan en `resultados/corrida_completa/` y `resultados/corrida_rapida/`, no
en `resultados/definitivo/`.

| Archivo | Contenido |
|---|---|
| `resultados/definitivo/E1.csv` … `E6.csv` | Una fila por algoritmo e instancia: mediana, mínimo, máximo, coeficiente de variación, operaciones, memoria pico, `ok`, `estable` |
| `resultados/definitivo/metadatos.json` | Fecha, versión de Python, sistema, semilla, hash de la configuración, commit, filas y fallas por experimento |
| `resultados/definitivo/tablas/E*.md` / `.tex` | Tablas resumidas (las de este documento) |
| `resultados/definitivo/figuras/E*.pdf` / `.png` | Gráficos (escala logarítmica donde el crecimiento es exponencial) |
| `resultados/definitivo/ajustes.md` | Ajuste por mínimos cuadrados y comparación con la complejidad teórica |

**Diseño:** semilla 2026, 5 repeticiones cronometradas + 1 de calentamiento, se
reporta la mediana. El conteo de operaciones y la memoria (`tracemalloc`) se
miden en una ejecución aparte, no cronometrada, para no alterar el tiempo.

## 2. Resultados por experimento (tiempo en ms, mediana)

### E1 · Primalidad: división de prueba frente a Miller–Rabin

| bits | División de prueba | Miller–Rabin (20 rondas) | MR determinista | Mejora (división / MR) |
|---:|---:|---:|---:|---:|
| 16 | 0,006 | 0,091 | 0,037 | 0,1× |
| 24 | 0,078 | 0,109 | 0,050 | 0,7× |
| 32 | 1,208 | 0,218 | 0,107 | 5,7× |
| 40 | 17,841 | 0,243 | 0,129 | 76,9× |
| 48 | 286,752 | 0,312 | 0,188 | 948,7× |
| 512 | — | 20,245 | — | — |

Además se probaron 10 números de Carmichael y 8 pseudoprimos fuertes con los
tres métodos: todos fueron clasificados como compuestos.

### E2 · Factorización de semiprimos balanceados

| bits | División | Rho (Floyd) | Brent | División / Rho | Rho / Brent |
|---:|---:|---:|---:|---:|---:|
| 24 | 0,079 | 0,122 | 0,105 | 0,8× | 1,2× |
| 32 | 1,227 | 0,498 | 0,306 | 4,0× | 1,6× |
| 40 | 23,401 | 0,931 | 0,569 | 47,8× | 3,5× |
| 48 | 313,377 | 3,973 | 2,521 | 110,3× | 1,4× |
| 64 | — | 122,156 | 40,564 | — | 2,9× |

### E3 · Exponenciación modular: binaria frente a ventana deslizante

| bits | Multiplicaciones binaria | Multiplicaciones ventana | Ahorro | Tiempo binaria | Tiempo ventana |
|---:|---:|---:|---:|---:|---:|
| 256 | 388 | 310 | 20,0 % | 0,206 | 0,200 |
| 1024 | 1539 | 1197 | 22,2 % | 5,781 | 4,484 |
| 4096 | 6149 | 4666 | 24,1 % | 267,036 | 195,048 |

### E4 · Descifrado de 10 mensajes: directo frente a TCR

| bits | Directo | TCR | Mejora |
|---:|---:|---:|---:|
| 512 | 10,7 | 4,3 | 2,5× |
| 1024 | 55,9 | 21,4 | 2,6× |
| 2048 | 370,4 | 116,9 | 3,2× |
| 4096 | 2626,2 | 751,3 | 3,5× |

### E5 · Generación de un primo: sin criba frente a con criba (misma semilla, mismo primo)

| bits | Sin criba | Con criba | Mejora | Llamadas a MR sin / con criba |
|---:|---:|---:|---:|---:|
| 256 | 17,8 | 5,6 | 2,7× | 71 / 9 |
| 512 | 125,1 | 37,3 | 3,4× | 94 / 16 |
| 1024 | 1 664,7 | 296,4 | 5,6× | 273 / 32 |
| 2048 | 21 991,8 | 3 723,7 | 5,9× | 563 / 79 |

### E6 · Pipeline RSA completo: base (sin criba, directo, binaria) frente a optimizado (criba, TCR, ventana)

| bits | Etapa | Base | Optimizado | Mejora |
|---:|---|---:|---:|---:|
| 512 | total | 59,8 | 20,5 | 2,9× |
| 1024 | total | 650,5 | 150,7 | 4,1× |
| 2048 | claves | 8 412,6 | 1 478,5 | 5,7× |
| 2048 | cifrado | 1,9 | 2,0 | 1,0× |
| 2048 | descifrado | 373,8 | 87,3 | 4,3× |
| 2048 | **total** | **8 778,4** | **1 566,1** | **5,6×** |

Las dos configuraciones generan **la misma clave** y **los mismos cifrados**
y recuperan todos los mensajes.

## 3. Comparación de las alternativas: cuándo conviene cada una

| Problema | Gana en tamaños pequeños | Gana en tamaños grandes | Punto de cruce |
|---|---|---|---|
| Primalidad | División de prueba | Miller–Rabin (determinista hasta 3,18 × 10²³) | ≈ 24–32 bits |
| Factorización | División de prueba | Brent (Rho de Floyd queda entre ambos) | ≈ 24–28 bits |
| Exponenciación | Empate (≤ 256 bits) | Ventana deslizante | ≈ 512 bits |
| Descifrado | TCR siempre | TCR (la mejora crece con b) | — |
| Generar primos | Criba siempre | Criba (la mejora crece con b) | — |
| Cifrado (e = 65537) | Empate | Empate | La ventana no ayuda con un exponente de 17 bits |

## 4. Contraste con el análisis de complejidad (20 de 20 ajustes coinciden)

| Experimento | Teoría | Medido | ¿Coincide? |
|---|---|---|---|
| E1 división de prueba | $O(2^{b/2})$: × 1,41 por bit | × 1,41 por bit (pendiente 0,492, $R^2 = 1,00$) | Sí |
| E2 división | $O(2^{b/2})$ | pendiente 0,505 ($R^2 = 0,999$) | Sí |
| E2 Rho / Brent | $O(2^{b/4})$: pendiente 0,25 | 0,267 / 0,222 ($R^2 = 0,98$) | Sí |
| E3 multiplicaciones | binaria $1{,}5\,b$; ventana $\approx 1{,}18\,b$ | 1,506 b; 1,172 b | Sí (exacto) |
| E3 / E4 tiempo | $O(b^3)$ con multiplicación escolar | exponente 2,48–2,65 | Sí, por debajo (ver 5.1) |
| E4 mejora del TCR | hasta 4× | 2,5× → 3,5× al crecer b | Sí, tiende a 4 |
| E5 llamadas a MR evitadas | $1 - \prod_{p<2000}(1 - 1/p) \approx 85{,}3\,\%$ | 86,4 % | Sí |
| E6 base / optimizado | crecimiento $O(b^4)$ (b candidatos × MR $O(b^3)$) | exponente 3,60 / 3,13 | Sí, por debajo (ver 5.1) |

## 5. Diferencias entre teoría y medición, y por qué

1. **Los exponentes de tiempo quedan por debajo del teórico** (2,5 en vez de 3 en
   E3/E4; 3,1–3,6 en vez de 4 en E6). Dos causas: (a) CPython multiplica enteros
   grandes con Karatsuba, $O(b^{1,585})$, no con el método escolar $O(b^2)$; y (b) cada
   operación tiene un costo fijo del intérprete que pesa más en tamaños pequeños.
   Es una **propiedad esperada** del entorno, no un error.
2. **El TCR no llega a 4×** (3,5× a 4096 bits): la recombinación de Garner y el
   costo fijo se reparten entre menos trabajo útil en claves pequeñas. La mejora
   crece con b, como predice el modelo.
3. **El cifrado no mejora en E6** (1,0×): con $e = 65537 = 2^{16} + 1$ hay solo 17
   multiplicaciones; la tabla de la ventana no se amortiza. Es una **decisión
   correcta** del diseño mantener el cifrado igual.
4. **Rho/Brent no es monótona** (3,5× a 40 bits, 1,4× a 48 bits): Pollard Rho es
   aleatorizado y su costo depende de cuándo aparece el ciclo; con 3 instancias
   por tamaño la variación entre instancias es grande.
5. **Miller–Rabin es más lento que la división en números pequeños** (≤ 24 bits):
   cada ronda es una exponenciación completa, mientras que la división termina en
   unas pocas iteraciones. Confirma el punto de cruce que predice la teoría.

## 6. Limitaciones

- **E6 se midió hasta 2048 bits, no 4096**: con 4096 bits, la generación de claves
  base (sin criba) en Python puro tarda más de una hora por corrida. El descifrado
  a 4096 bits sí está medido (E4) y la clave de 4096 bits se valida en
  `tests/test_escala_rsa.py`.
- **División de prueba hasta 48 bits** y **Rho hasta 64 bits**: más allá el tiempo
  crece exponencialmente (es justamente lo que se quería mostrar).
- **Implementación en Python**: los tiempos absolutos son ≈ 10 veces mayores que
  con GMP (`scripts/prototipo_gmpy2.py`); las comparaciones son válidas entre
  alternativas, no frente a bibliotecas de producción.
- **Memoria**: el pico es pequeño en todos los casos (≤ 41 KiB); no fue una variable
  discriminante entre alternativas.

## 7. Variables no controladas y amenazas a la validez

| Amenaza | Tipo | Efecto | Mitigación |
|---|---|---|---|
| Carga del sistema y otros procesos en la máquina (durante E1–E5 hubo procesos ligeros en paralelo) | Interna | Ruido en los tiempos | Mediana de 5 repeticiones, calentamiento, recolector de basura desactivado; CV mediano 1,5–7,7 % |
| Frecuencia variable de la CPU, caché, máquina virtual en la nube | Interna | Ruido entre corridas | Conteo de operaciones, que no depende de la máquina; la conclusión se apoya en ambos |
| Variación entre semillas en algoritmos aleatorizados (E5: un primo de 2048 bits sin criba tarda entre 6,6 s y 156 s) | Interna | Una sola semilla puede dar conclusiones falsas | 5 instancias por tamaño en E5, 3 semillas en E6; comparaciones **pareadas** (misma semilla con y sin criba) |
| Pocas instancias por tamaño en E2 (3) | Estadística | Pendiente de Rho/Brent con $R^2$ de 0,98 | Ajuste sobre todo el rango 32–64 bits, no sobre un punto |
| Instancias generadas por nosotros | Externa | Podrían no representar entradas reales | Se incluyen instancias conocidas (Carmichael, pseudoprimos fuertes, Mersenne) y claves FIPS 186-5 |
| Oráculo `sympy` | De constructo | Si fallara, validaríamos mal | Es una implementación independiente (BPSW); además se compara con `pow` y con OpenSSL (pruebas IO) |
| Una sola máquina y una versión de Python (3.13, Linux) | Externa | Los tiempos absolutos no se generalizan | Se reportan en `metadatos.json`; las relaciones (mejoras, exponentes) sí son comparables |
| E6 en una corrida separada | Interna | Condiciones algo distintas a E1–E5 | Se registra en `metadatos.json` (campo `nota`) |

## 8. Oportunidades de optimización

- Usar `gmpy2` para la aritmética: ≈ 10× en exponenciación, sin cambiar los algoritmos.
- Ventana de ancho fijo con exponentes conocidos (precomputar la tabla de $d_p$, $d_q$).
- Criba incremental: actualizar los residuos del candidato en lugar de recalcularlos.
- Reducción de Montgomery para evitar divisiones en las multiplicaciones modulares.
- Paralelizar la búsqueda de p y q (son independientes).

### Comparación con OpenSSL (RSA-2048)

`python scripts/comparar_openssl.py --rep 9` mide, con la misma clave y los
mismos mensajes, y después de verificar que los resultados coinciden con los de
OpenSSL 3.0 (biblioteca `cryptography`), la mediana de cada operación
(`resultados/openssl/`):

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

OpenSSL descifra unas 22 veces más rápido que nuestra mejor variante: usa
aritmética de precisión múltiple en C y ensamblador, con multiplicación de
Montgomery. La diferencia es de implementación, no de algoritmo: OpenSSL
también usa el TCR, y nuestro TCR con ventana en Python es 3 veces más rápido
que `pow()` de C sin TCR. Es la misma conclusión del prototipo con `gmpy2`.

## Referencias

- T. H. Cormen et al., *Introduction to Algorithms*, 4.ª ed., MIT Press, 2022, cap. 31.
- D. E. Knuth, *The Art of Computer Programming, Vol. 2*, 3.ª ed., 1997 (exponenciación, Karatsuba).
- R. P. Brent, «An improved Monte Carlo factorization algorithm», *BIT*, 20(2), 1980.
- J.-J. Quisquater y C. Couvreur, «Fast decipherment algorithm for RSA», *Electronics Letters*, 18(21), 1982.
- C. Wohlin et al., *Experimentation in Software Engineering*, Springer, 2012 (amenazas a la validez).
