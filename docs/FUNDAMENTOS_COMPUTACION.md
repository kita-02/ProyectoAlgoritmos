# Fundamentos de computación aplicados (Avance 9, indicador AG-C7.1)

Este documento identifica qué fundamentos de computación sostienen la
solución y **dónde se aplican en el código, las pruebas y el análisis**. Sigue
la sección 3 del informe final que pide la descripción del proyecto (AG_C07).

## 1. Algoritmos y estructuras de datos

| Fundamento | Dónde se aplica | Alternativa comparada |
|---|---|---|
| Algoritmo de Euclides y Euclides extendido | `aritmetica.mcd`, `euclides_extendido`, `inverso_modular` | — (base de todo RSA) |
| Exponenciación por cuadrados (divide y vencerás sobre los bits) | `aritmetica.exp_modular_rapida` | ingenua O(e) frente a binaria O(log e) |
| Ventana deslizante con tabla precalculada | `aritmetica.exp_modular_ventana`, `ventana_optima` | binaria frente a ventana |
| Algoritmos aleatorizados (Monte Carlo) | `primalidad.miller_rabin` | división de prueba (exacta) |
| Criba de Eratóstenes | `primalidad.criba_eratostenes`, `pasa_criba` | generación sin criba |
| Detección de ciclos (Floyd y Brent) | `factorizacion.pollard_rho`, `pollard_rho_brent` | división de prueba |
| Teorema Chino del Resto (Garner) | `rsa.descifrar_crt` | descifrado directo |
| Pila explícita en lugar de recursión | `factorizacion.factorizar` | — (evita el límite de recursión) |
| `dataclass(frozen=True)` (inmutabilidad) | `ClavePublica`, `ClavePrivada`, `KeyPair`, `ConfigPipeline` | — |
| Tabla de búsqueda inmutable | `PRIMOS_PEQUENOS` (303 primos), `BASES_DETERMINISTAS` | — |

## 2. Complejidad temporal y espacial

$b$ = bits de la entrada, $M(b)$ = costo de multiplicar dos enteros de $b$ bits
($O(b^2)$ escolar; CPython usa Karatsuba, $O(b^{1,585})$, para enteros grandes).

| Algoritmo | Tiempo (peor caso) | Caso promedio / esperado | Espacio | Operación dominante |
|---|---|---|---|---|
| Euclides extendido | $O(\log n)$ divisiones | igual | $O(1)$ enteros | división con resto |
| Exponenciación binaria | $2\lfloor\log_2 e\rfloor + 1$ productos | $1{,}5 \log_2 e$ | $O(1)$ enteros | multiplicación modular |
| Ventana deslizante ($k$) | $\log_2 e + \log_2 e/(k+1) + 2^{k-1}$ | igual | $O(2^{k-1})$ enteros (tabla) | multiplicación modular |
| División de prueba | $O(\sqrt n) = O(2^{b/2})$ | sale antes si hay factor pequeño | $O(1)$ | división con resto |
| Miller–Rabin ($r$ rondas) | $O(r \, b \, M(b))$ | sale en la 1.ª ronda si es compuesto | $O(1)$ | exponenciación modular |
| Generar primo ($b$ bits) | no acotado (aleatorio) | $\approx b \ln 2 / 2$ candidatos × MR | $O(1)$ + tabla de 303 primos | exponenciación modular |
| Pollard Rho / Brent | no acotado | $O(n^{1/4})$ iteraciones (heurístico) | $O(1)$ | mcd / multiplicación |
| Descifrado directo | $O(b \, M(b))$ | igual | $O(1)$ | multiplicación de $b$ bits |
| Descifrado TCR | $2 \cdot O(\tfrac{b}{2} M(\tfrac{b}{2}))$ | hasta 4× menos que el directo | $O(1)$ | multiplicación de $b/2$ bits |

