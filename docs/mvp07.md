# MVP.07 · Informe consolidado del Dashboard

**Dictamen: aprobado y cerrado el 2 de diciembre de 2026.** Inicio presenta resultados académicos con procedencia verificable y una comprobación operativa independiente. El [informe de regresión](mvp07-05.md) incluye la prueba real, las capturas y el procedimiento de reproducción y rollback.

## Fases y decisiones

| Fase | Entrega | Commit |
| --- | --- | --- |
| [07.01 · Diseño](mvp07-01.md) | Catálogo oficial, arquitectura y composición de referencia. Se eligieron barras CSS y tablas Blade para evitar una dependencia gráfica. | `c90dd82` |
| [07.02 · Datos](mvp07-02.md) | Snapshot local versionado, matriz 3 × 5 y 27 IC95 % acreditados. Carga local con verificación SHA-256. | `d277b19` |
| [07.03 · Composición](mvp07-03.md) | Dashboard en Inicio con tarjetas FI07, metadatos F03, gráfica p95 y gráfica throughput independientes, tablas de MVP.05.04 y FI06. | `7e89754` |
| [07.04 · Disponibilidad](mvp07-04.md) | Una sola etiqueta dinámica compartida con Laboratorio, fecha/hora, actualización manual y timeout. | `b023f11` |
| [07.05 · Regresión](mvp07-05.md) | Consolidación, control del diff, prueba integral real, capturas y rollback documentado. | Commit de cierre que contiene este informe |

## Matriz consolidada de cumplimiento

| Criterio | Dictamen | Evidencia |
| --- | --- | --- |
| Datos oficiales y unidades | Aprobado | Cotejo de 03_Resultados y 08_Validacion_DS05, matriz, marginales, tasas, intervalos y denominadores. Agregados FI06 y MVP.05.04 trazables. |
| Renderizado y fidelidad visual | Aprobado | Comparación de tablas renderizadas con el snapshot, patrones auditados de Fermenta y capturas finales. |
| Responsive y accesibilidad | Aprobado | Cinco anchos, reflujo equivalente al 200 %, sidebar anclado/colapsado, drawer, foco por teclado, contraste y desplazamiento interno. |
| Disponibilidad compartida | Aprobado | Estado disponible real en Docker. Pruebas controladas de ausencia, red, timeout y recuperación; el histórico permanece visible. |
| Integración real | Aprobado | Una solicitud ordinaria recibió HTTP 200 de Laravel con F03 v1.2 y JSON concordante con la presentación. |
| Calidad e integridad | Aprobado | 18 pruebas, 416 aserciones, Pint, Vite y hashes de F03, snapshot, agregado y paquete MVP.05.04. Diff de inferencia, benchmarks y evidencias previo intacto. |

## Limitaciones pendientes

- DS05 acredita validación interna FI07. El registro de ejecución única sigue pendiente de cotejo y FI08/evaluación externa permanece fuera del Dashboard.
- La prueba real es funcional y local. Los escenarios negativos se verificaron con respuestas controladas. La disponibilidad es una comprobación puntual y los tiempos de esa comprobación quedan fuera de las series históricas.
- Vite conserva el aviso de `fontaine` para fallbacks opcionales. La revisión de accesibilidad corresponde a los recorridos y al navegador documentados.
