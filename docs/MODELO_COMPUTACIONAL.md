# Modelo computacional del problema (Avance 8)

Este documento escribe de forma explícita el modelo matemático que resuelve
`rsa_edu` y muestra **dónde está cada parte del modelo en el código**. La
correspondencia se comprueba automáticamente sobre una instancia pequeña y
reproducible con:

```bash
python -m rsa_edu modelo                          # ejemplo manual: p=61, q=53, e=17, m=65
python -m rsa_edu modelo -p 89 -q 97 -e 0 -m 1234 # otra instancia (e elegido automáticamente)
python -m rsa_edu modelo --correspondencia        # solo la tabla modelo -> código
pytest tests/test_modelo.py                       # pruebas M1-M6
```

El modelo está escrito como datos en `src/rsa_edu/modelo.py` (tupla `MODELO`),
de modo que la tabla de la sección 7 y la verificación de la sección 8 salen
del mismo lugar y no pueden contradecirse.

## 1. El problema

Dado un par de primos $p, q$ (o un tamaño de clave $b$ en bits) y un mensaje
$m$, construir un par de claves RSA, cifrar y descifrar $m$, y hacerlo con el
menor costo posible entre alternativas algorítmicas que producen **el mismo
resultado**. Los subproblemas son: decidir primalidad, generar primos,
exponenciación modular, inverso modular, descifrado (directo o TCR) y
factorización (el «ataque» que muestra por qué el tamaño de $n$ importa).

## 2. Componentes del modelo

**Entradas**
- $p, q$: primos distintos, o un tamaño $b$ (par, $b \ge 16$) para claves aleatorias.
- $e$: exponente público, $1 < e < \varphi(n)$ (65537 por defecto, o el menor impar coprimo).
- $m$: mensaje entero, $0 \le m < n$ (o texto UTF-8 que se parte en bloques).
- $\theta = (r, k, \text{criba}, \text{tcr}, \text{semilla})$: rondas de Miller–Rabin
  ($r = 20$), ancho de ventana $k$, uso de criba y de TCR, y semilla (2026).

**Variables**
- $n = p\,q$, $\varphi(n) = (p-1)(q-1)$, $\lambda(n) = \operatorname{mcm}(p-1, q-1)$.
- $d = e^{-1} \bmod \varphi(n)$ (claves dadas) o $d = e^{-1} \bmod \lambda(n)$ (claves FIPS 186-5).
- $d_p = d \bmod (p-1)$, $d_q = d \bmod (q-1)$, $q_{inv} = q^{-1} \bmod p$ (TCR).
- $n - 1 = 2^s d'$ con $d'$ impar (Miller–Rabin).
- $c = m^e \bmod n$ y $m' = c^d \bmod n$.
- Costo: tiempo $T$ y operaciones elementales (multiplicaciones modulares, divisiones,
  mcd, iteraciones).

**Restricciones**
- $p, q$ primos, $p \ne q$, $\gcd(e, \varphi(n)) = 1$, $0 \le m < n$.
- Claves aleatorias: $n$ con exactamente $b$ bits, $|p - q| > 2^{b/2-100}$, $d > 2^{b/2}$,
  $\gcd(e, p-1) = \gcd(e, q-1) = 1$ (FIPS 186-5).
- Límites de cómputo: división de prueba hasta $2^{48}$; Pollard Rho hasta $2^{64}$.

**Supuestos**
- Enteros de precisión arbitraria (`int` de Python): no hay desbordamiento.
- Aleatoriedad reproducible con `random.Random(semilla)` en experimentos; en claves reales,
  `secrets.SystemRandom`.
- Las referencias (`pow`, `math`, `sympy`) solo validan; nunca reemplazan la implementación.

**Función objetivo**

$$\min_{a \in \text{alternativas}} \ \text{costo}(a, x) \quad \text{sujeto a} \quad \text{salida}(a, x) = \text{salida correcta}(x)$$

donde el costo se mide en operaciones (independiente de la máquina) y en tiempo.

**Propiedades de corrección**
- $e\,d \equiv 1 \pmod{\varphi(n)}$ (o $\lambda(n)$).
- $\text{Dec}(\text{Enc}(m)) = m$ para todo $0 \le m < n$, con descifrado directo y por TCR.
- Factorización: el producto de los factores es $n$ y todos son primos.
- Primalidad: exacta para $n < 3{,}18 \times 10^{23}$ (12 bases); error $\le 4^{-r}$ por encima.

## 3. Requisitos del caso de uso y componentes que los satisfacen

Caso de uso: un estudiante de criptografía quiere generar claves RSA, cifrar
y descifrar, ver por qué es seguro (el ataque por factorización) y comparar
cuánto cuesta cada alternativa algorítmica.

