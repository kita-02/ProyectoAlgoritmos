# Predefensa y preparación de la Entrega 3 (Avance 11)

## 1. Demostración completa del sistema (≈ 5 minutos)

Desde la raíz del repositorio, con el entorno instalado
(`pip install -r requirements.txt` y `pip install -e .`):

| Paso | Comando | Qué se ve |
|---|---|---|
| 1. Instancia pequeña y modelo | `python -m rsa_edu modelo` | 33/33 componentes del modelo coinciden con la referencia y con el ejemplo resuelto a mano |
| 2. Flujo completo | `python scripts/demo_completa.py --bits 1024` | Prepara la instancia, la guarda y la vuelve a cargar, ejecuta las alternativas, verifica contra `pow`/`sympy`, ataca una clave de 48 bits y escribe `resultados/demo/metricas.csv` y `resumen.md` |
| 3. Técnica avanzada | `python scripts/demo_tecnica_avanzada.py` | 561, 2047, ψ₁₂ y generación de primos de 1024 y 2048 bits |
| 4. Instancia del docente | `python -m rsa_edu comparar primalidad N` / `comparar factorizacion N` / `modelo -p P -q Q -e 0 -m M` | Todas las alternativas sobre el número propuesto, con «EQUIVALENTES: sí» |
| 5. Pruebas | `pytest` (todas) o `pytest -m "not escala"` (rápidas) | Suite completa en verde |
| 6. Experimentos | Pestaña **Experimentos (A10)** → *Correr experimentos* (rápida), o `python scripts/corrida_experimentos.py --modo rapida` | Avance en vivo, carpeta de salida, tablas, figuras y teoría frente a medición (19/19 en la rápida; 20/20 en `resultados/definitivo/`) |
| 7. Interfaz | `python -m rsa_edu interfaz` | Ventana con nueve pestañas; las pestañas **Modelo (A8)**, **Validación (A9)**, **Experimentos (A10)** y **Demo completa (A11)** muestran los pasos 1, 2, 3, 5 y 6 sin usar la terminal. En **Demo completa** el flujo de ejecución se ve como un diagrama de seis etapas que se marcan al ejecutarse |

Entradas inválidas para mostrar el manejo de errores (todas terminan con código 1):
`python -m rsa_edu modelo -p 61 -q 51`, `python -m rsa_edu cifrar 3233 --claves clave.json`,
`python scripts/demo_completa.py --bits 15`.

## 2. Documentos que se presentan

| Documento | Dónde |
|---|---|
| Informe (Entrega 2, base del final) | `informe/entrega2/Informe_Entrega2_Grupo6.pdf` |
| Manual de instalación y de uso | `docs/DOCUMENTACION_TECNICA.md` (secciones 1, 2, 6) y Anexos A y B del informe |
| Fundamentos de computación | `docs/FUNDAMENTOS_COMPUTACION.md` |
| Modelo computacional | `docs/MODELO_COMPUTACIONAL.md` |
| Técnica avanzada | `docs/TECNICA_AVANZADA.md` |
| Resultados definitivos y discusión | `docs/RESULTADOS_DEFINITIVOS.md`, `resultados/definitivo/` |
| Matriz de contribuciones | `docs/MATRIZ_CONTRIBUCIONES.md` |
| Bitácora grupal | `docs/BITACORA_GRUPAL.md` y la hoja del Grupo 06 |
| Historial de cambios | `CHANGELOG.md` |

## 3. Evidencias por indicador

**AG_C07 – Conocimientos de computación** (descripción del proyecto AG 07)

| Indicador | Qué observa el docente | Evidencia en el repositorio |
|---|---|---|
| AG-C7.1 Fundamentos (40 %) | Algoritmos, estructuras, complejidad, corrección, pruebas, arquitectura | `docs/FUNDAMENTOS_COMPUTACION.md`; `src/rsa_edu/`; `tests/` (incluidas las de escala); `resultados/definitivo/` |
| AG-C7.2 Especialización (30 %) | Técnica avanzada implementada, herramientas, integración, pruebas especializadas | `docs/TECNICA_AVANZADA.md`; `scripts/demo_tecnica_avanzada.py`; `tests/test_escala_primalidad.py`; `tests/test_interoperabilidad.py` (OpenSSL); `gmpy2` |
| AG-C7.3 Modelo (30 %) | Formulación, modelo, instancia manual, correspondencia modelo–código, validación, amenazas | `docs/MODELO_COMPUTACIONAL.md`; `python -m rsa_edu modelo`; `tests/test_modelo.py`; `docs/RESULTADOS_DEFINITIVOS.md` |

