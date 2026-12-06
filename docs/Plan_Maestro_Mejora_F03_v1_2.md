# Plan maestro de mejora de F03 v1.2

**Estado** · Propuesta metodológica para autorización. P0 y P1 se consideran cerrados para este alcance. F03 v1.2 queda como referencia congelada. El diagnóstico de P1 motiva el estudio y sus seis casos quedan fuera de la selección, el ajuste y la evaluación confirmatoria. [Diagnóstico P1](P1_Diagnostico_F03_v1_2.md)

**Continuidad OE6** · La evolución arquitectónica aplicada se rige por el [Plan Maestro OE6 v1.0](Plan_Maestro_OE6.md), aprobado para diseño e incorporación documental. F03 v1.2 y sus resultados acreditados se conservan; este plan metodológico mantiene su alcance de mejora predictiva separado de la integración observacional multiaplicación.

**Pregunta principal** · ¿Una nueva versión reduce las solicitudes SQLi o XSS que se clasifican como benignas en aplicaciones y capturas nuevas, manteniendo las falsas alarmas y el rendimiento operativo dentro de límites predefinidos?

## 1. Plan maestro y decisiones por fase

| Fase futura | Trabajo | Evidencia para avanzar |
|---|---|---|
| 1. Fuentes y factibilidad | Inventariar los candidatos, verificar procedencia, licencia, etiquetado, captura y vínculos entre aplicaciones, campañas, generadores y registros. Priorizan las fuentes que aportan contextos nuevos con soporte de las tres clases. | Inventario trazable, matriz fuente × clase × contexto, reglas de etiquetado, mapa de dependencias y factibilidad de las particiones. |
| 2. Diseño y registro previo | Reservar una prueba externa nueva, definir la unidad de agrupación, fijar métricas, márgenes, potencia, presupuesto y reglas de selección. Crear una versión nueva del protocolo y de sus manifiestos cuando se autorice. | Protocolo firmado y asignaciones auditables con cero cruces conocidos. Límites operativos y reglas estadísticas ratificados antes de ajustar. |
| 3. Desarrollo comparativo | Comparar datos completos con y sin ponderación. Usar el submuestreo histórico como control metodológico. Evaluar después representación y estimador sobre las mismas particiones. | Predicciones fuera de pliegue, resultados pareados y un candidato seleccionado por la regla registrada. |
| 4. Confirmación y decisión | Congelar un candidato y compararlo con F03 v1.2 en una única evaluación de la nueva prueba externa. Verificar portabilidad y desempeño operativo en el banco de pruebas de OE5 si supera la evaluación predictiva. | Matriz de confusión, diferencias e intervalos por grupos, trazabilidad de las ejecuciones y dictamen de promoción, resultado inconcluso o mantenimiento de F03 v1.2. |

## 2. Matriz comparativa de alternativas

| Alternativa | Qué permite comprobar | Riesgo principal | Decisión propuesta |
|---|---|---|---|
| Registros originales completos, sin pesos | Efecto de recuperar diversidad frente al submuestreo histórico. | Las clases y capturas dominantes pueden orientar la frontera de decisión. | Control obligatorio. Usar el train original elegible para cada pliegue. |
| Registros completos con pesos por clase | Efecto de la ponderación conservando los mismos registros. | El peso inverso puede amplificar etiquetas dudosas o el predominio de una única captura XSS. | Primera alternativa. Comparar pesos uniformes, inversos y un punto intermedio preespecificado. |
| Registros completos con pesos por clase y grupo | Sensibilidad al volumen desproporcionado de algunas capturas o familias. | El linaje incompleto puede inducir pesos poco fiables. Los grupos pequeños pueden recibir peso excesivo. | Análisis secundario solo con grupos trazables. Predefinir topes y publicar la masa de ponderación por clase y grupo. |
| Submuestreo histórico reproducido dentro de train | Efecto del tratamiento histórico sobre diversidad y desempeño. | Elimina familias y componentes. Una selección realizada antes de formar los pliegues distorsionaría la comparación. | Usarlo como control en nuevos pliegues siguiendo su regla documentada. F03 v1.2 se conserva como referencia aparte. |
| Submuestreo que prioriza cobertura de grupos | Opción si el coste de datos completos excede el presupuesto. | Sigue eliminando registros y puede cambiar las proporciones por procedencia. | Contingencia. Declarar familias y componentes retenidos, estratos afectados y variación entre semillas. |
| Sobremuestreo por repetición o interpolación | Cambia la contribución relativa de una clase. | La repetición no aporta contextos. La interpolación sobre vectores dispersos dificulta mantener una interpretación válida de la observación. | Excluir del diseño inicial. |
| Nuevas fuentes independientes, con trazabilidad de origen | Mejora potencial de cobertura por aplicación, captura y clase. | Sesgo fuente–clase persistente o linaje compartido entre repositorios. | Prioridad de OE2. Incorporar datos autorizados y comparar la ampliación como intervención separada. |

