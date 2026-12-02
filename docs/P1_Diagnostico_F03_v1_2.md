# P1 — Diagnóstico del modelo congelado F03 v1.2

2 de diciembre de 2026, Lima.

## Resultado

F03 v1.2 clasificó como `benign` cuatro casos cuya etiqueta esperada era SQLi o XSS. La discrepancia ya aparece en inferencia nativa y se observa también en FastAPI y en el prototipo. Los artefactos disponibles en el repositorio del prototipo y en FI07 tienen las mismas huellas SHA-256 de modelo y manifiesto. Esto descarta una diferencia entre esas dos copias en disco. Las trazas históricas por solicitud siguen siendo parciales. [Bitácora P0](https://chatgpt.com/library?file_id=libfile_342f7d89610881918c5dc478ae74a83c&account_id=personal)

| Casos | Referencia definida por el tesista | Salida |
|---|---|---|
| P01, P02 y P04 | SQLi | `benign` |
| P03 | XSS | `benign` |
| P05 | XSS | `xss` |
| P06 | SQLi | `sqli` |

Se usaron las etiquetas del tesista como referencia del diagnóstico exploratorio. Con esa referencia, hubo cuatro falsos negativos exploratorios entre seis casos seleccionados. El conteo describe ese conjunto manual. P01 conserva la divergencia literal `GET/get`, y el método queda fuera de los atributos de R0-D. P05 conserva el recorte del selector en la captura y el registro de terminal del campo ausente. La identidad exacta de los insumos entre interfaz y terminal sigue sin trazarse.

## Qué explica la diferencia con la validación

FI07 obtuvo **99,48 % de Macro-F1** en **27.207 solicitudes de DS05**, con cero ajustes durante la evaluación. Su matriz archivada ya registra **112 de 18.253 solicitudes SQLi/XSS (0,61 %) clasificadas como benignas**, correspondientes a 109 SQLi y 3 XSS. La validación estima el rendimiento dentro del protocolo P4, que conserva dependencias débiles por captura y familia de ruta. Los casos P0 muestran que el mismo tipo de error aparece en las pruebas manuales. Su mecanismo particular sigue indeterminado. [Auditoría diagnóstica](https://chatgpt.com/library?file_id=libfile_71c1b957cc688191bcb750803139465e&account_id=personal)

La evidencia da prioridad al cambio de distribución. El **93,20 % de XSS de DS04** corresponde a una sola captura dominante de Figshare y a una sola familia de ruta según P4. En SQLi el submuestreo conservó **16.529 de 26.357 familias de ruta (62,71 %)** y **19.252 de 31.850 componentes fuertes (60,45 %)**. El control histórico FI04 con solo ruta obtuvo Macro-F1 medio de **98,71 %**, lo que acredita señal predictiva contextual en el corpus. La contribución causal de esas asociaciones a P01–P04 queda abierta.

## Composición y trazabilidad de DS04

Se reconstruyó en memoria la selección histórica mediante las cuotas publicadas por clase y conjunto exacto de procedencias, el ranking SHA-256 con semilla 20261201 y el orden original de DS03. La selección coincide con **74.305 filas**, **57.750.964 bytes** y SHA-256 `cf03a38378df90d32b0962778a9ea80c75310c99cb60e2bd1008271c86d84132`. Se verificó la huella del mapa P4 y la correspondencia exacta de sus IDs de train con DS03. La familia de ruta se contó con la misma regla del experimento P4, que agrupa secuencias de dígitos de la ruta y conserva el método en la clave. Los componentes fuertes se contaron por clase, con posible solapamiento entre clases. [Verificación histórica del balanceo](https://drive.google.com/file/d/11BC7B64AoAmH74KV4jgcqj7ii3PmwHHJ/view)

| Clase | Filas DS03 → DS04 | Familias de ruta DS03 → DS04 | Familias conservadas | Componentes fuertes DS03 → DS04 |
|---|---:|---:|---:|---:|
| Benign | 41.786 → 29.722 | 29.913 → 22.194 | 74,20 % | 31.323 → 23.716 |
| SQLi | 70.322 → 29.722 | 26.357 → 16.529 | 62,71 % | 31.850 → 19.252 |
| XSS | 14.861 → 14.861 | 149 → 149 | 100,00 % | 14.763 → 14.763 |

| Fuente | Benign | SQLi | XSS | Genealogía en DS04 |
|---|---:|---:|---:|---|
| WAMM | 26.096 | 24.675 | 168 | Las 50.939 membresías registran generación desconocida. Equivalen al 68,55 % de las filas de DS04. |
| ModSec | 430 | 3.910 | 842 | Hay 2 identificadores de escenario en benign y 1 por clase de ataque. Los identificadores reflejan el inventario disponible. |
| Figshare | 3.197 | 1.137 | 13.851 | Hay 91 identificadores de escenario en benign y 1 por clase de ataque. El XSS de esta fuente procede de la captura dominante. |

Una fila benigna pertenece a WAMM y Figshare. Los totales de la tabla son membresías. Hay 20 filas con más de una membresía de escenario. Cada membresía de fuente cuenta con etiqueta original y escenario registrado. Las 74.305 etiquetas tienen estado heredado. Cada combinación observada de fuente y etiqueta original se asocia con una sola clase final. Este es un control de consistencia del mapeo. Los metadatos disponibles dejan abierta la corrección semántica fila por fila y el número de campañas o generadores independientes.

## Estado de las hipótesis

- **H1 · Cambio de distribución.** Prioridad alta por la concentración de captura y la diferencia entre la población P4 y los casos manuales.
- **H2 · Señal de contexto.** Acreditada en el corpus mediante el control de ruta. Queda por medir cuánto depende F03 de esa señal.
- **H3 · Representación.** R0-D transforma el texto de ruta, consulta y cuerpo con trigramas de caracteres. El fallo por caso no quedó atribuido a un bloque de atributos.
- **H4 · Etiquetas.** Las referencias del tesista bastan para contar las discrepancias del piloto. La revisión de DS04 confirma consistencia documental del mapeo y deja abierta la validez semántica de las etiquetas heredadas.
- **H5 · Submuestreo.** Confirmada la pérdida de familias y componentes SQLi. Falta estimar su efecto en la clasificación individual.
- **H6 · Fuga o sobreajuste.** Las asociaciones compartidas en P4 limitan el alcance externo de la métrica. La evidencia disponible no atribuye las cuatro discrepancias a fuga ni demuestra sobreajuste.
- **H7 · Integración.** Las cuatro discrepancias aparecen en inferencia nativa y concuerdan entre las tres salidas documentadas. Se verificó la identidad de las copias del bundle en disco.

Para CT-08, la implementación fija **8.192 caracteres de entrada por campo** y **hasta 10.000 atributos de vocabulario por bloque textual**. La corrección queda documentada aquí para incorporarla a la matriz OE4.

## Evidencia verificada

- Modelo FI07 y copia en `inference/models/F03/model.joblib` con SHA-256 `9cd217efc969c059f326d03634ab52432f7fe7ce81aff419115e018983ff243f`.
- Manifiesto de ambas copias con SHA-256 `cb5cec214286628ea0323acba2f8cda0d34c93a77a52f968af12120e1b0afa20`.
- `FI07_VALIDATION_20261202T010421_223227Z/evaluation.json` con SHA-256 `d9e1932116082617644145be4359f10713f800211fa9dcc3018a08716e18269d`, coincidente con el resumen archivado.
- La revisión se limitó a metadatos de entrenamiento, código de la representación, evidencia histórica y métricas archivadas. No se repitió DS05, no se abrió DS06 y no se modificó F03.
