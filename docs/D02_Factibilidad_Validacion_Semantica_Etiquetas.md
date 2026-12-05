# D02 — Factibilidad de validación semántica de etiquetas

**Fecha:** 5 de diciembre de 2026

**Referencia:** OE2-CAND-v0.1; D01, versión 1.1; F03 v1.2 congelado

**Resultado:** **FACTIBLE CONDICIONALMENTE** para revisión documental y una auditoría semántica acotada, previa autorización académica, autorización de acceso y disponibilidad de evidencia primaria suficiente.

**Límites de esta fase:** solo se consultaron documentos y cifras agregadas ya archivadas. No se abrieron DS05 ni DS06 ni otros registros individuales; no se alteraron etiquetas o datasets ni se ejecutaron nuevas evaluaciones.

## 1. Dictamen

La evidencia disponible no basta para afirmar que las etiquetas del corpus histórico son semánticamente correctas ni para tratar las métricas predictivas como concordancia con una verdad de referencia verificada independientemente. Sí basta para reconstruir documentalmente procedencias, unidades de asignación y parte de las reglas de homologación.

Se recomienda una autorización escalonada:

1. **Aprobar primero la revisión documental** del instrumento ya preparado en OE2 Fase 3B. Son nueve fichas fuente × clase, con apoyo de documentos, criterios originales y estadísticas agregadas; esta fase no requiere exponer predicciones ni datos individuales.
2. **Proponer y decidir por separado una validación semántica muestral:** el tesista establece si la pregunta investigativa requiere esa fase; el asesor valida su método y el custodio y las condiciones de uso deben autorizar acceso controlado. La revisión debe mantener ciegos a los especialistas respecto de predicciones y resultado de F03.
3. **Mantener fuera de alcance los cambios de etiquetas y la recalculación de métricas** hasta contar con un protocolo, dictamen académico, autorización de datos y una decisión metodológica independiente. Esta propuesta no modifica el dataset.

La factibilidad es por tanto **documental: alta** con los documentos listados; **semántica sobre solicitudes: condicional**. Las etiquetas por escenario y la genealogía no resuelta de algunas fuentes pueden impedir una conclusión individual incluso con revisión experta.

## 2. Evidencia documental consolidada

OE2 Fase 3B y Fase 1 describen tres procedencias y distintas unidades de etiquetado:

| Fuente | Regla/unidad documentada | Soporte agregado DS-01 (Benign / SQLi / XSS) | Límite principal |
|---|---|---:|---|
| WAMM | Etiqueta heredada por registro, homologada desde Normal, SQL Injection y Cross-Site Scripting. | 52.670 / 81.366 / 234 | Escenario de generación desconocido; aplicación/captura/campaña no resueltas. Licencia de la revisión exacta pendiente de cotejo. |
| ModSec-WP v2 | Etiqueta heredada por transacción del workbook; se documenta tratamiento de clases adicionales para contradicciones. | 823 / 12.543 / 1.264 | El criterio de referencia y su revisión semántica independiente no están acreditados. CC BY 4.0 según expediente OE2. |
| Figshare GS03 | Etiqueta por escenario/exportación: tres capturas/exportaciones aportan la clase correspondiente. | 6.204 / 6.551 / 19.731 | La procedencia del escenario no valida cada solicitud. Un único escenario/captura concentra XSS; la independencia entre aplicaciones no está acreditada. CC BY 4.0 según expediente OE2. |

Los conteos son membresías de fuente: **181.386 membresías** frente a **181.383 predictores únicos**; hay tres benignos multifuente. Por unidad de asignación, **148.900 membresías (82,09 %) son por registro/transacción** y **32.486 (17,91 %) por escenario**. **19.731/21.229 (92,94 %) de las membresías XSS** tienen asignación por escenario Figshare. Estos denominadores no deben intercambiarse con filas únicas ni con registros de evaluación.

La trazabilidad de DS04 registra etiquetas heredadas en 74.305/74.305 filas y 74.306 membresías. P1 verificó consistencia documental de la homologación por combinación de fuente y etiqueta original; esto no acredita la corrección semántica de cada etiqueta. La cobertura de revisión semántica independiente acreditada es **0/181.383 (0 %)**. OE2 registra además **134 núcleos con conflicto de etiqueta o estado en cuarentena** y 44 convergencias de distintos núcleos a un predictor; son unidades y controles diferentes, no una tasa de error del corpus admitido.

Las métricas de F03/FI07 y las comparaciones de OE2 Fase 3A miden concordancia con etiquetas históricas. No corrigen ni amplían la ausencia de verificación semántica independiente. La concentración de XSS y la genealogía no resuelta limitan inferencias fuera de los contextos representados.

## 3. Instrumento existente y alcance

