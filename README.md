# RSA educativo (rsa-edu)

Biblioteca educativa de teoría de números y cifrado **RSA** para la materia
**Algoritmos Avanzados** (2026-II) — Grupo 6 — UNSAAC.
Proyecto: *Optimización del pipeline de ejecución para el sistema criptográfico RSA*.
Versión final **0.3.0**.

Informe final: [`informe/final/Informe_Final_Grupo6.pdf`](informe/final/Informe_Final_Grupo6.pdf) ·
documentación técnica: [`docs/DOCUMENTACION_TECNICA.md`](docs/DOCUMENTACION_TECNICA.md) ·
cambios: [`CHANGELOG.md`](CHANGELOG.md).

> **Uso exclusivamente educativo.** Los algoritmos se estudian sobre RSA "de
> libro de texto" (sin relleno) y las operaciones no son de tiempo constante:
> **no debe usarse** para proteger información real.

**Estándares:** claves según **NIST FIPS 186-5** (e = 65537, d = e⁻¹ mod λ(n));
primitivas de cifrado y descifrado (incluido el TCR) según **PKCS #1 v2.2**
(RFC 8017); relleno **RSAES-OAEP** con SHA-256 (`rsa_edu.oaep`), compatible con
OpenSSL en ambos sentidos (`python -m rsa_edu cifrar --claves k.json --texto "..." --oaep`).

## ¿Se optimiza el RSA? (demostración en un comando)

```bash
python scripts/demo_optimizacion.py --bits 1024
```

Ejecuta el pipeline completo con los algoritmos base (sin criba, descifrado
directo) y con los optimizados (criba, TCR y ventana) usando la misma semilla,
verifica que ambos dan la misma clave, los mismos cifrados y recuperan todos
los mensajes, y muestra el tiempo y las multiplicaciones de cada etapa.

## Interfaz gráfica

```bash
python -m rsa_edu interfaz        # en Windows: py -m rsa_edu interfaz
```

Abre una ventana con nueve pestañas. Las cinco primeras sirven para usar los
algoritmos: **RSA** (generar claves, cifrar y descifrar de forma directa, con
el TCR o con relleno OAEP), **Exponenciación modular**, **Primalidad**,
**Factorización y ataque** y **Optimización** (pipeline base frente a
optimizado). Las cuatro siguientes muestran el sistema completo: **Modelo**,
**Validación**, **Experimentos** y **Flujo de ejecución**. Cada pestaña muestra en
tablas el resultado y una línea verde si todo coincide. Usa Tkinter, que viene
con Python.

- **Experimentos** corre los experimentos E1–E6 con el botón *Correr
  experimentos* (corrida rápida de 2 a 3 minutos o la completa de unos 55),
  muestra el progreso en vivo, la carpeta donde se guardan
  (`resultados/corrida_rapida/` o `resultados/corrida_completa/`), la tabla, el
  gráfico y el ajuste con la teoría. También muestra la corrida definitiva del
  informe (`resultados/definitivo/`). Requiere `sympy`, `pandas` y `matplotlib`.
- **Flujo de ejecución** dibuja el **flujo de ejecución** en seis etapas
  (preparar la instancia → cargar y validar → primalidad → cifrar y descifrar →
  ataque → métricas) que se marcan en verde a medida que se ejecutan.

## Requisitos

- Python **3.10** o superior (probado en 3.10, 3.12 y 3.13; Linux y Windows).
- La biblioteca solo usa la biblioteca estándar. Las pruebas usan `pytest`,
  `hypothesis`, `sympy` (como oráculo) y `cryptography` (OpenSSL, para la
  interoperabilidad); los experimentos, `pandas` y `matplotlib`; `gmpy2` es opcional.

## Instalación

```bash
git clone https://github.com/kita-02/ProyectoAlgoritmos.git
cd ProyectoAlgoritmos
python -m venv .venv
# Windows:  .venv\Scripts\activate     Linux/Mac:  source .venv/bin/activate
pip install -r requirements.txt
pip install -e .          # permite ejecutar "python -m rsa_edu" desde cualquier carpeta
```

Sin internet, o si `pip install -e .` falla en Windows, basta indicar dónde está
el código (una vez por terminal):

```powershell
$env:PYTHONPATH="src"
py -m rsa_edu interfaz
```

## Interfaz de línea de comandos

Todos los subcomandos devuelven código **0** si terminan bien y **1** ante
cualquier error (con un mensaje claro). Las opciones aceptan uno o dos guiones
(`-claves` o `--claves`). Use `python -m rsa_edu <subcomando> --help`.