| Requisito | Descripción | Componentes del modelo | Evidencia |
|---|---|---|---|
| RF1 | Decidir si un entero es primo (exacto bajo ψ₁₂, error ≤ 4⁻ʳ por encima) | es_primo(n) ⇔ n primo; n − 1 = 2ˢ·d′; θ = (r, k, criba, tcr, semilla) | P1–P11, S-P1–S-P7, E1 |
| RF2 | Generar un par de claves válido a partir de p, q o de un tamaño b | p, q; e; n = p·q; φ(n) = (p−1)(q−1); λ(n) = mcm(p−1, q−1); d = e⁻¹ mod φ(n); p, q primos; p ≠ q; mcd(e, φ(n)) = 1 | R1–R5, S-R1, M2 |
| RF3 | Cifrar y descifrar recuperando exactamente el mensaje | m; c = mᵉ mod n; m′ = cᵈ mod n; 0 ≤ m < n; Dec(Enc(m)) = m; e·d ≡ 1 (mod φ(n)) | R1–R2, R6–R8, S-R2, S-R3 |
| RF4 | Descifrar más rápido sin cambiar el resultado (TCR) | dₚ, d_q, q_inv; min ops(alternativa) s.a. m′ = m | R6, S-R5, E4 |
| RF5 | Mostrar el ataque: factorizar n y recuperar d | ∏ factores = n, todos primos | F1–F9, S-F1–S-F5, E2 |
| RF6 | Comparar alternativas con métricas reproducibles | T, ops; min ops(alternativa) s.a. m′ = m; aleatoriedad reproducible | X1–X6, E1–E6, resultados/definitivo |
| RNF1 | Trabajar con enteros de miles de bits sin desbordamiento | int de precisión arbitraria | S-A1, S-P1, S-R1 |

## 4. Justificación de la abstracción

- **Mensaje como entero** $0 \le m < n$: RSA opera en $\mathbb{Z}_n$; el texto se
  reduce a esto partiéndolo en bloques (`rsa.cifrar_texto`), así el modelo no
  necesita tratar cadenas.
- **Costo como número de operaciones**: el tiempo depende de la máquina y del
  intérprete; las multiplicaciones modulares y divisiones no. Por eso la
  función objetivo se mide con el `Contador` y el tiempo se usa como
  confirmación (experimentos E1–E6).
- **Primalidad probabilística aceptada**: se acepta un error $\le 4^{-20}$ por encima
  de $\psi_{12}$ porque una prueba exacta (AKS, ECPP) es mucho más lenta y el
  error es menor que la probabilidad de un fallo de hardware.
- **Sin relleno OAEP** en este modelo: el objetivo es estudiar los algoritmos de
  teoría de números; el relleno no cambia la aritmética (transforma m antes de
  RSAEP). RSAES-OAEP está implementado aparte en `oaep.py` y reutiliza las
  mismas primitivas RSAEP y RSADP del modelo.

## 5. Precondiciones, poscondiciones e invariantes

| Función | Precondición | Poscondición / invariante |
|---|---|---|
| `aritmetica.euclides_extendido(a, b)` | $a, b \ge 0$ | devuelve $(g, x, y)$ con $ax + by = g = \gcd(a,b)$; invariante $a_0 x_0 + b_0 y_0 = a$ en cada iteración |
| `aritmetica.exp_modular_rapida(b, e, m)` | $e \ge 0$, $m \ge 1$ | $= b^e \bmod m$; invariante $r \cdot b^{e} \equiv B^{E} \pmod m$; a lo más $2\lfloor\log_2 e\rfloor + 1$ productos |
| `primalidad.miller_rabin_determinista(n)` | $n < \psi_{12}$ (si no, `ValueError`) | `True` $\iff$ $n$ primo |
| `primalidad.generar_primo(b, rng)` | $b \ge 2$ | primo de exactamente $b$ bits; con la misma semilla, igual con y sin criba |
| `factorizacion.factorizar(n)` | $n \ge 1$ entero | lista ordenada $F$ con $\prod F = n$ y todo $f \in F$ primo |
| `rsa.generar_claves(p, q, e)` | $p \ne q$ primos, $\gcd(e, \varphi) = 1$ | $n = pq$, $ed \equiv 1 \pmod{\varphi}$ |
| `rsa.cifrar(m, pub)` / `descifrar(c, priv)` | $0 \le m, c < n$ | $\text{Dec}(\text{Enc}(m)) = m$ |

Las precondiciones se hacen cumplir en el código (lanzan `ValueError` o
`TypeError`) y las poscondiciones se comprueban en las pruebas.

## 6. Criterios de validez y limitaciones del modelo

**El modelo es válido si**, para toda instancia que cumple las restricciones:
(1) cada valor del código coincide con la referencia independiente
(`python -m rsa_edu modelo`), (2) las propiedades de corrección se cumplen en
todas las pruebas, incluidas las de escala, y (3) los costos medidos siguen el
orden de crecimiento que predice el análisis (`resultados/definitivo/ajustes.md`).