El instrumento recuperado está en `docs/OE2_Fase_3B_Calidad_Documental.md`, sección **“Instrumento de revisión independiente para el asesor”**. Define una ficha por combinación fuente × clase: inicialmente nueve fichas, una para cada cruce de tres fuentes por tres clases.

Cada ficha registra:

- ID, fuente/versión, clase homologada, unidad de origen (registro, transacción o escenario), tipo de asignación, denominador y unidad;
- documento/sección/tabla de respaldo, criterio original, mapeo y política de conflicto;
- valoración de trazabilidad (acreditada, parcial, indeterminada o no aplicable);
- alcance de la referencia y cobertura de verificación independiente;
- distinción entre conflicto de clase/estado y material en cuarentena;
- dictamen, fundamento, evidencia faltante, fecha y revisor.

La regla de consolidación exige reportar fichas revisadas/elegibles y el soporte agregado cubierto por procedencia, separando trazabilidad documental de validez semántica. **El instrumento actual es una revisión documental**; por sí solo no constituye un protocolo de auditoría por solicitud. D02 lo conserva como fase A y propone abajo una fase B adicional con autorización.

## 4. Responsables e independencia

### Roles

1. **Tesista, responsable de la investigación:** toma y documenta las decisiones de investigación: alcance, población, pregunta, criterios, selección de operaciones/unidades, ejecución, análisis, interpretación y continuidad. Solicita permisos al custodio y conserva la trazabilidad. No presenta la aprobación metodológica del asesor como sustituto de su responsabilidad.
2. **Asesor académico, validador metodológico:** revisa y valida la coherencia del diseño, criterios, ficha, independencia, muestreo, tratamiento de discrepancias y límites inferenciales. Sus observaciones metodológicas quedan registradas. No reemplaza al tesista en la decisión investigativa ni se simula una aprobación académica todavía no emitida.
3. **Especialistas revisores:** propuesta de dos revisores con experiencia demostrable en seguridad web/HTTP y análisis de etiquetas de tráfico. Clasifican de forma independiente; no entrenaron ni ajustaron F03, no asignaron las etiquetas originales y no participan en la selección de resultados que se desean confirmar.
4. **Tercer adjudicador:** especialista distinto de los dos anteriores, designado mediante el procedimiento que valide el asesor; resuelve discrepancias no resueltas sin ver predicciones de F03.
5. **Custodio de materiales:** autoriza o deniega el acceso conforme a derechos, licencia y condiciones institucionales; prepara con el tesista, solo tras autorización, el paquete agregado o la muestra pseudonimizada en acceso controlado. No decide la interpretación investigativa ni comparte datos fuera del alcance aprobado.

La identidad de asesores/especialistas, su aceptación formal y los permisos de acceso no constan acreditados en los documentos consultados. Son prerrequisitos pendientes, no autorizaciones asumidas por D02. La responsabilidad de las decisiones permanece en el tesista; la función del asesor es validar el método y dejar constancia de sus observaciones.

### Salvaguardas de independencia

- Cegar a los revisores frente a predicción, margen, error atribuido a F03, split/rol de evaluación y etiqueta heredada durante la primera clasificación semántica.
- Presentar el criterio de clase aplicable y evidencia primaria necesaria sin revelar la etiqueta del dataset. Cuando el origen sea una etiqueta de escenario, informar el alcance del escenario y no presentar la inferencia contextual como si fuera evidencia de cada fila.
- Requerir declaración de conflictos de interés y de participación previa en creación, anotación, limpieza, selección o evaluación del corpus/modelo.
- Separar IDs de revisión de claves originales y proteger el mapeo. No incluir payloads, credenciales ni muestras de solicitudes en informes o anexos públicos.
- Mantener los datos fuente originales en solo lectura; cualquier derivado de trabajo requiere autorización expresa, almacenamiento aprobado y eliminación/retención según lo que dictamine la institución/custodio.

## 5. Propuesta metodológica concreta

### Fase A — Revisión documental de nueve fichas

1. Congelar la versión del instrumento, criterios, documentos de origen y fecha de corte. Crear nueve fichas vacías para WAMM/ModSec-WP v2/Figshare GS03 × Benign/SQLi/XSS.
2. Entregar al asesor únicamente documentos fuente, metodología de homologación, política de conflictos y conteos agregados de Fase 1/3B/P1. No entregar predicciones, casos individuales ni archivos DS05/DS06.
3. Completar cada campo con referencia verificable, denominador y unidad; marcar explícitamente si el criterio es por registro, transacción o escenario.
4. Revisar aparte el registro agregado de 134 núcleos en cuarentena, solo si el detalle documental agregado está autorizado y disponible. No incorporarlos al denominador de las nueve fichas ni estimar con ellos la tasa de error del corpus admitido.
5. Emitir dictámenes separados de trazabilidad documental y alcance semántico. La fase A puede aceptar el mapeo documentado y aun dejar sin verificar la corrección de las etiquetas.

