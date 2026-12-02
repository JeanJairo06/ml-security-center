# OE2 — Fase 1B. Ampliación, representatividad y evaluación de características

**Dictamen al 2 de diciembre de 2026, Lima.** Priorizar capturas independientes que amplíen la cobertura de XSS y aporten benign y SQLi en contextos comparables. Conservar el entrenamiento completo como primer comparador para medir el efecto de la ponderación. Preparar en OE3 una comparación de representaciones que mida cuánto se transfiere la señal a aplicaciones inéditas. Esta fase usa exclusivamente documentación y resultados archivados. [Plan maestro](Plan_Maestro_Mejora_F03_v1_2.md) · [Factibilidad OE2](OE2_Fase_1_Factibilidad_Representatividad.md) · [Diagnóstico P1](P1_Diagnostico_F03_v1_2.md)

## 1. Inventario ampliado y elegibilidad

En cobertura se indica qué clases respalda la documentación a la unidad disponible. **B**, **S** y **X** corresponden a benign, SQLi y XSS. «Complementaria» significa que puede aportar a una pregunta acotada tras verificar los pendientes. «Condicionada» exige trazabilidad y compatibilidad antes de contar el aporte. Los DOI sirven como referencias de catálogo. No se consultaron archivos de muestras.

| Fuente | Cobertura y unidad documentadas | Procedencia, dependencia y condiciones de uso | Elegibilidad y aporte |
|---|---|---|---|
| Biblio-US17 · Universidad de Sevilla | B y anomalías sin una referencia S/X triclase acreditada. Método y URI, sin cuerpo. | Un sitio Drupal de producción, 198 días en 2017. CC BY-NC-ND 4.0. La publicación de material adaptado requiere permiso aplicable. Sin vínculo documentado con las tres fuentes de OE2. | **Complementaria** para benign y variación temporal de un sitio. Los días de captura no equivalen a aplicaciones independientes. [Ficha institucional](https://idus.us.es/items/53034f60-d215-44b0-a198-eb8a5229218e) · [Artículo](https://doi.org/10.1186/s42400-024-00336-3) · [Licencia](https://creativecommons.org/licenses/by-nc-nd/4.0/) |
| Captura de 30 días de ModSecurity · Lucz | S y X señalados por reglas en tráfico bloqueado. Sin muestra representativa de B. Registros HTTP con anonimización. | Un servidor de producción con aplicaciones PHP y WordPress. CC BY 4.0. Es un depósito distinto de ModSec-WP v2. Compartir tecnología no acredita un origen común ni independencia de campañas. | **Complementaria** para observar otro contexto de captura. Comprobar qué campos conserva y validar etiquetas fuera del veredicto del WAF antes de considerar un uso triclase. [Ficha Zenodo](https://doi.org/10.5281/zenodo.17178461) · [Artículo](https://doi.org/10.3390/data10110186) |
| ECML/PKDD 2007 · Discovery Challenge | B/S/X por solicitud en documentación del desafío, con otras clases fuera de alcance. | Reto académico y copia documentada por GSI, Universidad de la República. Licencia del original y grupos por aplicación, captura y campaña pendientes. | **Condicionada**, primera opción académica para comprobar si el custodio puede acreditar grupos triclase y términos. La antigüedad limita su representatividad de SaaS actual. [Actas del reto](https://fileadmin.cs.lth.se/ai/Proceedings/ECML-PKDD%202007/DC/workshop_print.pdf) · [Documentación GSI](https://gitlab.fing.edu.uy/gsi/web-application-attacks-datasets/-/blob/d29110f3e696fd73c94b7dee5118af9a00db906a/ecml_pkdd/README.md) |
| HTTP CSIC 2010 | B y anomalías. Incluye escenarios SQLi/XSS, con etiquetas publicadas de normal/anómalo. | Una aplicación de comercio electrónico con tráfico generado. El catálogo IMPACT informa acceso sin restricción y remite al proveedor. OE2 la consideró en el piloto. | **Complementaria** para contraste histórico binario. El catálogo no acredita etiqueta S/X por solicitud ni permiso de redistribución. [Ficha IMPACT](https://impactcybertrust.org/dataset_view?idDataset=940) |
| Normal & Malicious SQLi · Universidad de Kufa | B/S declarados. X ausente. Ficha describe registros web; el artículo relacionado describe consultas. | Mendeley Data v1, CC BY 4.0. Aplicación, origen de cada registro y cruce con WAMM, ModSec-WP v2 y GS03 indeterminados. | **Condicionada** a acreditar unidad HTTP, campos y genealogía. Aporte potencial a B/S; no resuelve la brecha X. [Ficha Mendeley](https://doi.org/10.17632/sx84kj3xfz.1) · [Artículo](https://fjiece.atu.edu.iq/index.php/fjiece/article/view/209) |
| AIT Log Data Set v2.1 · Austrian Institute of Technology | Actividad normal simulada y actividad etiquetada en registros de infraestructura. B/S/X por solicitud HTTP no acreditados. | Ocho entornos de prueba con servicios recurrentes, incluidos WordPress. CC BY-NC-SA 4.0. v2.0 y v2.1 se tratan como una familia; ocho entornos no implican ocho aplicaciones independientes. | **Complementaria** para revisar estructura de grupos y contexto de captura. Sin aporte de X elegible por ahora. [Ficha Zenodo](https://doi.org/10.5281/zenodo.19483937) |
| Web Server Log Dataset · dos organizaciones públicas de Indonesia | Logs de acceso y otros servicios. B/S/X por solicitud y observabilidad del cuerpo sin acreditar. | Dos organizaciones anonimizadas. Licencia MIT declarada por el depósito. Vínculos con las fuentes históricas sin resolver. | **Condicionada** para diversidad de contexto. El originador tendría que confirmar cobertura por clase, campos y etiquetas. [Ficha Zenodo](https://doi.org/10.5281/zenodo.20001206) |
| CICIDS2017 · University of New Brunswick | B/S/X declarados por escenario y flujo de red. Capturas de paquetes disponibles en la ficha. | Entorno controlado. La universidad ofrece acceso a investigadores y exige citar el trabajo. | **Excluir del análisis principal por unidad**. Un flujo o escenario no constituye la referencia de una solicitud HTTP. [Ficha UNB](https://www.unb.ca/cic/datasets/ids-2017.html) |
| WebRequests · ReData Uruguay | URI y representación publicada derivada de varias fuentes. No acredita los campos completos ni grupos triclase independientes. | CC BY 4.0 declarada. Incluye PKDD y CSIC 2010, además de Malicious-URLs. | **Excluir como fuente independiente**. Registrar su relación con PKDD/CSIC para evitar contar el mismo origen dos veces. [Ficha ReData](https://doi.org/10.60895/redata/RWUUSV) |

### Dependencias de origen y decisión de inclusión

- **WAMM** deriva en parte de SR-BH 2020. Tratar SR-BH y sus revisiones como familia relacionada hasta reconstruir el linaje del subconjunto relevante. En **ModSec-WP**, agrupar versiones y exportaciones del mismo banco WordPress. En **Figshare GS03**, agrupar réplicas, formatos derivados y exportaciones con linaje común. Una copia o versión adicional aporta trazabilidad y puede conservar registros. Su elegibilidad como contexto nuevo exige evidencia de un origen independiente.
- **Incluir para desarrollo** cuando haya permisos compatibles, versión y custodio identificados, unidad de solicitud, correspondencia documentada de método, ruta, consulta, cuerpo y sus estados, etiqueta de referencia trazable y separación de clases fuera de alcance. Registrar tamaño y soporte por grupo, redacción, ambigüedad y casos excluidos. Una fuente parcial puede contribuir a un análisis delimitado y conservar su propia estimación.
- **Incluir para evaluación externa** solo con independencia documentada frente al entrenamiento histórico de F03 y el nuevo desarrollo. Registrar aplicación o servicio, captura y ventana, campaña o generador cuando se conozca, relación con otras colecciones y soporte verificable por clase. Mantener juntos vínculos fuertes y procedencias conectadas. Tratar genealogía indeterminada como incertidumbre que impide acreditar novedad.
- **Excluir de la tarea principal** metadatos insuficientes, registros sin etiqueta trazable, flujos de red, valores aislados y variantes derivadas que solo repiten contextos. La ausencia de cuerpo en un log se documentará como no capturado cuando así corresponda. La cuota se verificará con grupos y solicitudes por clase, junto con la concentración del grupo dominante, antes de aceptar volumen adicional. [Procedencia WAMM](https://github.com/CyShield-Security-R-D/WAMM-Dataset-Repository) · [Inventario OE2](https://docs.google.com/spreadsheets/d/1gCZ7IOFeSHBvbdt--EqNDWZHdSCnz0s6IuMhSJEiS-8/edit#gid=880002)

**Resultado de selección.** Cinco fichas se añaden a las cuatro de Fase 1. Ninguna acredita la reserva triclase multiaplicación requerida. La primera opción para cubrirla es localizar colecciones existentes bajo custodia institucional con varias aplicaciones y etiquetas verificables. ECML/PKDD amerita aclarar términos y linaje. Las dos organizaciones del depósito indonesio ofrecen una pista para ampliar el contexto, sujeta a evidencia de cobertura. Las opciones documentales no se admiten al corpus en esta fase.

## 2. Balanceo y recuperación de diversidad

| Clase | Filas DS03 → DS04 | Familias de ruta DS03 → DS04 | Componentes fuertes DS03 → DS04 |
|---|---:|---:|---:|
| Benign | 41.786 → 29.722 | 29.913 → 22.194 | 31.323 → 23.716 |
| SQLi | 70.322 → 29.722 | 26.357 → 16.529 | 31.850 → 19.252 |
| XSS | 14.861 → 14.861 | 149 → 149 | 14.763 → 14.763 |

DS04 elevó la proporción nominal de XSS de 11,70 % a 20 % al retirar 52.664 filas de otras clases. Conservó todos los XSS y el **93,20 % de esa clase siguió perteneciendo a la captura dominante**. En SQLi quedaron el 62,71 % de familias y el 60,45 % de componentes fuertes. Retomar DS03 recupera la cobertura histórica de benign y SQLi para desarrollo. Las aplicaciones independientes, el soporte XSS en otros contextos y la evidencia externa requieren fuentes con nuevo linaje. [Diagnóstico P1](P1_Diagnostico_F03_v1_2.md)

| Tratamiento | Qué aporta | Decisión metodológica |
|---|---|---|
| Submuestreo 40/40/20 | Control histórico de composición y menor coste. Pierde diversidad de las clases reducidas. | Conservar DS04 como artefacto de referencia. En comparaciones futuras, aplicar el tratamiento dentro del train de cada pliegue. |
| Train original elegible, sin pesos | Conserva toda la diversidad disponible y mide el efecto de recuperar registros frente al control. | Comparador obligatorio. La evidencia histórica permite probarlo sin fijar una cuota de clase como objetivo. |
| Train original elegible, ponderado | Ajusta el coste por clase con las mismas observaciones. Puede aumentar la contribución de la captura dominante o de etiquetas inciertas. | Candidato inicial frente a pesos uniformes. Calcular pesos y vocabulario solo en train. Comparar ponderación moderada e inversa según el plan maestro. |
| Ponderación por clase y grupo | Permite estudiar dominancia de capturas grandes. El linaje incierto reduce la validez de los pesos. | Sensibilidad futura solo con grupos acreditados. Registrar el peso total efectivo por clase y captura. |

Con FI04-M01 y R0-D, el train original obtuvo 99,6377 % de Macro-F1 medio y el balanceado 99,6236 %. En resultados agrupados, el balanceado redujo falsas alarmas de 0,2848 % a 0,2058 %, subió recall XSS de 99,3944 % a 99,4751 % y redujo recall SQLi de 99,6701 % a 99,5663 %. Son diferencias descriptivas internas. Sustentan comparar los tratamientos sobre los mismos grupos y métricas. La necesidad del 40/40/20 como regla fija queda sin respaldo experimental externo.

## 3. Representación y generalización

R0-D, usado por F03, representa el texto observado de ruta, consulta y cuerpo mediante TF-IDF de trigramas y vocabularios por campo. Puede retener regularidades informativas, nombres y formatos de una aplicación, además de patrones de captura. Una observación recortada o con texto fuera de vocabulario aporta menos señal. Los estados sin texto dejan un bloque vacío y pueden correlacionarse con procedencia. F03 conserva el método en el contrato. R0-D no lo incorpora como atributo. [Diagnóstico P1](P1_Diagnostico_F03_v1_2.md)

| Control o representación FI04-M01 | Macro-F1 medio original / balanceado | Lectura para el diseño |
|---|---:|---|
| R0-A · trigramas con método y campos textuales | 99,6735 % / 99,6614 % | Control textual con método. |
| R0-B · n-gramas de 3 a 5 con método y texto | 99,5754 % / 99,5544 % | Ampliar el rango no mejoró el control R0-A en este protocolo. |
| R0-D · trigramas de ruta, consulta y cuerpo | 99,6377 % / 99,6236 % | Referencia de representación, evaluada aquí con M01 y no con el artefacto final F03-M02. |
| R0-C3 / C35 · solo consulta y cuerpo | 71,7103 % / 71,9443 % y 71,6423 % / 71,7590 % | Falsas alarmas agrupadas entre 75,50 % y 76,32 %. Retirar toda la ruta puede eliminar información útil. |
| R1-A · atributos manuales, mejor media dentro de R1 en ambos tratamientos | 95,6769 % / 95,9848 % | Alternativa interpretable para contrastar en OE3. |
| R2-A / R2-B · híbridos | 99,6351 % / 99,6478 % y 99,6183 % / 99,6463 % | Rendimiento interno similar a R0-D. Transferencia externa pendiente. |
| R3-A-P3 · solo ruta | 98,7116 % / 98,6861 % | El corpus contiene señal predictiva en la ruta. Este control no identifica cuánto usa F03. |
| R3-A-M3 · solo método | 52,3938 % / 52,3938 % | Control contextual con falsas alarmas agrupadas del 99,12 %. |
| R3-B · estructural | 80,1672 % / 78,8815 % | Existe señal estructural interna. Falta distinguir su aporte estable de la señal del proceso de captura. |

Los resultados proceden de los seis `consolidated.json` de FI04, con cinco pliegues de desarrollo y 126.969 predicciones agregadas por condición. Los identificadores comienzan por `FI04_R0`, `FI04_R0C`, `FI04_R1`, `FI04_R2`, `FI04_R3A` y `FI04_R3B`. Las medias agregan los pliegues. Las tasas de falsas alarmas y recall citadas corresponden a la matriz agrupada. Se reutilizaron resultados, sin ejecutar experimentos.

### Criterio operativo para OE3

Una característica será candidata a **señal transferible** si su aporte a la clasificación se conserva en aplicaciones y capturas excluidas del ajuste, medido dentro de clases y perfiles de captura comparables. La ruta, la presencia de campos y los atributos estructurales pueden aportar información útil y a la vez revelar contexto. La decisión se sustentará en su contribución fuera de grupo, la variación entre aplicaciones y las falsas alarmas, además de su interpretabilidad.

| Control futuro | Comparación conceptual e interpretación |
|---|---|
| Ablación por bloques | Comparar R0-D, solo ruta, solo consulta y cuerpo, y una opción con menor peso de la ruta. Mantener estimador, tratamiento y grupos. Evaluar cada representación completa y cada ablación en aplicaciones excluidas del ajuste. |
| Disponibilidad y procedencia | Comparar los perfiles con estados de captura equivalentes. Medir, como diagnóstico separado, cuánta procedencia predice cada bloque dentro de clases con soporte común. Usar metadatos de origen para control y reporte. Una procedencia fácilmente predecible indica una correlación que debe contrastarse con el error externo. Un resultado bajo no prueba independencia. |
| Validación agrupada | Mantener íntegros los componentes y excluir aplicaciones, capturas y campañas vinculadas del ajuste del pliegue. Ajustar pesos, vocabulario y selección en train. Reportar omisión estricta, recall por clase y falsas alarmas por grupo con denominadores e intervalos agrupados. Estratos sin soporte común se declaran inconclusos. |
| Sensibilidad a grupos dominantes | Comparar el resultado interno con el obtenido al excluir del desarrollo un grupo dominante, si queda soporte. Registrar cambios por clase y aplicación. Reservar una prueba externa nueva para la comparación final contra F03 congelado. |

**Confirmado** · concentración de XSS, reducción de diversidad de benign/SQLi, señal de ruta y estructura bajo FI04, y pérdida histórica de rendimiento al excluir toda la ruta. **Por comprobar** · dependencia efectiva de F03 de la procedencia, explicación de sus errores exploratorios, ganancia de ponderar clases, utilidad de una representación menos contextual y efecto de incorporar fuentes independientes. Una revisión de OE3 complementa la ampliación porque mide el aporte de características en los nuevos contextos. [Validación por bloques](https://doi.org/10.1111/ecog.02881)

## 4. Comparación de estrategias

| Escenario | Resuelve | Límite | Prioridad |
|---|---|---|---|
| Mejorar el tratamiento del desbalanceo | Recupera filas elegibles y prueba costes por clase sin descartar ejemplos. | Los mismos grupos XSS siguen dominando. | Primera comparación experimental autorizada sobre desarrollo. |
| Ampliar la diversidad del corpus | Aporta aplicaciones y capturas nuevas y permite reservar una evaluación con independencia acreditada. | Requiere soporte por grupo, etiquetas adecuadas y acceso verificable. | Primera prioridad de OE2. |
| Revisar la representación | Permite medir y reducir dependencias contextuales mediante ablaciones y estabilidad entre grupos. | Un corpus concentrado limita lo que se puede demostrar sobre transferencia. | OE3 posterior a confirmar factibilidad de grupos. |
| Combinar intervenciones con contrastes controlados | Permite distinguir el efecto de datos, pesos y representación y explorar interacciones relevantes. | Cambiarlos juntos desde el inicio impide atribuir el resultado. | Estrategia prioritaria. Comparar por etapas y probar combinaciones seleccionadas en desarrollo antes de congelar. |

## 5. Versionado propuesto para OE2

1. **Referencia histórica.** Conservar OE2-CAND-v0.1, DS03–DS06 y sus manifiestos de origen. Mantener F03 v1.2 vinculado a DS04.
2. **Candidato de ampliación**, con identificador provisional `OE2-CAND-v0.2`. Crear tras autorización separada un manifiesto descendiente con relación al padre, DOI o custodio, revisión, licencia, procedencia, contrato, mapeo de etiquetas, controles de duplicidad, soporte por grupo y huellas. Documentar exclusiones y dudas de linaje. Una fuente complementaria conserva identificador propio y finalidad explícita.
3. **Roles versionados aparte.** Conservar el maestro y registrar asignaciones por ID y grupo, versión del contrato, reglas, semilla, huella y resultado de controles de cruces. Mantener una reserva externa con custodia y acceso documentados. Cambios de población, etiquetas, representación de entrada o partición requieren una nueva revisión identificable, sin sobrescribir el antecedente.
4. **Calidad reproducible.** Preservar la etiqueta original y registrar por separado corrección, evidencia y revisión. Documentar cobertura y dispersión por aplicación y captura, estados de campo y usos autorizados. La admisión de una fuente y el arranque de la fase siguiente quedan sujetos a autorización.

## 6. Continuidad integrada y recomendación

| Orden | Objetivo | Resultado que habilita el siguiente paso |
|---|---|---|
| 1 | **OE2** · Seleccionar fuentes por su aporte de grupos trazables. Priorizar XSS en varias aplicaciones junto con B/S en esos contextos. | Matriz clase por grupo, permisos, etiquetas, contrato y evidencia de independencia para desarrollo y reserva. |
| 2 | **OE3** · Preespecificar comparaciones y ablaciones. Revisar observabilidad de campos y aportar criterios de estabilidad entre aplicaciones. | Configuraciones comparables y supuestos de captura explícitos. |
| 3 | **OE4** · Tras autorización, comparar submuestreo histórico y train completo, y luego pesos uniformes y ponderados con R0-D fijo. Comparar después representaciones y aporte de nuevas fuentes sobre el mismo conjunto de referencia de desarrollo. | Un candidato congelado, con variantes de desarrollo trazadas y configuración reproducible. |
| 4 | **OE5** · Comparar candidato y F03 en las mismas solicitudes de una reserva externa nueva con criterios del plan maestro ratificados. | Diferencia en omisión estricta, falsas alarmas y recall por clase con incertidumbre por grupo. Verificación operativa posterior si corresponde. |

**Recomendación.** Ampliar primero la cobertura independiente y usar el train completo como comparador para la ponderación. Preparar la revisión de OE3 como contraste complementario. Si la selección documental no acredita grupos nuevos con soporte y etiquetas compatibles, la tesis puede sostener una conclusión interna y dejar la transferencia externa como no demostrada. No se descargaron muestras ni se leyó contenido de DS05 o DS06. No se modificaron corpus, artefactos, modelo o prototipo. La fase 2 no se inició.
