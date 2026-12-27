# Historial de cambios

## [0.3.0] — Versión final

**Agregado**
- Modelo computacional explícito (`modelo.py`): entradas, variables,
  restricciones, supuestos, objetivo y propiedades de corrección; requisitos
  trazables y subcomando `modelo`, que lo comprueba sobre una instancia
  (33/33 componentes con p = 61, q = 53, e = 17, m = 65).
- Relleno RSAES-OAEP con SHA-256 (`oaep.py`, RFC 8017), interoperable con
  OpenSSL en ambos sentidos; opción `--oaep` en `cifrar` y `descifrar` y casilla
  en la pestaña RSA.
- Pruebas de escala (exponenciación hasta 8192 bits, Mersenne de 2281 bits,
  claves FIPS 186-5 de 4096 bits, factorización de 80 bits), pruebas del modelo,
  de interoperabilidad con OpenSSL y de OAEP. Marca `escala` en `pytest.ini`.
- Corrida experimental definitiva E1–E6 (`resultados/definitivo/`): 373
  mediciones, 0 fallas, 20 de 20 ajustes coinciden con la complejidad teórica.
- `scripts/corrida_experimentos.py` (benchmark → gráficos → ajustes) y
  `config/rapido.json`; `scripts/comparar_openssl.py` y `resultados/openssl/`;
  `scripts/flujo_completo.py` y `scripts/demo_tecnica_avanzada.py`.
- Interfaz gráfica con nueve pestañas: se agregan **Modelo**, **Validación**,
  **Experimentos** (corre los experimentos y muestra dónde se guardan, sus
  tablas, gráficos y ajustes) y **Flujo de ejecución** (flujo de ejecución en un
  diagrama de seis etapas).
- Documentación: modelo computacional, fundamentos de computación, técnica
  avanzada y resultados definitivos (`docs/`); informe final con las 15
  secciones de la descripción AG_C07 (`informe/final/`).
- 510 pruebas automatizadas (92 % de cobertura).

**Corregido**
- Se eliminan del repositorio dos archivos subidos por error (`download` y
  `config/ experimentos.json`, con un espacio en el nombre).

## [0.2.0]

**Agregado**
- Segunda alternativa de cada etapa: ventana deslizante, Miller–Rabin aleatorio
  y determinista con criba, Pollard Rho con Brent, descifrado por TCR (Garner) y
  claves según FIPS 186-5.
- Pipeline configurable, subcomandos `comparar` y `pipeline`, formatos JSON y CSV
  con validación.
- Batería de pruebas (unitarias, parametrizadas, por propiedades con Hypothesis,
  integración, equivalencia y reproducibilidad) e integración continua en Linux y
  Windows con Python 3.10, 3.12 y 3.13.
- Diseño experimental E1–E6 (`benchmark.py`), experimento piloto de
  reproducibilidad, experimentos preliminares, figuras (`graficar.py`), ajuste
  con la teoría (`ajuste_complejidad.py`) y prototipo con `gmpy2`.
- Interfaz gráfica con Tkinter (cinco pestañas).

**Corregido**
- La verificación de E1 usa `sympy` como oráculo independiente; E3 usa
  exponentes aleatorios; fin de línea LF en los archivos generados.

## [0.1.0]

**Agregado**
- Primera alternativa de cada etapa: Euclides extendido, exponenciación binaria,
  división de prueba, factorización por división y Pollard Rho (Floyd), claves,
  cifrado y descifrado RSA.
- Scripts de traza de la instancia resuelta a mano y demos de primalidad y
  factorización.