### Fase B — Validación semántica muestral, sujeta a aprobación

**Población objetivo:** etiquetas originales del corpus histórico y la evidencia primaria que justifica cada unidad. Antes del muestreo se debe aclarar si el objetivo es verificar el mapeo documental, la corrección semántica de observaciones, o ambas. No se combinarán estos estimandos.

**Marco y estratos:** construir un marco agregado y autorizado de fuente × clase original/homologada × unidad de asignación (registro, transacción o escenario), separando corpus admitido y material en cuarentena. Usar conteos únicos o membresías de forma explícita; no mezclarlos. Para etiquetas asignadas por escenario, la unidad primaria de muestreo debe ser el escenario/captura y no fingir independencia de cada solicitud. Si solo existe un escenario elegible, declarar esa limitación y circunscribir el dictamen a ese escenario.

**Diseño propuesto:** selección aleatoria reproducible, con semilla archivada por custodio, dentro de cada estrato elegible y asignación equilibrada de los dos revisores. Como criterio inicial para poder certificar una proporción de etiquetas confirmadas ≥95 % en cada uno de nueve cruces, **102 unidades independientes por cruce** permitirían que el límite inferior unilateral simultáneo del 95 % alcanzara 95 % solo en el caso ideal de cero discrepancias (corrección Bonferroni; cálculo binomial exacto/conservador). Si aparecen discrepancias se debe recalcular el tamaño necesario y reportar el intervalo; no se conserva 102 como tamaño suficiente por defecto. El número final se recalculará con el tamaño finito de cada estrato, diseño por clúster y potencia/precisión acordadas; nunca se sustituye una carencia de escenarios independientes con muchas solicitudes del mismo escenario.

Los conteos agregados publicados muestran soporte nominal para los nueve cruces, pero no prueban que existan 102 unidades semánticas independientes en cada cruce: WAMM XSS tiene 234 membresías con genealogía desconocida y Figshare XSS está concentrado en una sola captura/escenario. Por eso, la factibilidad de muestreo individual o por escenario **no queda confirmada** hasta que el asesor y el custodio revisen un inventario agregado de unidades elegibles. DS05 y DS06 permanecen fuera de cualquier extracción hasta una autorización independiente que los nombre expresamente.

**Clasificación independiente:** cada revisor registra clase adjudicada, confianza (alta/media/baja), fundamento primario y códigos “ambiguo”, “insuficiente evidencia” o “no evaluable”. No se fuerza una etiqueta binaria cuando la evidencia no decide. Los resultados se comparan tras cerrar ambas fichas; conservar acuerdo bruto y matriz de desacuerdos por fuente/clase/unidad. Reportar kappa u otra medida de acuerdo junto con acuerdo observado y prevalencia; la estadística de acuerdo no sustituye el juicio experto ni corrige sesgos de muestreo.

## 6. Criterios de aceptación y resolución de discrepancias

Los criterios se deben aprobar y registrar antes de seleccionar o revisar unidades.

### Aceptación documental (Fase A)

- Nueve fichas con fuente, versión, unidad, criterio y denominador explícitos, o una justificación documentada de no aplicabilidad.
- Cada afirmación de trazabilidad anclada a evidencia primaria identificable; ningún vacío se completa por inferencia del modelo.
- Conciliación de los conteos publicados: distinguir 181.383 registros únicos, 181.386 membresías y denominadores por clase/procedencia.
- Dictamen explícito para genealogía desconocida, etiquetado por escenario y conflictos/cuaren­tena.

Una ficha que no satisfaga esos puntos se marca parcial/indeterminada y bloquea una conclusión de cobertura completa para ese cruce; no se imputa como aprobada.

### Aceptación semántica (Fase B, propuesta para preregistro)

- Dos evaluaciones independientes por unidad y adjudicación de toda discrepancia por un tercer revisor.
- Resultados y límites reportados por estrato, unidad y marco de muestreo; conteos y tasas con denominador, intervalo de confianza y proporción no evaluable.
- Para declarar respaldo semántico de un cruce, proponer como regla conservadora que el límite inferior unilateral simultáneo del 95 % de la proporción de etiquetas confirmadas sea al menos 0,95. Calcular intervalos con corrección por los nueve cruces y diseño real; si no se alcanza precisión o hay pocos clústeres, dictamen inconcluso, no aprobado por falta de discrepancias observadas.
- Cualquier desacuerdo adjudicado como clase distinta, ambigüedad o falta de evidencia se informa por separado; no se resuelve ocultándolo en una tasa agregada ni cambiando la etiqueta.
- El acuerdo entre especialistas se informa con medida y conteos por clase; un valor global alto no compensa desacuerdo concentrado en una clase/procedencia.

