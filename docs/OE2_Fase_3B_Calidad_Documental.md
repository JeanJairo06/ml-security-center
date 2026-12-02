# OE2 · Fase 3B — Calidad documental del etiquetado

**Dictamen.** OE2-CAND-v0.1 documenta la procedencia y el método de asignación de las etiquetas de las tres fuentes. La evidencia cuantitativa más completa de trazabilidad por membresía está en DS04. El expediente no acredita revisión semántica independiente de las etiquetas. Esta fase consolida resultados existentes de OE2, P1 y Fase 3A. [Fase 1](OE2_Fase_1_Factibilidad_Representatividad.md) · [P1](P1_Diagnostico_F03_v1_2.md) · [Fase 3A](OE2_Fase_3A_Resultados_Desbalanceo_DS03.md)

## Criterios originales y cobertura por procedencia

| Procedencia | Unidad y regla original documentadas | Benign / SQLi / XSS en DS01 | Límite de la evidencia |
|---|---|---:|---|
| WAMM | Etiqueta heredada por registro de la revisión SQLite fijada. Las categorías originales Normal, SQL Injection y Cross-Site Scripting se homologaron a las tres clases objetivo. | 52.670 / 81.366 / 234 | El escenario de generación está registrado como desconocido. El vínculo con SR-BH no resuelve la genealogía por aplicación, campaña ni captura. |
| ModSec-WP v2 | Etiqueta heredada por transacción del workbook. Se homologaron las tres clases objetivo. Las clases adicionales se consideraron para identificar contradicciones. | 823 / 12.543 / 1.264 | La granularidad por transacción acredita cómo se asigna el campo en el corpus. Falta acreditar el criterio de referencia y su revisión semántica independiente. |
| Figshare GS03 | Etiqueta heredada por escenario o exportación. Cada una de las tres capturas seleccionadas aporta la clase asignada a su exportación. | 6.204 / 6.551 / 19.731 | La pertenencia a un escenario acredita la procedencia. La corrección de la clase de cada solicitud sigue sin verificación independiente. |

Los recuentos de la tabla son **membresías de fuente**, con 181.386 membresías para 181.383 predictores únicos. Tres benignos son multifuente. Por unidad de asignación, hay **148.900 membresías con etiqueta por registro/transacción (82,09 %)** y **32.486 con etiqueta por escenario (17,91 %)**. Estas proporciones describen membresías y usan 181.386 como denominador. En XSS las membresías no se solapan según los soportes archivados. **19.731 de 21.229 (92,94 %)** se etiquetaron por escenario de Figshare. [Inventario y controles de OE2](https://docs.google.com/spreadsheets/d/1gCZ7IOFeSHBvbdt--EqNDWZHdSCnz0s6IuMhSJEiS-8/edit#gid=880002)

## Evidencia disponible y conflictos

| Control | Cobertura acreditada | Interpretación |
|---|---|---|
| Linaje de admisión | 405.878 ocurrencias de 754.781 ocurrencias proyectadas sustentan los 181.383 predictores admitidos. | El 53,77 % se calcula sobre ocurrencias del linaje. La diferencia refleja el alcance de la admisión y no estima el error de etiquetado. |
| Etiquetas heredadas en DS04 | 74.305 de 74.305 filas (100 %). Las 74.306 membresías documentan una etiqueta original y un escenario. | P1 observó una sola clase final por combinación fuente–etiqueta original. Un escenario registrado puede indicar generación desconocida. |
| Criterio de escenario en DS04 | 18.185 membresías Figshare. En XSS, 13.851 de 14.861 filas (93,20 %). | La concentración de etiquetas de escenario persiste tras el submuestreo. |
| Verificación semántica independiente | 0 de 181.383 acreditadas en el control documental de OE2 (0 % de cobertura acreditada). | La exactitud semántica y la tasa de error por procedencia quedan indeterminadas. |
| Conflictos previos | 134 núcleos con conflicto de etiqueta o estado en cuarentena. Se registraron además 44 casos de convergencia de distintos núcleos a un predictor. | Los núcleos en cuarentena tienen una unidad diferente del corpus admitido. Las convergencias son un control de trazabilidad. No se suman a los conflictos ni se expresan como tasa de error sobre DS01. |

[Controles de calidad OE2](https://docs.google.com/spreadsheets/d/1gCZ7IOFeSHBvbdt--EqNDWZHdSCnz0s6IuMhSJEiS-8/edit#gid=880009) · [P1](P1_Diagnostico_F03_v1_2.md)

Fase 3A compara predicciones con las etiquetas históricas de DS03. Sus métricas miden concordancia con esa referencia y no amplían la cobertura de verificación semántica. Los 126.969 registros evaluados por condición son las mismas observaciones fuera de pliegue. [Resultados de Fase 3A](OE2_Fase_3A_Resultados_Desbalanceo_DS03.md)

## Instrumento de revisión independiente para el asesor

**Unidad de revisión documental.** Una ficha por combinación de fuente, clase y origen de etiqueta. Preparar inicialmente nueve fichas, una por cada cruce observado de las tres procedencias y las tres clases. Revisar por separado la política de conflictos, sin incorporar registros en cuarentena al denominador de las fichas. El asesor recibe solo evidencia documental y agregada, sin predicciones ni datos individuales.

| Campo de la ficha | Registro del asesor |
|---|---|
| Identificación | ID de ficha, fuente, versión, clase homologada, unidad original, tipo de asignación y denominador con su unidad. |
| Evidencia | Documento, sección o tabla, criterio original, mapeo y referencia a la política de conflicto. |
| Trazabilidad | ¿Se puede seguir el vínculo entre la etiqueta original y la clase homologada? Marcar acreditado, parcial, indeterminado o no aplicable y citar evidencia. |
| Alcance de referencia | ¿La etiqueta corresponde a un registro, una transacción o un escenario? ¿Qué verificación independiente se documentó y sobre qué denominador? Si no consta, registrar cobertura semántica no acreditada. |
| Conflictos y ambigüedad | ¿La documentación distingue los conflictos de clase de los de estado, y la cuarentena del corpus admitido? Registrar carencias y el alcance de cualquier cifra. |
| Dictamen | Acreditado, parcial, indeterminado o no aplicable para cada control. Añadir justificación, evidencia faltante, fecha y revisor. |

**Regla de consolidación.** Reportar por procedencia el número de fichas revisadas sobre las elegibles y el soporte agregado que cubren. Mantener por separado la cobertura documental y la semántica. Un dictamen de trazabilidad requiere anclaje verificable, denominador y unidad explícitos. Una revisión exclusivamente documental puede ratificar el origen y la homologación y deja pendiente la validez semántica por solicitud.

## Dependencias pendientes de revisión académica

1. Ratificar el mapeo por fuente y clase, y revisar que las etiquetas de material fuera de alcance conserven su tratamiento documental.
2. Confirmar la distinción entre registro, transacción y escenario. Solicitar que cualquier fundamento faltante de la asignación original se documente por fuente, especialmente los criterios por escenario y la genealogía todavía indeterminada.
3. Revisar el desglose agregado de los 134 conflictos si existe en las evidencias custodiadas. Mantener el total conjunto hasta contar con un desglose acreditado.
4. Emitir un dictamen independiente sobre los nueve cruces, la cobertura documental y el alcance de la referencia. Dejar explícito si una eventual revisión semántica requeriría un estudio posterior con diseño y autorización propios.

El corpus, sus etiquetas, particiones, características y modelos quedaron preservados. Se reutilizaron controles existentes. F03 v1.2 sigue congelado.

