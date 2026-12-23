# Técnica avanzada central: primalidad probabilística para generar claves RSA (Avance 9)

La línea del proyecto es una *biblioteca educativa de teoría de números y
cifrado*. La técnica avanzada que sostiene todo el sistema es la **prueba de
primalidad de Miller–Rabin** usada para **generar los primos de RSA**: sin
ella no se pueden crear claves de 2048 bits en un tiempo razonable, porque la
división de prueba necesitaría del orden de 2¹⁰²⁴ divisiones.

En la biblioteca la técnica tiene tres piezas, todas en `src/rsa_edu/primalidad.py`:

| Pieza | Función | Qué hace |
|---|---|---|
| Miller–Rabin aleatorio | `miller_rabin(n, rondas=20, rng)` | `r` bases al azar en [2, n−2]. Error ≤ 4⁻ʳ |
| Miller–Rabin determinista | `miller_rabin_determinista(n)` | 12 bases fijas 2, 3, …, 37. Exacto para n < ψ₁₂ ≈ 3,18 × 10²³ |
| Fachada | `es_primo(n)` | Determinista bajo ψ₁₂, aleatorio por encima |
| Generación de primos | `generar_primo(b, rng, criba=True)` | Candidato impar de b bits → criba (primos < 2000) → `es_primo` |

## 1. Cómo funciona

Se escribe n − 1 = 2ˢ · d con d impar. Si n es primo, para toda base a:

- aᵈ ≡ 1 (mod n), o
- a^(2ʲ·d) ≡ −1 (mod n) para algún 0 ≤ j < s,

porque las únicas raíces cuadradas de 1 módulo un primo son ±1. Una base que
no cumple ninguna de las dos condiciones es un **testigo** de que n es compuesto.
Rabin demostró que, si n es compuesto, a lo más ¼ de las bases mienten; con r
bases independientes, el error es ≤ 4⁻ʳ (con r = 20, ≤ 9,1 × 10⁻¹³).

## 2. Demostración

```bash
python scripts/demo_tecnica_avanzada.py               # 1024 y 2048 bits
pytest -m escala tests/test_escala_primalidad.py      # pruebas S-P1 a S-P7
```

La demostración comprueba sola cada punto y termina con código 0:

1. **561 (Carmichael)** pasa la prueba de Fermat con varias bases, pero la base 2
   es testigo en Miller–Rabin: 263 → 166 → 67 → 1 llega a 1 sin pasar por −1.
2. **2047 = 23 × 89** engaña a la base 2 (mentiroso fuerte) pero no a la 3.
3. **ψ₁₂ = 318 665 857 834 031 151 167 461** es compuesto y engaña a **las 12
   bases fijas**. Por eso el modo determinista se niega a responder desde ese
   número, y la fachada usa bases aleatorias, que sí lo detectan.
4. **Generación de primos de 1024 y 2048 bits**: muestra los candidatos probados,
   el porcentaje de exponenciaciones que evita la criba y el tiempo. Con la
   misma semilla da el mismo primo con y sin criba (generadores separados).

## 3. Requisitos

- Exponenciación modular rápida (`aritmetica.exp_modular_rapida`): cada ronda es
  una exponenciación de O(b) multiplicaciones de b bits, es decir, O(b³) con
  multiplicación escolar.
- n impar y mayor que 3 (los casos triviales se resuelven aparte).
- Una fuente de aleatoriedad para las bases: `secrets.SystemRandom` para claves
  reales y `random.Random(semilla)` para experimentos reproducibles.
- Para generar primos: una criba de primos pequeños (303 primos < 2000) y un
  generador de candidatos con el bit alto y el bit bajo en 1.

## 4. Limitaciones

- **Es probabilística** por encima de ψ₁₂: "primo" significa "primo con error
  ≤ 4⁻²⁰". "Compuesto", en cambio, siempre es seguro.
- **No da un certificado de primalidad** (como ECPP o AKS) ni dice cuáles son los
  factores: solo responde sí o no.
- **Con bases fijas es atacable**: existen compuestos construidos para engañar a
  un conjunto fijo de bases (ψ₁₂ es el ejemplo). Por eso las bases fijas solo se
  usan donde está demostrado que bastan.