El umbral es una **propuesta metodológica**, no un estándar OE2 ya aprobado. El tesista debe ratificarlo o sustituirlo con justificación antes de muestrear, con validación metodológica del asesor. La aceptación no autoriza corregir datasets, seleccionar un modelo ni reescribir retrospectivamente los resultados.

### Resolución

1. Los dos revisores registran dictámenes independientes antes de intercambiar resultados.
2. Comparar y etiquetar los casos como acuerdo, desacuerdo de clase, ambiguo, evidencia insuficiente o no evaluable.
3. El tercer adjudicador revisa solo los discrepantes y la evidencia primaria, sin predicción del modelo. Registra decisión motivada o “no resoluble”.
4. Mantener ambas opiniones iniciales y la resolución como rastro de auditoría. La categoría “no resoluble” permanece como incertidumbre, no se fuerza a una de las tres clases.
5. Entregar un informe agregado con cobertura, selección, exclusiones, acuerdo, matriz de confusión entre revisores, adjudicaciones, intervalos y límites. Suprimir payloads, identificadores directos y datos sensibles.
6. Cualquier cambio futuro de etiqueta requerirá decisión académica/custodio separada, nueva versión de dataset y trazabilidad completa; no forma parte de este protocolo de validación.

## 7. Viabilidad y condiciones para autorizar

| Componente | Factibilidad | Condición pendiente |
|---|---|---|
| Nueve fichas documentales | **Alta** | Aceptación del asesor y acceso a documentos fuente citables; no requiere DS05/DS06. |
| Confirmación del mapeo original | **Media-alta** | Recuperar criterios/versiones de origen; el expediente indica que varias etiquetas son heredadas. |
| Verificación semántica por registro/transacción | **Condicional** | Acceso permitido a evidencia primaria, permiso/custodia, dos especialistas independientes y marco de muestra suficiente. |
| Verificación de etiquetas por escenario | **Limitada** | Escenarios y capturas independientes acreditables; no generalizar desde una sola captura ni desde muchas filas correlacionadas. |
| Soporte estadístico para 9 cruces | **No confirmado** | Inventario agregado de unidades/clústeres elegibles; tamaños nominales por fila no acreditan independencia. |
| Revisión de registros de evaluación restringidos | **Fuera de alcance actual** | Requeriría autorización separada y protocolo que especifique explícitamente su alcance; D02 no los abre. |

**Decisión recomendada:** autorizar Fase A documental ahora; autorizar Fase B solo después del dictamen del asesor, confirmación de independencia de revisores, revisión institucional/custodio de permisos y aprobación del plan de muestreo y resguardo. Si no se consigue evidencia primaria o diversidad de unidades independientes, cerrar con “trazabilidad documental parcial; semántica no verificada” y limitar las conclusiones predictivas a concordancia con etiquetas heredadas en los contextos observados.

## 8. Corrección de D01

D01 se versiona como **v1.1** en `Diagnostico_Operativo_ML_Security_Center.md`. Las hipótesis operativas se expresan con el alcance demostrado:

- **H2 — validación HTTP:** no respaldada en el recorrido comprobado; contrato válido aceptado, versión inválida rechazada con 422. La prueba Laravel automatizada quedó bloqueada en su aserción de entorno, por lo que no se afirma cobertura total de entradas.
- **H3 — procesamiento/transporte/integración:** descartada como explicación del recorrido benigno verificado, pero inconclusa como explicación de los casos P1 por trazabilidad parcial. La indisponibilidad observada fue por Docker Desktop/servicios detenidos y se recuperó.

Esta corrección no revisa hipótesis predictivas con datos nuevos ni cambia el dictamen sobre etiquetas: la verificación semántica sigue sin acreditarse. D01 versión 1.1 no incorpora ni revierte la eliminación preexistente de `web/CLAUDE.md`.

## 9. Referencias locales

- `docs/OE2_Fase_3B_Calidad_Documental.md` — instrumento de nueve fichas y estado de calidad semántica.
- `docs/OE2_Fase_1_Factibilidad_Representatividad.md` — procedencia, soportes y limitaciones de independencia.
- `docs/P1_Diagnostico_F03_v1_2.md` — hipótesis predictivas, trazabilidad de DS04 y límites de etiquetas heredadas.
- `docs/OE2_Fase_3A_Resultados_Desbalanceo_DS03.md` — métricas internas referidas a etiquetas históricas.
- `Diagnostico_Operativo_ML_Security_Center.md` — D01 v1.1, hipótesis H2/H3 corregidas.
