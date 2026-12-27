# Historial de cambios

## [0.3.0] — Entrega 3 (avances 8 a 11)

### Avance 8: consolidación técnica y modelo computacional
**Agregado**
- `src/rsa_edu/modelo.py`: el modelo matemático escrito como datos (entradas,
  variables, restricciones, supuestos, función objetivo y propiedades de
  corrección), los requisitos del caso de uso trazados a sus componentes y
  `verificar_instancia`, que compara cada componente con referencias
  independientes y con el ejemplo resuelto a mano (33/33). — Emmi
- Subcomando `python -m rsa_edu modelo` (y `--correspondencia`). — Emmi
- `tests/test_modelo.py` (M1–M6) y `docs/MODELO_COMPUTACIONAL.md`. — Emmi

### Avance 9: validación final y dominio especializado
**Agregado**
- Pruebas de escala con la marca `escala` (`pytest -m escala`):
  `test_escala_aritmetica.py` (hasta 8192 bits) — Francesco;
  `test_escala_primalidad.py` (Mersenne de 2281 bits, ψ₁₂, primos de 2048 bits,
  tasa de error) — Orlando; `test_escala_factorizacion.py` (semiprimos de 80 bits,
  límite del ataque) — Camila; `test_escala_rsa.py` (claves de 4096 bits) — Emmi.
- `docs/TECNICA_AVANZADA.md` y `scripts/demo_tecnica_avanzada.py`: Miller–Rabin
  para generar los primos de RSA. — Orlando
- `tests/test_interoperabilidad.py` (IO1–IO4): OpenSSL acepta las claves de
  `rsa_edu` y viceversa (requiere `cryptography`). — Emmi
- `docs/FUNDAMENTOS_COMPUTACION.md`. — Francesco

### Avance 10: experimentos definitivos y discusión técnica
**Agregado**
- `resultados/definitivo/`: E1–E6 (373 mediciones, 0 fallas), figuras, tablas y
  `ajustes.md` (20/20 ajustes coinciden con la teoría). — Camila
- `config/definitivo_e6.json`: E6 hasta 2048 bits. — Camila
- `docs/RESULTADOS_DEFINITIVOS.md`: comparación de alternativas, teoría frente
  a medición, limitaciones, amenazas a la validez y optimizaciones. — Camila

### Avance 11: predefensa
**Agregado**
- `scripts/demo_completa.py` y `tests/test_demo_completa.py` (I8). — Francesco
- `docs/MATRIZ_CONTRIBUCIONES.md`, `docs/PREDEFENSA.md`, entradas nuevas en
  `docs/BITACORA_GRUPAL.md`. — Francesco

### Interfaz gráfica de los avances 8 a 11
**Agregado**
- Cuatro pestañas nuevas en la interfaz (`python -m rsa_edu interfaz`):
  **Modelo (A8)** — Emmi; **Validación (A9)** — Orlando; **Experimentos (A10)**
  — Camila; **Demo completa (A11)** — Francesco. La ventana pasa a nueve
  pestañas (`app.py`, prueba G6) — Emmi.
- Pruebas G7–G10 (`tests/test_interfaz_modelo.py`, `_validacion.py`,
  `_experimentos.py`, `_demo.py`); 490 pruebas en total.

### Entrega final
**Agregado**
- `src/rsa_edu/oaep.py`: relleno RSAES-OAEP con SHA-256 (RFC 8017, sección 7.1)
  sobre RSAEP/RSADP propios; opción `--oaep` en `cifrar` y `descifrar`, casilla
  «Relleno OAEP» en la pestaña RSA; pruebas O1–O10 (interoperables con OpenSSL en
  ambos sentidos) y G1. — Emmi
- `scripts/comparar_openssl.py` y `resultados/openssl/`: tiempos de RSA-2048
  frente a OpenSSL 3.0 con la misma clave (prueba IO5). — Francesco
- `informe/final/`: informe final con las 15 secciones de la descripción AG 07
  (LaTeX y PDF). — Todos (integración: Camila)
- 510 pruebas en total.

### Avances 10 y 11 ejecutados desde la interfaz
**Agregado**
- Pestaña **Experimentos (A10)**: botón *Correr experimentos* (corrida rápida o
  completa) con el avance en vivo, la carpeta de salida y la opción de ver la
  corrida definitiva o la última corrida; `scripts/corrida_experimentos.py`
  (benchmark → graficar → ajustes) y `config/rapido.json`; pruebas G11. — Camila
- Pestaña **Demo completa (A11)**: el flujo de ejecución se dibuja como un
  diagrama de seis etapas que se marcan al ejecutarse (opción paso a paso) y
  botón para abrir `resultados/demo/`; prueba G10 del aviso por etapa. — Francesco
- `componentes.ejecutar_con_avance` y `comun.abrir_carpeta`. — Camila
- 495 pruebas en total.

**Corregido**
- Se eliminan del repositorio dos archivos subidos por error en la Entrega 2:
  `download` (copia de `.gitignore`) y `config/ experimentos.json` (nombre con
  espacio; el correcto es `config/experimentos.json`). — Francesco
- La integración continua vuelve a ejecutar las pruebas de la interfaz en Linux
  con una pantalla virtual (`xvfb-run`). — Emmi
- La matriz de contribuciones incluye los commits de cada integrante en los
  avances 6 y 7 y en la Entrega 2. — Francesco