**AG_C06 – Aprendizaje autónomo** (descripción del proyecto AG 06)

| Indicador | Evidencia |
|---|---|
| AG-C06.01 Aprendizaje independiente (40 %) | Fichas individuales, bitácora grupal, commits de cada integrante |
| AG-C06.02 Herramientas nuevas (40 %) | `gmpy2`, Tkinter, pytest/Hypothesis, `cryptography`/OpenSSL, GitHub Actions; matriz de decisión |
| AG-C06.03 Pensamiento crítico (20 %) | `docs/RESULTADOS_DEFINITIVOS.md` (teoría frente a medición, limitaciones, amenazas a la validez), fuentes citadas en `docs/` |

## 4. Pregunta individual: qué mostrar en el repositorio

| Integrante | Qué muestra | Preguntas probables |
|---|---|---|
| Francesco | `aritmetica.exp_modular_ventana`, `ventana_optima`, `contador.py`, prueba S-A2 | ¿Por qué la ventana hace menos multiplicaciones? ¿Cómo se elige k? ¿Por qué la binaria hace a lo más 2·b? |
| Orlando | `primalidad.miller_rabin_determinista`, `generar_primo`, `demo_tecnica_avanzada.py`, prueba S-P4 | ¿Por qué bastan 12 bases? ¿Qué pasa por encima de 3,18 × 10²³? ¿Por qué Fermat falla con 561? ¿Por qué la criba reduce el costo? |
| Camila | `factorizacion.pollard_rho_brent`, `ajuste_complejidad.py`, `resultados/definitivo/` | ¿Por qué Rho es O(n^¼)? ¿Qué mejora Brent? ¿Por qué el ataque deja de funcionar con 256 bits? |
| Emmi | `rsa.generar_claves_aleatorias`, `descifrar_crt`, `modelo.py` | ¿Por qué λ(n) y no φ(n)? ¿Por qué el TCR es hasta 4 veces más rápido? ¿Dónde está cada parte del modelo en el código? |

## 5. Lista mínima de verificación final (descripción AG 07, sección 13)

| Comprobación | Cómo se verifica | Estado |
|---|---|---|
| El sistema se ejecuta | `python scripts/demo_completa.py` → «SISTEMA VALIDADO» | ✅ |
| Los algoritmos producen resultados válidos | Verificación contra `pow`, `sympy` y OpenSSL en pruebas y experimentos (0 fallas) | ✅ |
| Las pruebas se completan | `pytest` | ✅ |
| Los experimentos son reproducibles | Semilla 2026, `metadatos.json`, `scripts/verificar_reproducibilidad.py` | ✅ |
| El informe identifica los fundamentos de computación | `docs/FUNDAMENTOS_COMPUTACION.md` → pasar a la sección 3 del informe final | ⏳ informe |
| La técnica especializada está implementada y documentada | `docs/TECNICA_AVANZADA.md`, demo y pruebas S-P | ✅ |
| El modelo es explícito y corresponde con el código | `docs/MODELO_COMPUTACIONAL.md`, `python -m rsa_edu modelo` (33/33) | ✅ |
| Cada integrante puede explicar y demostrar su contribución | Sección 4 de este documento y `docs/MATRIZ_CONTRIBUCIONES.md` | ⏳ ensayo |

## 6. Elementos pendientes antes de la entrega final

| Pendiente | Responsable sugerido | Estado |
|---|---|---|
| Relleno RSAES-OAEP (PKCS #1 v2.2) y su costo; hoy el RSA es «de libro de texto» | Emmi | Pendiente |
| Comparación con OpenSSL / biblioteca `cryptography` | Francesco | Pendiente |
| Informe final con la estructura de **15 secciones de AG 07** (agrega «Fundamentos de computación», «Conocimientos y técnicas de la especialización» y «Modelo computacional» como secciones propias) | Todos | Pendiente: tomar `FUNDAMENTOS_COMPUTACION.md`, `TECNICA_AVANZADA.md`, `MODELO_COMPUTACIONAL.md` y `RESULTADOS_DEFINITIVOS.md` |
| Presentación final y reflexión individual de aprendizaje | Todos | Pendiente |
| Completar las entradas 7, 8 y 12 de la bitácora del Grupo 06 (participantes y columnas vacías) | Francesco | Pendiente |
| Repetir la corrida definitiva en una sola máquina sin otros procesos (ver amenazas a la validez) | Camila | Opcional |
