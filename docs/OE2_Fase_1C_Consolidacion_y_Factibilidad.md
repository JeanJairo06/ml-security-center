# OE2 · Fase 1C — Consolidación y factibilidad de ampliación

**Dictamen.** La ampliación es una vía metodológicamente justificada, con **cero colecciones nuevas acreditadas** para incorporarse al corpus o sustentar una reserva externa. La decisión inmediata es preparar dos consultas documentales. TDNET tiene prioridad para comprobar si conserva solicitudes completas de aplicaciones adicionales. RSL-0490 tiene prioridad como antecedente de agrupación y como consulta sobre trazabilidad del subconjunto HTTP, si existe. El corpus vigente permite un estudio interno de tratamientos. [Fase 1](OE2_Fase_1_Factibilidad_Representatividad.md) · [Fase 1B](OE2_Fase_1B_Ampliacion_y_Representacion.md) · [Evidencia OE1](OE2_Investigacion_Complementaria_Datasets_OE1.md)

## 1. Inventario unificado y elegibilidad documental

Las filas agrupan linajes conocidos o enumeran candidatos distintos con una disposición común. Compartir un origen parcial impide sumar ambos como evidencia independiente en ese tramo. Una dependencia indeterminada queda pendiente, sin inferir que hubo filas duplicadas. B = benign, S = SQLi, X = XSS.