**Cambiado**
- Versión 0.3.0; `pytest.ini` registra la marca `escala`; `requirements.txt`
  agrega `cryptography` (opcional).

## [0.2.0] — Entrega 2

### Interfaz gráfica (pedida por el docente)

**Agregado**
- `src/rsa_edu/interfaz/`: ventana Tkinter con cinco pestañas para usar los
  algoritmos y ver los resultados en tablas y gráficos. Se abre con
  `python -m rsa_edu interfaz`.
  - `comun.py`, `componentes.py`, `app.py`, `pestana_rsa.py`,
    `pestana_optimizacion.py` y subcomando `interfaz` de la CLI. — Emmi
  - `pestana_exponenciacion.py` (comparación y paso a paso de la binaria). — Francesco
  - `pestana_primalidad.py` (pruebas y generación con y sin criba). — Orlando
  - `pestana_factorizacion.py` (métodos de factorización y ataque). — Camila
- Pruebas G1–G6 (`tests/test_interfaz_*.py`): 64 pruebas nuevas, 397 en total.
- Integración continua: en Linux las pruebas de la ventana se ejecutan con
  una pantalla virtual (`xvfb-run`).

### Avances 6 y 7: pruebas, complejidad, diseño experimental y experimentos preliminares

**Agregado**
- `scripts/benchmark.py`: diseño experimental definitivo con seis experimentos
  (E1 primalidad, E2 factorización, E3 exponenciación, E4 descifrado, E5
  generación de primos, E6 pipeline completo base frente a optimizado).
  Mide mediana, mínimo, máximo, coeficiente de variación, operaciones,
  memoria pico y estabilidad; verifica cada resultado contra sympy o `pow`
  y guarda `metadatos.json`. — Emmi
- `config/piloto.json`, `config/preliminar.json`, `config/experimentos.json`
  (definitivo). — Emmi
- `scripts/demo_optimizacion.py` y `tests/test_demo_optimizacion.py` (I7):
  el pipeline base y el optimizado dan la misma clave, los mismos cifrados y
  recuperan los mensajes; muestra la mejora por etapa. — Emmi
- `scripts/verificar_reproducibilidad.py`: experimento piloto con dos
  corridas; comprueba datos correctos, reproducibles y coherentes. — Orlando
- `tests/test_experimentos.py` (X1–X6): formato, corrección y
  reproducibilidad del benchmark, figuras, ajustes y scripts. — Orlando
- `scripts/graficar.py`: figuras (PDF y PNG) y tablas (Markdown y LaTeX). — Francesco
- `scripts/ajuste_complejidad.py`: ajuste por mínimos cuadrados y comparación
  con la complejidad teórica. — Camila
- `resultados/piloto/` y `resultados/preliminar/` con datos, figuras, tablas
  y ajustes. — Orlando y Camila
- `docs/DOCUMENTACION_TECNICA.md`. — Emmi
- `informe/entrega2/`: informe de la Entrega 2 con la estructura de 14
  secciones del informe final (un archivo por sección en `secciones/`). — Francesco
- `docs/BITACORA_GRUPAL.md`: bitácora del grupo por fechas (avances,
  decisiones, cambios y evidencias). — Orlando

**Corregido a partir de los avances anteriores**
- Los archivos JSON, Markdown y LaTeX generados se escriben con fin de línea
  LF también en Windows: regenerar las instancias con la misma semilla da
  archivos idénticos byte a byte en cualquier sistema. — Emmi
- `scripts/traza_instancia.py` ahora incluye el descifrado por TCR (paso 5),
  como se mostró en la presentación del Avance 5. — Emmi
- `scripts/demo_factorizacion.py` compara también Brent. — Camila
- `scripts/demo_primalidad.py` compara también Miller-Rabin determinista. — Orlando
- `scripts/prototipo_gmpy2.py` y `scripts/graficar.py` dejaron de ser
  marcadores «pendiente» y ya funcionan. — Francesco
- El benchmark verificaba E1 con las etiquetas `es_primo` de las instancias,
  que las genera nuestra propia biblioteca (verificación circular). Ahora usa
  `sympy.isprime` y `sympy.factorint` como oráculo externo. — Emmi
- E3 solo usaba exponentes 2^k − 1 (todos los bits en 1, peor caso de la
  binaria). Ahora usa exponentes aleatorios (caso promedio) de 256 a 4096
  bits. — Emmi
- La comparación era solo por etapa; se agregó la comparación del pipeline
  completo (E6). — Emmi
- Los tiempos se medían con el contador activado; ahora las operaciones se
  cuentan en una ejecución aparte y los tiempos se toman sin contador y con el
  recolector de basura desactivado. — Emmi

### Avances 4 y 5: primera y segunda alternativa, integración

- Exponenciación por ventana deslizante y ventana óptima; `Contador`. — Francesco
- Miller-Rabin determinista (12 bases), `es_primo`, criba, `generar_primo`. — Orlando
- Pollard Rho con límite de iteraciones, variante de Brent, `factorizar`
  con pila explícita, `ataque.py`. — Camila
- Claves FIPS 186-5, TCR, texto en bloques, pipeline, formatos, CLI
  (`comparar`, `pipeline`), instancias, benchmark E1–E4 e integración
  continua. — Emmi

## [0.1.0] — Entrega 1

- Prototipo inicial: aritmética modular, división de prueba, Miller-Rabin,
  Pollard Rho y RSA básico con la instancia p = 61, q = 53 resuelta a mano.