Para pesos por clase, calcular las frecuencias únicamente en el train de cada ajuste. La propuesta compara pesos uniformes, raíz de la frecuencia inversa relativa y frecuencia inversa relativa, normalizados para que el peso medio por fila sea uno. Esto facilita interpretar el cambio junto con la regularización. La ponderación cambia el coste de los errores en el ajuste. La diversidad real depende de las observaciones y su procedencia. [Documentación de LinearSVC](https://scikit-learn.org/stable/modules/generated/sklearn.svm.LinearSVC.html)

## 3. Representatividad, calidad e independencia

- Definir la población objetivo antes de ampliar el corpus. Documentar tipos de aplicación web, procedencia y forma de captura, presencia de campos y prevalencia estimada de clases. Informar si la prueba reproduce la prevalencia de uso o se enriqueció para asegurar soporte. En una muestra enriquecida, informar la prevalencia observada junto con las métricas sensibles a ella.
- Inventariar por fuente la versión, permisos de uso, aplicación, captura, ventana temporal, campaña o generador cuando exista, criterio de etiqueta, campos disponibles y reglas de redacción. Un nombre de repositorio o un archivo distinto aporta una pista de procedencia. La independencia requiere revisar vínculos de origen.
- Auditar una muestra de etiquetas estratificada por clase, fuente y escenario, con selección reproducible y soporte suficiente para los estratos minoritarios. Revisar contra la evidencia original disponible y registrar denominadores, discrepancias, ambigüedad y resolución. Leer la etiqueta de referencia de la prueba externa sin consultar predicciones. Si se sobrerrepresentan estratos, informar tasas por estrato y usar pesos de diseño para estimar una tasa global.
- Preservar el registro original y versionar referencias corregidas con motivo y evidencia. Si un caso queda indeterminado, registrar su volumen y razón. Aplicar una regla fija de elegibilidad antes de evaluar y cuantificar el efecto que tendría el conjunto indeterminado en la cobertura.
- Mantener los componentes fuertes completos y agrupar por aplicación y captura, conservando juntas campañas o generadores con vínculo comprobado. Usar el cierre transitivo cuando los vínculos conecten varias unidades. Auditar familias de ruta compartidas como dependencia débil y, si hay soporte, repetir el análisis de desarrollo con una separación más estricta. Tratar genealogía desconocida como incertidumbre explícita. Reservar la prueba externa a grupos con independencia documentada respecto del entrenamiento histórico de F03 y del desarrollo nuevo.

## 4. Protocolo experimental propuesto

### 4.1 Particiones

- **Desarrollo histórico**. Partir de los registros originales de entrenamiento elegibles. Para cada fuente nueva autorizada, asignar grupos completos a desarrollo o a prueba externa antes de usar sus resultados. Ajustar representaciones, pesos y modelos exclusivamente con los grupos de entrenamiento del pliegue pertinente.
- **Validación interna**. Usar validación cruzada anidada por grupos. Proponer cinco pliegues externos y tres internos, sujetos al inventario de grupos. Los internos seleccionan configuraciones y los externos producen predicciones fuera de pliegue para comparar familias de alternativas. Estratificar por clase cuando sea compatible con la integridad de grupos. Ante clases ausentes o soporte insuficiente, reducir pliegues o ampliar cobertura según una regla registrada antes de observar desempeño. [Validación anidada](https://scikit-learn.org/stable/auto_examples/model_selection/plot_nested_cross_validation_iris.html) · [Estratificación por grupos](https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.StratifiedGroupKFold.html)
- **Prueba confirmatoria nueva**. Reservar aplicaciones y capturas completas con independencia verificable. Cuando represente el escenario de uso, preferir una ventana posterior. Si falta soporte independiente, limitar la conclusión a desarrollo. P01–P06, DS05 y DS06 quedan fuera del diseño de ajuste y de la nueva evaluación. DS05 conserva su función de antecedente histórico.

### 4.2 Comparaciones y elección del candidato

| Paso | Comparación | Condición fija |
|---|---|---|
| A. Datos y pesos | Submuestreo histórico frente a train original completo sin pesos. Sobre train completo, comparar sin pesos frente a las dos intensidades de ponderación. | R0-D, LinearSVC con la configuración histórica y las mismas asignaciones de grupos. En el contraste de pesos, compartir vocabulario e IDF ajustados al train del pliegue. En el contraste de submuestreo, cada rama ajusta su vectorizador en sus registros, por lo que el efecto incluye cambios en vocabulario e IDF. |
| B. Representación | R0-D frente a una opción TF-IDF de caracteres con rangos de n-gramas más amplios y frente a una opción que reduzca la dependencia del contexto de ruta. Incluir un control solo ruta para medir señal contextual. Considerar atributos estructurales de disponibilidad de campos en un análisis secundario. | Mantener el estimador, el tratamiento de datos y las asignaciones. Usar la misma ventana y contrato de entrada. Informar dimensiones, coste y rendimiento por procedencia. |
| C. Estimador | LinearSVC frente a regresión logística regularizada sobre la representación seleccionada. | Mismas particiones, entradas y presupuesto de búsqueda. Reservar modelos más complejos para una revisión justificada por los resultados. |
| D. Aporte de nuevas fuentes | Entrenamiento original frente a original más fuentes nuevas asignadas a desarrollo. | Misma configuración y validación sobre los mismos grupos de referencia. Mantener la prueba externa sellada. |

Preespecificar una rejilla corta de regularización y un presupuesto máximo de ajustes. Ordenar los candidatos elegibles por menor omisión estricta, aplicando primero las guardas de falsas alarmas, recall por ataque y Macro-F1 en las predicciones de desarrollo. Resolver empates con menor coste de inferencia y menor complejidad. Las decisiones secuenciales A–D consumen evidencia de desarrollo. La comparación confirmatoria, con un único candidato congelado, sostiene la conclusión principal. Si se estudian calibración o cambios de umbral, definirlos en desarrollo agrupado y congelar su política antes de la prueba. Los márgenes de LinearSVC solo se interpretarían como probabilidades tras una calibración verificada. [Ajuste de umbrales](https://scikit-learn.org/stable/modules/classification_threshold.html)

### 4.3 Métricas, incertidumbre y criterios de aceptación

Comparar F03 v1.2 y el candidato sobre exactamente las mismas solicitudes de la nueva prueba. Usar diferencias pareadas, en puntos porcentuales, con intervalos unilaterales del 95 % mediante remuestreo de los grupos independientes. Mantener ambos resultados de cada solicitud juntos en cada réplica y documentar el tratamiento de réplicas sin soporte de clase. Publicar matriz de confusión, conteos y denominadores por clase, aplicación, fuente y estado de captura. Complementar el resultado global por solicitud con un resumen por grupos y un análisis de sensibilidad al retirar cada grupo dominante.

| Criterio | Umbral de diseño propuesto para ratificar antes del ajuste |
|---|---|
| Mejora principal | Reducción de omisión estricta de al menos **0,25 pp** en la estimación puntual. El límite inferior unilateral para la mejora debe superar cero. La omisión estricta es la fracción de SQLi/XSS que sale como benign. |
| Falsas alarmas | El límite superior unilateral del aumento debe ser como máximo **0,50 pp**, medido sobre solicitudes benignas. |
| Rendimiento por clase | El límite inferior unilateral del cambio en recall debe ser al menos **−1,00 pp** para SQLi y XSS por separado. Esto cubre también errores de confusión entre ambas clases. Para Macro-F1, el límite inferior debe ser al menos **−0,50 pp**. |
| Cobertura y servicio | **100 % de predicciones válidas** en la prueba confirmatoria y cero fallas del clasificador. Antes de cualquier promoción, verificar las guardas vigentes de latencia, memoria y contrato de OE4/OE5 en condiciones comparables, con límites numéricos fijados antes de ejecutar. |
| Suficiencia de evidencia | Antes de entrenar, estimar por simulación la potencia para detectar la mejora mínima y sostener las guardas, con al menos **80 %** como objetivo. Incorporar tasas iniciales de desarrollo, desacuerdos pareados plausibles, tamaños de grupos, dependencia intragrupo y soportes por clase. Registrar mínimos de grupos y filas por clase derivados del cálculo. |

Los números anteriores son valores de diseño propuestos. Deben ratificarse según el coste de los falsos negativos, las falsas alarmas y la factibilidad de conseguir grupos. La decisión confirmatoria exige superar todos los criterios. Si la evidencia resulta insuficiente, el dictamen será inconcluso. Si alguna guarda falla con evidencia suficiente, se mantiene F03 v1.2 como referencia y el candidato queda como resultado experimental. La prueba externa se utiliza una vez para la decisión de esta versión. Cualquier ajuste posterior exige otra evaluación independiente.

## 5. Impacto sobre OE2–OE5

| Objetivo | Actualización futura | Evidencia de salida |
|---|---|---|
| OE2 · Dataset | Auditar etiquetas, verificar genealogía, inventariar representatividad e incorporar fuentes autorizadas con cobertura complementaria. Versionar roles y asignaciones por grupos. | Manifiesto de fuentes, matriz de cobertura, registro de etiquetas y comprobación de cruces. |
| OE3 · Características | Evaluar las representaciones preespecificadas, documentando límites de entrada, bloques, cobertura y dependencia de contexto. | Especificación versionada, controles de ablación y resultados fuera de pliegue. |
| OE4 · Modelo | Comparar tratamientos y estimadores. Registrar la configuración final, el contrato, las huellas y el motivo de selección. Incorporar la corrección de CT-08 de P1 en la próxima revisión documental. | Bundle candidato independiente, manifiesto de ejecución y pruebas de compatibilidad. |
| OE5 · Evaluación | Ejecutar la comparación externa pareada y las comprobaciones de desempeño operativo tras superar los criterios predictivos. | Informe confirmatorio, métricas por grupo, intervalos, latencia y memoria bajo condiciones registradas. |

## 6. Recursos, riesgos y reproducibilidad

| Recursos o riesgos | Tratamiento |
|---|---|
| Escasez de capturas independientes y genealogía incompleta | Responsable de datos con acceso a inventario y evidencia de origen. Priorizar cobertura demostrable por aplicación y clase. Si hay pocos grupos informativos, ampliar cobertura antes de la confirmación. |
| Etiquetas heredadas y asociación clase–fuente | Tiempo de revisión de etiquetas y acceso a la evidencia original. Registrar ambigüedad, resolver referencias antes de inferir y vigilar la concentración de pesos por estrato. |
| Coste de ajuste y representación | Comenzar con CPU y matrices dispersas. Estimar RAM, disco y tiempo en desarrollo con una corrida de factibilidad después de la autorización. Presupuestar por número de configuraciones × pliegues internos × pliegues externos, más reajustes y comparaciones finales. |
| Reproducibilidad y exposición del conjunto de prueba | Registrar versión de código y dependencias, semillas, asignaciones de grupos, parámetros, huellas de entradas y resultados, entorno y recursos. Guardar predicciones por ID controlado y el registro de acceso a la prueba. Mantener una copia verificable de F03 v1.2 y aplicar los mismos criterios de captura a ambos modelos. |

## 7. Recomendación

Continuar con **OE2 primero**, centrado en demostrar que hay aplicaciones y capturas suficientemente independientes y con soporte por clase. Para la primera comparación autorizada, conservar los registros originales elegibles y enfrentar **pesos de clase frente a pesos uniformes**, ambos con R0-D y LinearSVC. Así se mide la utilidad de la ponderación por separado del cambio de representación. La nueva versión se justifica si demuestra una mejora externa reproducible con falsas alarmas y costes operativos aceptables.

### Referencia metodológica adicional

Roberts et al., 2017. Validación cruzada con datos dependientes y diseño por bloques. [Ecography](https://doi.org/10.1111/ecog.02881)

## 8. Decisión consolidada de Fase 1C

**Estado de avance.** La factibilidad documental se cerró con cero fuentes nuevas acreditadas. Quedaron preparadas las consultas a TDNET y RSL-0490. La primera busca identificar solicitudes completas por aplicación y captura. La segunda busca aclarar qué procedencias y unidades permanecieron en el corpus después de reagrupar. CSIC y los derivados de HttpParams se contabilizan por linaje y no como procedencias independientes en los subconjuntos relacionados.

| Escenario | Decisión y alcance |
|---|---|
| Fuentes nuevas acreditadas | Proponer autorización por subconjunto y rol al confirmar disponibilidad, permisos, contrato, etiquetas, independencia y aporte agregado. En la fase siguiente preespecificar suficiencia y reservar grupos externos independientes tanto de F03 como del desarrollo futuro. |
| Evidencia insuficiente | Mantener el alcance interno y proponer el contraste agrupado en DS03 descrito en Fase 1C. Comparar primero composición y ponderación con R0-D/LinearSVC fijos. Conservar DS04 como antecedente y excluir DS05, DS06 y P01–P06 de esta alternativa. |
| Promoción de una nueva versión | Exigir la comparación pareada externa y las guardas del §4.3. Un resultado interno puede justificar investigación adicional. La generalización a SaaS inéditos permanece sin demostrar hasta una prueba independiente. |

La secuencia conserva OE2 → OE3 → OE4 → OE5 y distingue la autorización de enviar consultas de la autorización para adquirir datos y ejecutar la fase 2. [Informe Fase 1C](OE2_Fase_1C_Consolidacion_y_Factibilidad.md)

## 9. Fase 2A · Diseño interno preparado

Las fases documentales 1, 1B y 1C quedan cerradas. La ampliación externa continúa en paralelo y pendiente de disponibilidad y elegibilidad. El diseño interno fija DS03, cinco pliegues por componente fuerte, R0-D y LinearSVC. Compara cuatro tratamientos preespecificados y limita sus conclusiones al desarrollo P4. La ejecución y la fase 3 requieren autorización expresa. [Protocolo Fase 2A](OE2_Fase_2A_Protocolo_Desbalanceo_DS03.md)

## 10. Fase 3A · Ratificación y verificación previa

El 2 de diciembre de 2026, el investigador ratificó expresamente los márgenes, intervalos, corrección por comparaciones múltiples y reglas de decisión del protocolo Fase 2A. Autorizó únicamente la comparación interna de DS03 bajo ejecución secuencial y con detención ante recursos insuficientes.

- **T0.** Control de submuestreo aplicado dentro del train de cada pliegue, con pesos uniformes. Sus resultados corresponden a ese tratamiento experimental y no constituyen una reproducción exacta de F03 v1.2.
- **Recursos.** La nueva medición de Windows mediante GlobalMemoryStatusEx registró 3.114.164.224 bytes de memoria física disponible (2,90 GiB), por debajo de los 4 GiB previstos. El volumen de trabajo tenía aproximadamente 987 GiB libres, por encima de la reserva de 1 GiB.
- **Dictamen.** Ejecución detenida en la verificación previa por memoria insuficiente. Cero ajustes y cero pliegues ejecutados. Quedan pendientes la matriz de resultados, los contrastes y el informe de consumo experimental. Se conservan la ratificación, las verificaciones previas de integridad y el presupuesto original.

- **Reanudación (2026-12-02 08:10:26, Lima).** Windows informó 2.819.506.176 bytes de RAM física disponible (2,63 GiB) mediante GlobalMemoryStatusEx. Se mantiene el bloqueo por el umbral de 4 GiB. Cero ajustes y cero pliegues ejecutados.

## 11. Fase 3A · Ejecución interna completada

La reanudación quedó habilitada con 4,93 GiB de RAM física disponible. Se completaron cinco pliegues y 126.969 predicciones fuera de pliegue por condición. T2 y T3 no alcanzaron la mejora primaria de omisión estricta. T1 se conserva como comparador interno. La ejecución no habilita promoción ni extrapolación a aplicaciones inéditas. [Informe de Fase 3A](OE2_Fase_3A_Resultados_Desbalanceo_DS03.md)


## 12. Fase 3B · Calidad documental consolidada

OE2 documenta las tres procedencias y distingue etiquetas por registro/transacción y por escenario. P1 acredita trazabilidad documental de las 74.306 membresías de DS04. En DS01, 19.731 de 21.229 XSS proceden del etiquetado por escenario. La cobertura de revisión semántica independiente acreditada sigue en cero. El instrumento y las dependencias de revisión quedan pendientes del asesor. [Informe de Fase 3B](OE2_Fase_3B_Calidad_Documental.md)

## 13. Fase 3E — Cierre del diagnóstico y estado operativo

Se consolidaron las evidencias disponibles de 3A, 3B y del expediente previo MVP.05. En 3A, T2/T3 no alcanzaron el criterio principal y T1 se conserva solo como comparador experimental interno; 3B mantiene pendiente la validación semántica independiente de etiquetas. No se localizaron informes separados de 3C y 3D en `docs/`; la evidencia histórica de integración/rendimiento no se asigna a dichas fases sin trazabilidad documental.

La verificación actual confirmó las huellas de F03 v1.2 y la sintaxis de Compose. El estado de Docker no permitió consultar salud de los servicios; WSL fue denegado, PHP/Composer no están disponibles en PowerShell y Python de Windows no pudo importar desde la ruta UNC. Por ello, las pruebas, el contrato HTTP y el caso benigno en vivo quedan sin verificar. El benchmark anterior se reutiliza sin repetición. Dictamen operativo actual: **pendiente por bloqueo de entorno**, no validación predictiva externa. F03 v1.2 sigue como referencia operativa congelada; T1 no se promueve. Véase el [informe de Fase 3E](OE2_Fase_3E_Cierre_Diagnostico_Verificacion_Operativa.md).