**Limitaciones del modelo**
- La función objetivo cuenta operaciones de igual peso, pero una multiplicación
  de 2048 bits cuesta más que una de 1024: por eso el TCR, con casi el mismo
  número de productos, es más rápido (sus números son de la mitad de bits).
- El tiempo medido incluye el costo fijo del intérprete de Python, que no está en
  el modelo; por eso los exponentes medidos quedan por debajo de los teóricos.
- La seguridad no está modelada más allá del ataque por factorización
  (no hay canales laterales, relleno ni ataques de mensaje elegido).
- La complejidad de Pollard Rho, $O(n^{1/4})$, es heurística: supone que
  $x^2 + c$ se comporta como una función aleatoria.

## 7. Correspondencia modelo → código

| Tipo | Componente | Definición | Implementación en el código |
|---|---|---|---|
| entrada | p, q | dos primos distintos (o un tamaño b en bits) | `argumentos de rsa.generar_claves(p, q, e) / generar_claves_aleatorias(b)` |
| entrada | e | exponente público, 1 < e < φ(n) | `argumento e; por defecto rsa.elegir_e (65537 o el menor impar coprimo)` |
| entrada | m | mensaje como entero, 0 ≤ m < n | `argumento m de rsa.cifrar(m, publica)` |
| entrada | θ = (r, k, criba, tcr, semilla) | parámetros: rondas de MR, ancho de ventana, criba, TCR, semilla | `primalidad.RONDAS_POR_DEFECTO, aritmetica.ventana_optima, pipeline.ConfigPipeline` |
| variable | n = p·q | módulo RSA | `ClavePublica.n (dataclass inmutable)` |
| variable | φ(n) = (p−1)(q−1) | función de Euler | `variable phi en rsa.generar_claves` |
| variable | λ(n) = mcm(p−1, q−1) | función de Carmichael (FIPS 186-5) | `rsa.lambda_carmichael(p, q) → aritmetica.mcm` |
| variable | d = e⁻¹ mod φ(n) | exponente privado | `ClavePrivada.d ← aritmetica.inverso_modular → euclides_extendido` |
| variable | dₚ, d_q, q_inv | parámetros del TCR | `propiedades ClavePrivada.dp, .dq, .qinv` |
| variable | n − 1 = 2ˢ·d′ | descomposición para Miller–Rabin | `primalidad.descomponer(n) → (s, d′)` |
| variable | c = mᵉ mod n | criptograma | `rsa.cifrar → aritmetica.exp_modular_rapida (o exp_modular_ventana)` |
| variable | m′ = cᵈ mod n | mensaje recuperado | `rsa.descifrar (directo) o rsa.descifrar_crt (TCR, Garner)` |
| variable | T, ops | costo medido: tiempo y operaciones elementales | `contador.Contador (mult_mod, div_mod, mcd, iteraciones); time.perf_counter` |
| restricción | p, q primos | p y q deben ser primos | `primalidad.es_primo (en rsa.generar_claves lanza ValueError si no)` |
| restricción | p ≠ q | primos distintos | `comprobación p == q → ValueError en rsa.generar_claves` |
| restricción | mcd(e, φ(n)) = 1 | e invertible módulo φ(n) | `aritmetica.mcd en rsa.generar_claves` |
| restricción | 0 ≤ m < n | el mensaje cabe en el módulo | `validación en rsa.cifrar / descifrar (ValueError)` |
| supuesto | int de precisión arbitraria | los enteros no se desbordan (int nativo de Python) | `todo el paquete usa int; formatos guarda enteros grandes como texto` |
| supuesto | aleatoriedad reproducible | random.Random(semilla) en experimentos; secrets.SystemRandom en claves reales | `parámetro rng de miller_rabin, generar_primo, pollard_rho` |
| objetivo | min ops(alternativa) s.a. m′ = m | minimizar el costo manteniendo la corrección | `comparación directo vs TCR y binaria vs ventana con Contador` |
| corrección | e·d ≡ 1 (mod φ(n)) | d es inverso de e | `invariante de inverso_modular; probado en test_rsa y test_modelo` |
| corrección | Dec(Enc(m)) = m | RSA recupera el mensaje | `rsa.descifrar(rsa.cifrar(m)) y descifrar_crt; pruebas R1–R2` |
| corrección | ∏ factores = n, todos primos | factorización correcta | `factorizacion.factorizar; pruebas F1–F4` |
| corrección | es_primo(n) ⇔ n primo | exacto si n < 3,18×10²³; error ≤ 4⁻ʳ si no | `primalidad.miller_rabin_determinista / miller_rabin; pruebas P1–P11` |

## 8. Comprobación con la instancia pequeña (p = 61, q = 53, e = 17, m = 65)