| Subcomando | Qué hace | Alternativas seleccionables |
|------------|----------|-----------------------------|
| `primo N` / `primo --generar BITS` | test de primalidad / genera un primo | `--metodo auto\|tentativa\|mr\|determinista`, `--sin-criba` |
| `factorizar N` | factorización completa | `--metodo tentativa\|rho\|brent` |
| `claves -p P -q Q [-e E]` / `claves --bits B` | par de claves (manual o FIPS 186-5) | `--sin-criba`, `--semilla` |
| `cifrar M --claves F` / `cifrar --texto "..."` | cifrado de entero o texto en bloques | `--ventana`, `--oaep` |
| `descifrar C --claves F` / `descifrar --texto c1,c2` | descifrado | `--crt`, `--ventana`, `--oaep` |
| `atacar -n N -e E` | factoriza n y reconstruye d | `--metodo` |
| `comparar TAREA ENTRADA` | ejecuta **todas las alternativas** sobre la misma instancia, mide tiempo y operaciones y verifica que coincidan | tareas: `primalidad`, `factorizacion`, `exponenciacion`, `descifrado` |
| `pipeline --bits B` | claves → cifrado → descifrado con métricas | `--crt --ventana --sin-criba --gmpy2` |
| `modelo [-p P -q Q -e E -m M]` | comprueba el modelo computacional sobre una instancia | `--correspondencia` |
| `interfaz` | abre la interfaz gráfica | — |

### Demostración (instancia resuelta a mano: p = 61, q = 53, e = 17, m = 65)

```bash
python -m rsa_edu claves -p 61 -q 53 -e 17 -salida clave.json   # n = 3233, d = 2753
python -m rsa_edu cifrar 65 -claves clave.json                    # -> 2790
python -m rsa_edu descifrar 2790 -claves clave.json               # -> 65
python -m rsa_edu descifrar 2790 -claves clave.json -crt          # -> 65 (TCR)
python -m rsa_edu atacar -n 3233 -e 17                            # -> n = 53 × 61, d = 2753
```

### Las alternativas sobre la misma instancia

```bash
python -m rsa_edu comparar primalidad 561                 # Carmichael: todas dicen COMPUESTO
python -m rsa_edu comparar factorizacion 600851475143     # tentativa, rho y brent
python -m rsa_edu comparar exponenciacion 100000 --base 7 # ingenua, rápida y ventana
python -m rsa_edu comparar descifrado 2790 --claves clave.json   # normal vs TCR
python -m rsa_edu pipeline --bits 1024 --crt --ventana
```

Entradas inválidas (deben dar error y código 1):

```bash
python -m rsa_edu claves -p 61 -q 51            # q no es primo
python -m rsa_edu cifrar 5000 -claves clave.json  # m >= n
python -m rsa_edu atacar -n 49 -e 5             # n no es producto de dos primos distintos
```

## Pruebas automatizadas

```bash
pytest                                   # 510 pruebas (≈ 2 min)
pytest -m "not escala"                   # sin las pruebas de escala (≈ 1 min)
pytest --cov=rsa_edu --cov-report=term-missing
```

| Archivo | Casos | Contenido |
|---------|-------|-----------|
| `test_aritmetica.py` | A1–A8 | mcd, Bézout, inverso, exp. ingenua/rápida/ventana (k = 1..8), cotas del contador |
| `test_primalidad.py` | P1–P11 | barrido exhaustivo [0, 20000] vs. sympy, Carmichael, pseudoprimos fuertes, cota 1/4, criba, `generar_primo` |
| `test_factorizacion.py` | F1–F9 | oráculo sympy, comparación cruzada de los 3 métodos, límites, Brent, `max_iter`, ataque |
| `test_rsa.py` | R1–R12 | ejemplo manual, ida y vuelta 16–2048 bits, FIPS 186-5, λ, TCR, texto, entradas inválidas |
| `test_oaep.py` | O1–O10 | RSAES-OAEP: MGF1, relleno, OpenSSL en ambos sentidos, criptogramas alterados, CLI |
| `test_formatos.py` | R9 | archivos JSON/CSV alterados o mal formados |
| `test_propiedades.py` | — | Hypothesis: Bézout, inverso, exponenciaciones, primalidad, factorización, RSA |
| `test_integracion.py` | I1–I6 | 6 configuraciones del pipeline (misma clave), ejemplo de la CLI, entradas inválidas, scripts |
| `test_demo_optimizacion.py` | I7 | pipeline base y optimizado: misma clave, mismos cifrados |
| `test_experimentos.py` | X1–X6 | formato, corrección y reproducibilidad del benchmark; figuras, ajustes y demos |
| `test_modelo.py` | M1–M6 | el código implementa el modelo computacional; requisitos trazables |
| `test_escala_*.py` | S-A, S-P, S-F, S-R | escala: hasta 8192 bits, Mersenne de 2281 bits, claves de 4096 bits (`pytest -m escala`) |
| `test_interoperabilidad.py` | IO1–IO5 | OpenSSL acepta nuestras claves y nosotros las suyas; comparación de tiempos (requiere `cryptography`) |
| `test_flujo_completo.py` | I8 | demostración de extremo a extremo |
| `test_interfaz_*.py` | G1–G11 | lógica de cada pestaña y la ventana completa |

