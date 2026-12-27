# Matriz de contribuciones (Avance 11)

Cada contribución se puede verificar en el historial de GitHub
(`git log --author=...` o la pestaña *Commits*). Cuentas de GitHub de cada
integrante:

| Integrante | Código | Cuenta(s) en los commits |
|---|---|---|
| Canal Acevedo, Francesco Gabriel | 222085 | `Francesco-cloud1`, `Francesco` |
| Clemente Lopez, Orlando | 215940 | `MUki27-ai` (aparece como «Ronnie» / «Orlando Clemente Lopez») |
| Fernández Puente de la Vega, Camila Alexandra | 231894 | `Cmil106` |
| Huaman Tairo, Emmi Daniela | 220650 | `kita-02` (aparece como «Kita Roque») |

## 1. Responsabilidad por módulo

| Integrante | Módulo principal | Código | Pruebas | Scripts y documentos |
|---|---|---|---|---|
| Francesco | Aritmética modular | `aritmetica.py` (ingenua, binaria, ventana deslizante), `contador.py` | A1–A8, G2, S-A1–S-A5, I8 | `graficar.py`, `prototipo_gmpy2.py`, `demo_completa.py`, `FUNDAMENTOS_COMPUTACION.md`, esta matriz, `PREDEFENSA.md`, bitácora |
| Orlando | Primalidad | `primalidad.py` (división de prueba, Miller–Rabin aleatorio y determinista, criba, `generar_primo`) | P1–P11, X1–X6, G3, S-P1–S-P7 | `verificar_reproducibilidad.py` (piloto), `demo_tecnica_avanzada.py`, `TECNICA_AVANZADA.md`, pestaña de primalidad |
| Camila | Factorización | `factorizacion.py` (división, Pollard Rho Floyd y Brent), `ataque.py` | F1–F9, G4, S-F1–S-F5 | `ajuste_complejidad.py`, resultados preliminares y **definitivos**, `RESULTADOS_DEFINITIVOS.md`, pestaña de factorización |
| Emmi | RSA e integración | `rsa.py`, `pipeline.py`, `formatos.py`, CLI, `modelo.py`, interfaz (ventana principal) | R1–R12, I1–I7, G1, G5, G6, M1–M6, S-R1–S-R5, IO1–IO4 | `benchmark.py`, configuraciones, integración continua, `MODELO_COMPUTACIONAL.md` |

## 2. Contribución por entrega y avance

| Entrega / avance | Francesco | Orlando | Camila | Emmi |
|---|---|---|---|---|
| **Entrega 1** (avances 1–3) | `e4bec8d` aritmética básica | `2d35c0b` división de prueba y Miller–Rabin | `6a05a21`, `faa26b0` división y Pollard Rho | `6e6a1d0`, `019623e`, `edcbe25` estructura, prototipo y RSA |
| **Avances 4–5** (2.ª alternativa e integración) | `0f1f299` ventana deslizante y contador | `134881e` MR determinista, criba, `generar_primo` | `9075811`, `00380c9`, `dba75ad` Brent y ataque | `f8b1388`, `002467a` claves FIPS, TCR, CLI, CI |
| **Avances 6–7** (pruebas, piloto, preliminares) | `2de632f` gráficos y gmpy2 | `21f2431` piloto de reproducibilidad, X1–X6 | `d8e747e` `ajuste_complejidad.py` y demo con Brent; `ed6fd97`, `7497232` resultados preliminares | `a363b7b` `benchmark.py`, configuraciones, `demo_optimizacion.py` |
| **Entrega 2** (interfaz, informe) | `8193c19` pestaña de exponenciación; `27fdbf8` informe | `55d82b1` pestaña de primalidad; `c82d00c` bitácora | `925e730`, `20be98e` pestaña de factorización y pruebas G4 | `e9c8029` base de la interfaz; `087ffae` ventana, pestañas RSA y Optimización; `85bedfc` documentación técnica |
| **Avance 8** (modelo computacional) | — | — | — | `modelo.py` (modelo, requisitos, verificación), subcomando `modelo`, M1–M6, `MODELO_COMPUTACIONAL.md`; pestaña **Modelo** (G7) |
| **Avance 9** (validación final y técnica avanzada) | pruebas de escala de aritmética (S-A), `FUNDAMENTOS_COMPUTACION.md` | **técnica avanzada** (MR para generar primos), demo y pruebas S-P; pestaña **Validación** (G8) | pruebas de escala de factorización (S-F) | pruebas de escala de RSA (S-R), interoperabilidad con OpenSSL (IO1–IO4) |
| **Avance 10** (experimentos definitivos) | — | — | corrida definitiva E1–E6, figuras, ajustes y discusión; pestaña **Experimentos** (G9) con la corrida desde la interfaz (`corrida_experimentos.py`, G11) | — |
| **Avance 11** (predefensa) | demo completa (I8), esta matriz, predefensa, bitácora, CHANGELOG; pestaña **Demo completa** (G10) con el flujo de ejecución en diagrama | — | — | ventana con nueve pestañas (G6) |
| **Entrega final** | comparación de tiempos con OpenSSL (`comparar_openssl.py`, IO5) | — | integración del informe final (`informe/final/`) | relleno RSAES-OAEP (`oaep.py`, O1–O10, `--oaep`, casilla en la pestaña RSA) |

Los commits de los avances 8 a 11 se publican al subir los paquetes de la
Entrega 3, cada uno desde la cuenta de su autor.

## 3. Contribución técnica propia de cada integrante (Avance 9)

| Integrante | Contribución técnica propia | Dónde mostrarla |
|---|---|---|
| Francesco | Exponenciación por ventana deslizante con ancho óptimo `k` y el contador de operaciones que usan todos los experimentos | `aritmetica.exp_modular_ventana`, `ventana_optima`; prueba S-A2 |
| Orlando | Miller–Rabin determinista con 12 bases y generación de primos con criba, con generadores aleatorios separados para que la criba no cambie el primo | `primalidad.miller_rabin_determinista`, `generar_primo`; `scripts/demo_tecnica_avanzada.py` |
| Camila | Pollard–Rho–Brent con lotes de 128 productos y retroceso, y detección de cuadrados perfectos | `factorizacion.pollard_rho_brent`; pruebas F8 y S-F1 |
| Emmi | Generación de claves según FIPS 186-5 con λ(n), descifrado por TCR (Garner) y el modelo verificable | `rsa.generar_claves_aleatorias`, `descifrar_crt`; `python -m rsa_edu modelo` |