Los tres casos (peor, promedio, amortizado) se distinguen solo donde cambian:
la división de prueba y Miller–Rabin terminan antes con compuestos (peor caso
= primo); Rho no tiene cota en el peor caso, por eso existe `max_iter`.

## 3. Corrección: invariantes, precondiciones y validación

- Invariantes de bucle documentados en el código y comprobados en pruebas:
  Euclides extendido ($a_0 x_0 + b_0 y_0 = a$), exponenciación
  ($r \cdot b^e \equiv B^E$), ventana deslizante ($r \equiv g^{\lfloor e/2^j \rfloor}$).
- Precondiciones y poscondiciones de cada función pública: tabla de la
  sección 5 de [`MODELO_COMPUTACIONAL.md`](MODELO_COMPUTACIONAL.md).
- Validación con cinco mecanismos: oráculo externo (`sympy`, `pow`, OpenSSL),
  invariantes, comparación cruzada entre alternativas, pruebas por propiedades
  (Hypothesis) e instancia resuelta a mano (`python -m rsa_edu modelo`).

## 4. Programación, arquitectura y organización

- **Arquitectura en capas**: `aritmetica` → `primalidad` → `factorizacion` → `rsa`
  → `pipeline`/CLI/interfaz. Cada módulo solo importa capas inferiores, así cada
  algoritmo se prueba y se mide por separado.
- **Inyección del contador y del generador aleatorio** (`cont=`, `rng=`): el mismo
  código sirve para producción, pruebas reproducibles y medición, sin variables
  globales.
- **Errores explícitos**: precondiciones violadas lanzan `ValueError`/`TypeError`;
  la CLI los convierte en un mensaje y código de salida 1.
- **Reproducibilidad**: semillas fijas, `metadatos.json` con la versión de Python y
  el hash de la configuración, rutas relativas.

## 5. Pruebas por tipo

| Tipo | Archivos | Ejemplos |
|---|---|---|
| Unitarias y parametrizadas | `test_aritmetica`, `test_primalidad`, `test_factorizacion`, `test_rsa` | A1–A8, P1–P11, F1–F9, R1–R12 |
| Límite | mismos archivos | $n \in \{0, 1, 2, 3\}$, $m \in \{0, n-1\}$, $e = 0$, $m = 1$ |
| Adversas | mismos archivos y `test_formatos` | Carmichael, pseudoprimos fuertes, ψ₁₂, claves alteradas |
| Por propiedades | `test_propiedades` | Hypothesis: Bézout, ida y vuelta RSA |
| Integración | `test_integracion`, `test_demo_completa`, `test_interfaz_*` | CLI, pipeline, demo de extremo a extremo |
| Modelo | `test_modelo` | M1–M6 |
| **Escala** | `test_escala_*` (`pytest -m escala`) | claves de 4096 bits, Mersenne de 2281 bits, semiprimos de 80 bits |
| Interoperabilidad | `test_interoperabilidad` | claves aceptadas por OpenSSL y viceversa |
| Experimentos | `test_experimentos` | X1–X6 (formato, reproducibilidad, coherencia) |

## 6. Relación entre fundamentos y decisiones de implementación

| Fundamento | Decisión que provocó |
|---|---|
| Exponenciación $O(\log e)$ | Sin ella RSA es inviable: con $e$ de 2048 bits la ingenua haría $2^{2048}$ productos |
| Cota $4^{-r}$ de Rabin | $r = 20$ por defecto; bases aleatorias por encima de ψ₁₂ |
| Densidad de primos ($\approx 1/\ln n$) | Criba previa: evita ≈ 85 % de las exponenciaciones al generar primos |
| Paradoja del cumpleaños | Pollard Rho en lugar de división de prueba para el ataque |
| Costo $M(b)$ superlineal | TCR: dos exponenciaciones de $b/2$ bits en vez de una de $b$ |
| Límite de recursión de Python | Pila explícita en `factorizar` |
| Enteros de JSON en otras herramientas (53 bits) | Enteros grandes guardados como texto en `formatos.py` |