La integración continua (`.github/workflows/pruebas.yml`) ejecuta la suite en
Linux y Windows con Python 3.10, 3.12 y 3.13 en cada *push*.

## Scripts

```bash
python scripts/traza_instancia.py          # traza paso a paso del pipeline, con TCR (p=61, q=53)
python scripts/demo_primalidad.py 561 2047 # división, Miller-Rabin y MR determinista
python scripts/demo_factorizacion.py 600851475143   # división, Rho y Brent
python scripts/demo_optimizacion.py        # pipeline base frente a optimizado
python scripts/prototipo_gmpy2.py          # binaria, ventana, pow y gmpy2
python scripts/generar_instancias.py       # data/instancias/*.json (semilla 2026)
python scripts/flujo_completo.py            # instancia -> validación -> alternativas -> métricas
python scripts/demo_tecnica_avanzada.py    # técnica avanzada: Miller-Rabin para generar primos
python scripts/comparar_openssl.py         # tiempos de RSA-2048 frente a OpenSSL
python -m rsa_edu modelo                   # modelo computacional sobre p=61, q=53
```

## Experimentos

```bash
python scripts/corrida_experimentos.py --modo rapida     # E1-E6 reducidos, 2-3 min
python scripts/corrida_experimentos.py --modo completa   # corrida definitiva, ~55 min
python scripts/verificar_reproducibilidad.py             # piloto: correctos, reproducibles, coherentes
python scripts/graficar.py resultados/definitivo         # figuras/ y tablas/
python scripts/ajuste_complejidad.py resultados/definitivo   # teoría frente a mediciones
```

`corrida_experimentos.py` encadena `benchmark.py` → `graficar.py` →
`ajuste_complejidad.py`; también se lanza desde la pestaña **Experimentos**. La
corrida definitiva del informe está en `resultados/definitivo/` (373 mediciones,
0 fallas, 20 de 20 ajustes coinciden con la teoría) y no se sobrescribe.

| Experimento | Primera alternativa | Segunda alternativa |
|---|---|---|
| E1 primalidad | división de prueba | Miller-Rabin / MR determinista |
| E2 factorización | división de prueba | Pollard Rho (Floyd) / Brent |
| E3 exponenciación | binaria | ventana deslizante |
| E4 descifrado | directo | Teorema Chino del Resto |
| E5 generar primos | sin criba | con criba (primos < 2000) |
| E6 pipeline completo | base | optimizado (criba + TCR + ventana) |

## Estructura del repositorio

```
├── src/rsa_edu/
│   ├── contador.py        # Contador de operaciones (mult_mod, div_mod, mcd, iteraciones)
│   ├── aritmetica.py      # mcd, Bézout, inverso, exp. ingenua / rápida / ventana deslizante
│   ├── primalidad.py      # tentativa, Miller-Rabin (aleatorio y determinista), criba, generar_primo
│   ├── factorizacion.py   # tentativa, Pollard Rho (Floyd) y Pollard-Rho-Brent
│   ├── ataque.py          # romper_clave(n, e)
│   ├── rsa.py             # claves (manual y FIPS 186-5), cifrar/descifrar, TCR, texto
│   ├── oaep.py            # relleno RSAES-OAEP con SHA-256 (RFC 8017)
│   ├── pipeline.py        # ConfigPipeline / ejecutar_pipeline
│   ├── formatos.py        # instancias y claves (JSON), resultados (CSV) con validación
│   ├── modelo.py          # modelo computacional explícito y su verificación
│   ├── __main__.py        # CLI
│   └── interfaz/          # interfaz gráfica (Tkinter): una pestaña por módulo
├── tests/                 # suite pytest + Hypothesis
├── scripts/               # trazas, demos, instancias, benchmark, gráficos, ajustes
├── data/instancias/       # primos, semiprimos y adversos (JSON)
├── config/                # piloto, preliminar, rapido, experimentos y definitivo_e6 (JSON)
├── resultados/            # piloto/, preliminar/, definitivo/ y openssl/: CSV, figuras, tablas, ajustes
├── docs/                  # documentación técnica, modelo computacional, fundamentos,
│                          # técnica avanzada y resultados definitivos
├── .github/workflows/     # integración continua
└── informe/final/         # informe final (LaTeX por secciones y PDF)
```

## Integrantes

| Integrante | Código |
|------------|--------|
| Canal Acevedo, Francesco Gabriel | 222085 |
| Clemente Lopez, Orlando | 215940 |
| Fernández Puente de la Vega, Camila Alexandra | 231894 |
| Huaman Tairo, Emmi Daniela | 220650 |

Docente: Héctor Eduardo Ugarte Rojas.
