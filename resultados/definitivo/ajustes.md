# Teoría frente a mediciones

| experimento | algoritmo | modelo | rango | observado | teorico | r2 | coincide | nota |
|---|---|---|---|---|---|---|---|---|
| E1 | division_tentativa | log2(ms) = a + s·b | 24-48 | 0.492 | s = 0.5 | 1.0 | sí | cada bit multiplica el tiempo por 1.41 (teoría 1.41) |
| E2 | tentativa | log2(ms) = a + s·b | 24-48 | 0.505 | s = 0.5 | 0.9992 | sí | cada bit multiplica el tiempo por 1.42 (teoría 1.41) |
| E2 | rho | log2(ms) = a + s·b | 32-64 | 0.267 | s = 0.25 | 0.9768 | sí | cada bit multiplica el tiempo por 1.20 (teoría 1.19) |
| E2 | brent | log2(ms) = a + s·b | 32-64 | 0.222 | s = 0.25 | 0.984 | sí | cada bit multiplica el tiempo por 1.17 (teoría 1.19) |
| E3 | binaria | log(ms) = a + alfa·log(b) | 256-4096 | 2.579 | alfa -> 3; entre 2 y 3 con costo fijo | 0.9986 | sí | b multiplicaciones de b bits (escolar); el costo fijo por operación del intérprete baja el exponente observado |
| E3 | ventana | log(ms) = a + alfa·log(b) | 256-4096 | 2.479 | alfa -> 3; entre 2 y 3 con costo fijo | 0.997 | sí | b multiplicaciones de b bits (escolar); el costo fijo por operación del intérprete baja el exponente observado |
| E4 | directo | log(ms) = a + alfa·log(b) | 512-4096 | 2.654 | alfa -> 3; entre 2 y 3 con costo fijo | 0.9985 | sí | b multiplicaciones de b bits (escolar); el costo fijo por operación del intérprete baja el exponente observado |
| E4 | tcr | log(ms) = a + alfa·log(b) | 512-4096 | 2.48 | alfa -> 3; entre 2 y 3 con costo fijo | 0.9989 | sí | b multiplicaciones de b bits (escolar); el costo fijo por operación del intérprete baja el exponente observado |
| E3 | binaria | mult = c·b | 256-4096 | 1.506 | c = 1,5 | - | sí | promedio de mult/b |
| E3 | ventana | mult = c·b | 256-4096 | 1.172 | c = 1 + 1/(k+1) + 2^(k-1)/b ≈ 1.180 | - | sí | k = ventana_optima(b) |
| E4 | directo/tcr | mejora | 512 | 2.473 | hasta 2^2 = 4 | - | sí | se acerca a 4 al crecer b (el costo fijo pesa menos) |
| E4 | directo/tcr | mejora | 1024 | 2.642 | hasta 2^2 = 4 | - | sí | se acerca a 4 al crecer b (el costo fijo pesa menos) |
| E4 | directo/tcr | mejora | 2048 | 3.173 | hasta 2^2 = 4 | - | sí | se acerca a 4 al crecer b (el costo fijo pesa menos) |
| E4 | directo/tcr | mejora | 4096 | 3.495 | hasta 2^2 = 4 | - | sí | se acerca a 4 al crecer b (el costo fijo pesa menos) |
| E5 | con/sin criba | fracción de llamadas a MR | todas | 0.136 | prod(1-1/p) = 0.147 | - | sí | reducción observada 86.4%, teórica 85.3% |
| E6 | base | log(ms) = a + alfa·log(b) | 512-2048 | 3.599 | alfa -> 4; menor con costo fijo | 0.9994 | sí | generar primos: O(b) candidatos × MR O(b^3) |
| E6 | optimizado | log(ms) = a + alfa·log(b) | 512-2048 | 3.129 | alfa -> 4; menor con costo fijo | 0.9979 | sí | generar primos: O(b) candidatos × MR O(b^3) |
| E6 | base/optimizado | mejora total | 512 | 2.922 | > 1 | - | sí | mismo resultado, menos tiempo |
| E6 | base/optimizado | mejora total | 1024 | 4.095 | > 1 | - | sí | mismo resultado, menos tiempo |
| E6 | base/optimizado | mejora total | 2048 | 5.639 | > 1 | - | sí | mismo resultado, menos tiempo |