Cada fila compara el valor que calcula la biblioteca con una referencia
independiente (`pow`, `math.gcd`, `math.lcm` y una división de prueba ingenua)
y, al final, con los valores del ejemplo resuelto a mano (informe, sección 5.6).

```text
Instancia: {'p': 61, 'q': 53, 'e': 17, 'm': 65}
tipo         componente                       valor                          referencia                     ok
restricción  p, q primos                      (True, True)                   (True, True)                   sí
restricción  p ≠ q                            True                           True                           sí
entrada      p, q                             (61, 53)                       (61, 53)                       sí
entrada      e                                17                             17                             sí
entrada      θ = (r, k, criba, tcr, semilla)  2026                           2026                           sí
variable     n = p·q                          3233                           3233                           sí
variable     φ(n) = (p−1)(q−1)                3120                           3120                           sí
variable     λ(n) = mcm(p−1, q−1)             780                            780                            sí
restricción  mcd(e, φ(n)) = 1                 1                              1                              sí
variable     d = e⁻¹ mod φ(n)                 2753                           2753                           sí
variable     dₚ, d_q, q_inv                   (53, 49, 38)                   (53, 49, 38)                   sí
corrección   e·d ≡ 1 (mod φ(n))               1                              1                              sí
variable     n − 1 = 2ˢ·d′                    (2, 15, 60)                    (2, 15, 60)                    sí
restricción  0 ≤ m < n                        True                           True                           sí
entrada      m                                65                             65                             sí
variable     c = mᵉ mod n                     2790                           2790                           sí
variable     m′ = cᵈ mod n                    (65, 65)                       (65, 65)                       sí
corrección   Dec(Enc(m)) = m                  65                             65                             sí
objetivo     min ops(alternativa) s.a. m′ = m {'directo': 16, 'tcr': 19, ... None                           sí
variable     T, ops                           16                             16                             sí
corrección   ∏ factores = n, todos primos     (3233, True)                   (3233, True)                   sí
corrección   es_primo(n) ⇔ n primo            (True, False, True, True)      (True, False, True, True)      sí
supuesto     int de precisión arbitraria      True                           True                           sí
supuesto     aleatoriedad reproducible        [53, 61]                       [53, 61]                       sí
corrección   es_primo(n) ⇔ n primo            (True, False)                  (True, False)                  sí
corrección   n (a mano)                       3233                           3233                           sí
corrección   phi (a mano)                     3120                           3120                           sí
corrección   lam (a mano)                     780                            780                            sí
corrección   d (a mano)                       2753                           2753                           sí
corrección   c (a mano)                       2790                           2790                           sí
corrección   dp (a mano)                      53                             53                             sí
corrección   dq (a mano)                      49                             49                             sí
corrección   qinv (a mano)                    38                             38                             sí
Componentes comprobados: 33/33 -> el código implementa el modelo
```

Lectura de la fila «objetivo»: con la misma salida ($m' = 65$), cada alternativa
hace un número distinto de multiplicaciones. En una instancia tan pequeña el TCR
hace incluso algunas más (19 frente a 16), pero sobre números de la mitad de bits;
su ventaja aparece al crecer $n$ (experimento E4).

## 9. Dónde se usa cada componente en el flujo del sistema

1. **Entrada** → `__main__.py` (CLI) o `interfaz/` (ventana) leen $p, q, e, m$ o un archivo con `formatos.cargar_claves`.
2. **Validación de restricciones** → `rsa.generar_claves`, `rsa.cifrar`, `formatos.cargar_claves` (lanzan `ValueError`).
3. **Variables** → `rsa.KeyPair` (`ClavePublica`, `ClavePrivada`) guarda $n, e, d, p, q$ y deriva $d_p, d_q, q_{inv}$.
4. **Algoritmos** → `primalidad`, `aritmetica`, `factorizacion` (cada uno con dos o más alternativas).
5. **Objetivo** → `contador.Contador` y `scripts/benchmark.py` miden el costo de cada alternativa.
6. **Corrección** → `tests/` (pruebas A, P, F, R, M) y `modelo.verificar_instancia`.

## Referencias

- R. L. Rivest, A. Shamir y L. Adleman, «A method for obtaining digital signatures and public-key cryptosystems», *Communications of the ACM*, 21(2), 1978.
- T. H. Cormen et al., *Introduction to Algorithms*, 4.ª ed., MIT Press, 2022, cap. 31.
- NIST, *Digital Signature Standard (DSS)*, FIPS 186-5, 2023 (apéndice A.1).
- J.-J. Quisquater y C. Couvreur, «Fast decipherment algorithm for RSA public-key cryptosystem», *Electronics Letters*, 18(21), 1982.
- J. Sorenson y J. Webster, «Strong pseudoprimes to twelve prime bases», *Mathematics of Computation*, 86(304), 2017.