- **Costo cúbico en los bits**: cada ronda es O(b³) con multiplicación escolar, y
  hacen falta del orden de b candidatos; generar un primo de 2048 bits en Python
  puro toma segundos (experimento E5). `gmpy2` reduce el costo de cada
  exponenciación unas 10 veces.
- **La criba solo ayuda en la generación**: si el número a probar ya es primo,
  no ahorra nada.

## 5. Situaciones de aplicación

| Situación | Alternativa recomendada | Motivo |
|---|---|---|
| Generar p y q de RSA (512–4096 bits) | `generar_primo` con criba + Miller–Rabin | El más rápido; error despreciable |
| Verificar un número menor que 3,18 × 10²³ | `miller_rabin_determinista` | Exacto con 12 exponenciaciones |
| Número pequeño (< 2²⁴) | `division_tentativa` | Más rápida que MR en la medición E1 |
| Entrada elegida por un adversario | `miller_rabin` con bases aleatorias | No se puede preparar un compuesto contra bases desconocidas |
| Se necesita prueba formal | Fuera de alcance (ECPP/AKS) | MR no certifica |

## 6. Herramientas especializadas, criterios e integración

| Herramienta | Para qué se usa | Criterio de selección | Integración |
|---|---|---|---|
| Implementación propia (`int` nativo) | Núcleo de Miller–Rabin y generación de primos | Valor educativo: el algoritmo queda visible y se puede contar cada operación (matriz de decisión: 4,40) | `primalidad.py` |
| `gmpy2` (GMP) | Exponenciación en C para separar costo algorítmico de costo del intérprete | Rendimiento; se instala con `pip` | Opción `--gmpy2` del pipeline y `scripts/prototipo_gmpy2.py` |
| `sympy.isprime` | Oráculo independiente (BPSW) en pruebas y experimentos | Referencia confiable que no comparte código con la biblioteca | `tests/`, `scripts/benchmark.py` |
| OpenSSL (vía `cryptography`) | Interoperabilidad: OpenSSL acepta nuestras claves y nuestros primos aceptan las suyas | Implementación profesional de referencia | `tests/test_interoperabilidad.py` (IO1–IO4) |

**Pruebas específicas de la técnica:** funcionamiento (P1–P11), límites
(ψ₁₂ en S-P4, Mersenne de 2281 bits en S-P1), comportamiento estadístico (tasa
de error en S-P6) e interoperabilidad (IO1–IO4).

## 7. Resultados que la respaldan

Datos de la corrida definitiva (`resultados/definitivo/`):

- **E1:** a 40 bits Miller–Rabin es **76,9 veces** más rápido que la división de
  prueba, y a 48 bits **948,7 veces**. La división crece × 1,41 por bit (teoría:
  √2 ≈ 1,41). Por debajo de unos 24 bits la división es más rápida.
- **E5:** la criba evita el **86,4 %** de las llamadas a Miller–Rabin (teoría
  ∏(1 − 1/p) ≈ 85,3 %) y genera primos de 2048 bits **5,9 veces** más rápido,
  dando el mismo primo.
- **S-P6:** con una sola ronda, Miller–Rabin se equivocó en **55 de 82 016**
  compuestos impares menores que 200 000 (tasa 0,067 %), muy por debajo
  de la cota de peor caso de 25 %.

## Referencias

- G. L. Miller, «Riemann's hypothesis and tests for primality», *Journal of Computer and System Sciences*, 13(3), 1976.
- M. O. Rabin, «Probabilistic algorithm for testing primality», *Journal of Number Theory*, 12(1), 1980.
- J. Sorenson y J. Webster, «Strong pseudoprimes to twelve prime bases», *Mathematics of Computation*, 86(304), 2017.
- I. Damgård, P. Landrock y C. Pomerance, «Average case error estimates for the strong probable prime test», *Mathematics of Computation*, 61(203), 1993.
- NIST, *Digital Signature Standard (DSS)*, FIPS 186-5, 2023 (apéndices A.1 y B.3).
- T. H. Cormen et al., *Introduction to Algorithms*, 4.ª ed., MIT Press, 2022, cap. 31.