| Colección o familia | Dependencia y unidad conocida | Disponibilidad y permisos documentados | Elegibilidad y complemento potencial |
|---|---|---|---|
| WAMM / SR-BH y derivados | Linaje parcial compartido, con WAMM en el corpus vigente y SR-BH en RSL-0405. | Fuentes históricas documentadas. Licencia de la revisión exacta WAMM pendiente. | **Histórica.** Las ediciones derivadas no acreditan X en nuevas aplicaciones. |
| ModSec-WP v2 / ediciones del mismo banco | Transacciones WordPress del mismo entorno de investigación. ModSec-Learn, UE-02, queda separado con vínculo indeterminado. | CC BY 4.0 según el expediente para ModSec-WP v2. | **Histórica.** Nuevas exportaciones del mismo entorno conservan su linaje. |
| Figshare GS03 y derivados | Tres exportaciones históricas. Una sola captura aporta 19.731 X del maestro. | CC BY 4.0 según expediente de OE2. | **Histórica.** Sus exportaciones derivadas no amplían la diversidad acreditada. |
| TDNET · RSL-0076 | Mezcla de HTTP y entradas aisladas. CSIC, HttpParams, Kaggle, XSSed, open-appsec y material experimental. HttpParams reutiliza valores benignos de CSIC. | Publicaciones de insumos identificadas. No consta depósito verificable de la compilación, derechos por subconjunto ni disponibilidad de solicitudes completas por aplicación. | **Prioridad 1, pendiente.** De los 48.314 X declarados, el número de solicitudes completas elegibles sigue indeterminado. Posible aporte B/S/X si hay capturas nuevas con soporte. [TDNET](https://doi.org/10.1109/ACCESS.2026.3725181) · [Linaje HttpParams](https://github.com/Morzeux/HttpParamsDataset) |
| UE-03 · RSL-0490 / RSL-0299 | Un corpus base compartido de 248.389 entradas textuales o JSON. Revisión a 180.730, con agrupación por plantilla. Comparte CSIC y HttpParams con TDNET. | Artículo 0490 CC BY 4.0. Esa licencia cubre el artículo. Depósito, versión reutilizable y permisos del corpus derivado siguen pendientes. | **Prioridad 2, pendiente.** Aporta un método de agrupación. El aporte HTTP B/S/X se acreditaría solo para un subconjunto con metadatos contractuales y origen nuevo. [Artículo y licencia](https://iieta.org/journals/ijsse/paper/10.18280/ijsse.160811) |
| ECML/PKDD 2007, CSIC 2010 y WebRequests | PKDD tiene B/S/X por solicitud documentados. CSIC es normal/anómalo. WebRequests deriva en parte de ambos, a nivel URI/atributos. | Licencia del original PKDD y términos pertinentes de CSIC pendientes. ReData declara CC BY 4.0 para su depósito. | **Reserva documental.** PKDD tiene compatibilidad potencial y linaje por aclarar. CSIC es antecedente binario. WebRequests excluido como origen independiente de sus insumos. [Fase 1B](OE2_Fase_1B_Ampliacion_y_Representacion.md) |
| Lucz 30 días / Biblio-US17 | Depósitos distintos. Lucz contiene tráfico bloqueado, con S/X señalados por reglas. Biblio contiene método/URI y clases binarias de un sitio. | CC BY 4.0 y CC BY-NC-ND 4.0 respectivamente. | **Complementarios.** Lucz carece de B representativo y de referencia de etiqueta independiente acreditada. Biblio aporta B contextual, con unidad parcial. Sumarlos no acredita B/S/X en aplicaciones comparables. |
| AIT v2.x / logs de dos organizaciones de Indonesia / Universidad de Kufa | Tres orígenes distintos. AIT reúne logs de entornos experimentales. Indonesia reúne logs de dos organizaciones. Kufa declara B/S sin X. | CC BY-NC-SA 4.0, MIT declarada y CC BY 4.0, respectivamente. | **Pendientes para usos auxiliares.** Etiquetas, unidad y grupos HTTP triclase sin acreditar para AIT e Indonesia. Kufa carece de X y su unidad precisa queda pendiente. |
| Kaggle Hussain XSS / Mereani–Howe / Deep-XSS / Mokbal / DOM RSL-0013 | Familias textuales o de navegador distintas. RSL-0053/0085/0110/0419 comparten el depósito Hussain. RSL-0209/0110/0362 reutilizan Mereani–Howe. Algunos estudios combinan orígenes. | Disponibilidad declarada en parte. Versiones exactas y derechos completos pendientes. | **Solo evidencia auxiliar.** No contar texto, pagina o eventos DOM como solicitudes HTTP ni sumar repeticiones de la misma procedencia. |
| Flujos CIC-IDS / DOROTHEA UE-06 y pistas CIAM / NM-AIST / MWAD | Flujos agregados en los primeros. URI privada o evidencia parcial y orientada a SQLi en las pistas institucionales. | Fichas académicas o disponibilidad parcial según estudio. | **Flujos excluidos por unidad.** Contactos institucionales de segundo orden si documentan colecciones HTTP distintas con X. [Investigación OE1](OE2_Investigacion_Complementaria_Datasets_OE1.md) |

**Brecha frente a OE2-CAND-v0.1.** El maestro tiene 21.229 X y el 92,94 % proviene de una sola captura. El aporte que cambiaría la decisión es X por solicitud en aplicaciones y capturas nuevas, acompañado de B y S en entornos comparables. Los totales de publicaciones y los archivos de un mismo linaje no cuantifican ese aporte.

## 2. Información agregada requerida y criterios para decidir

| Comprobación | Evidencia mínima por versión y subconjunto | Decisión si falta |
|---|---|---|
| Custodia y disponibilidad | Custodio responsable, identificador/revisión, modalidad de acceso, alcance entregable y confirmación documental de que puede autorizar ese acceso. | Pendiente, sin contar cobertura. |
| Derechos y uso | Licencia o permiso escrito para el uso académico previsto, tratamiento y publicación de resultados agregados, con condiciones de derivados y de terceros cuando correspondan. | Pendiente de permiso. La licencia del artículo y el acceso a metadatos no sustituyen este requisito. |
| Contrato | Una fila por solicitud, diccionario de método, ruta, consulta, cuerpo y estados de captura. Conteos de ausentes, vacíos, no capturados y redactados, según aplique. | Si falta la unidad, excluir del análisis principal. Si falta documentación, mantener pendiente. |
| Etiquetas | Definiciones B/S/X, cómo se asigna la etiqueta a la misma solicitud, control de calidad y totales ambiguos, fuera de alcance y sin etiqueta. | Pendiente hasta acreditar la referencia. Etiqueta por escenario o alerta se declara como tal. |
| Linaje e independencia | Inventario agregado por aplicación anonimizada × captura/ventana × clase, con fuente original y sus versiones. Grupos de campaña o generador cuando existan, reutilizaciones y cruces conocidos con OE2 y entre roles. | Sin acreditar para reserva externa si el linaje queda indeterminado. |
| Suficiencia | Indicar grupos y solicitudes elegibles por clase en desarrollo y en la reserva externa. Verificar cero cruces conocidos, concentración por grupo y viabilidad de los mínimos que se preespecifiquen con la potencia y guardas del plan maestro. | Una fuente parcial puede ser auxiliar si supera los requisitos aplicables. La confirmación externa queda pendiente si no hay soporte agregado suficiente. |

La futura autorización se otorga por **subconjunto y rol**, tras superar las comprobaciones aplicables, documentar qué cobertura añade y comprobar la factibilidad conjunta. Para cinco pliegues externos internos al desarrollo hacen falta al menos cinco grupos elegibles por clase como condición necesaria, además de soporte para los pliegues internos y grupos distintos en la reserva. Fase 1C no fija un mínimo confirmatorio arbitrario ni autoriza adquisición, ingestión o entrenamiento.

## 3. Consultas académicas preparadas

**TDNET · para el autor de correspondencia, Congzhao Wen**

**Subject** · Metadata inquiry about the TDNET dataset

Dear Dr. Wen,

I am preparing a thesis on detecting SQL injection and cross-site scripting in HTTP requests. Your TDNET paper reports a combined corpus assembled from several sources. Could you share documentation indicating which subsets preserve one record per HTTP request, as opposed to isolated text or parameter values?

An aggregate table by source version, anonymized application, capture or time window, and class would help assess whether these subsets could complement our existing corpus. We would also appreciate the field dictionary and capture states, the documentation for request-level labels, the known reuse of source data across splits, and the applicable access and academic-use terms for each subset. If campaign or session groups are available, aggregate counts or a description of how they were kept together would be sufficient.

At this stage we are requesting documentation and aggregate counts only. Please omit request examples, raw records and identifying details.

Kind regards,  
Jean Jairo

**RSL-0490 · para el autor de correspondencia, Ali Kamal Taqi**

**Subject** · Metadata inquiry about the revised JSON API corpus

Dear Dr. Taqi,

I am preparing a thesis on HTTP request classification and am reviewing the grouped corpus described in your paper on risk-calibrated mitigation. Could you clarify whether the revised collection preserves any subsets of full HTTP requests, and whether those subsets retain an application and capture identifier at an anonymized or aggregate level?

We would appreciate a versioned inventory of the original sources and a summary of what was retained after deduplication, with counts by application, capture or time window, and class wherever available. A field dictionary, the label documentation, a description of how source and template groups were assigned to splits, and the academic-use terms for the underlying and derived data would also help. If a subset consists only of text or JSON content, its designation in the inventory would be sufficient.

At this stage we are requesting documentation and aggregate counts only. Please omit request examples, raw records and identifying details.

Kind regards,  
Jean Jairo

## 4. Alternativa experimental con el corpus existente

**Pregunta acotada.** ¿Conservar todo el entrenamiento elegible y ponderar clases cambia las omisiones, el recall y las falsas alarmas dentro de los contextos del corpus P4?

1. Tras autorización de la fase correspondiente, usar exclusivamente DS03 como universo de desarrollo. Crear asignaciones de desarrollo versionadas por componentes fuertes. Acreditar soporte por clase antes de fijar el número de pliegues y declarar las capturas compartidas.
2. Comparar con las mismas filas de evaluación fuera de pliegue y con R0-D/LinearSVC fijos. Contrastar el submuestreo histórico reproducido solo dentro de cada train con el train completo sin pesos. Comparar luego pesos uniformes, moderados e inversos sobre el mismo train completo y el mismo vocabulario ajustado al pliegue. DS04 y F03 v1.2 se conservan como referencias históricas.
3. Informar omisión estricta, recall por clase, falsas alarmas y Macro-F1, con contrastes pareados por componente y denominadores por procedencia y captura. Si se explora retirar un grupo dominante, exigir soporte remanente y calificar el resultado como sensibilidad. Analizar representaciones después de aislar el efecto del tratamiento.
4. La conclusión se restringe al protocolo interno. DS05, DS06 y P01–P06 quedan fuera de este diseño. Los resultados internos no habilitan una promoción confirmatoria ni una afirmación sobre SaaS inéditos.

**Estado.** Consultas redactadas y pendientes de autorización de envío. F03 v1.2 y los datasets permanecen congelados. La fase 2 queda pendiente. [Plan maestro actualizado](Plan_Maestro_Mejora_F03_v1_2.md)
