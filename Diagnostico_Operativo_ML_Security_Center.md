# D01 — Diagnóstico operativo del prototipo ML Security Center

**Versión:** 1.2 — consolidación de OE6 posterior a `7fb6514`; conserva los cortes y resultados históricos de D01/D02.
**Fecha de revisión operativa:** 5 de diciembre de 2026

**Referencias congeladas:** F03 v1.2 y T1-EXP-01

**Resultado del cierre operativo:** **PASS**, con una limitación en la suite Laravel detallada abajo.

**Alcance:** evidencia existente y comprobaciones locales benignas. No se accedió a DS05 ni DS06, no se realizaron entrenamientos, ataques, benchmark nuevo ni solicitudes a sistemas externos.

## 1. Dictamen ejecutivo

La evidencia apunta a dos cuestiones distintas que no deben confundirse:

1. **Calidad predictiva:** F03 v1.2 presenta omisiones reales, ya observadas en los seis casos exploratorios de P1 y reflejadas en los agregados internos archivados. No hay evidencia que atribuya esas discrepancias a un fallo de transporte o integración. Las limitaciones de distribución, captura, representación y referencia etiquetada hacen que el rendimiento externo siga sin acreditarse.
2. **Estado operativo actual:** Docker Desktop estaba instalado pero detenido, y los contenedores existentes estaban apagados. Tras iniciar Docker Desktop, Compose volvió a responder desde WSL y los dos servicios quedaron sanos. Se confirmó el recorrido Laravel → FastAPI con una solicitud ficticia benigna. La causa inmediata de la indisponibilidad de la revisión anterior fue operativa; no se encontró un defecto de contrato en el recorrido comprobado.

El contrato `oe4.http.v1` está definido con validaciones explícitas; la solicitud benigna en vivo, la equivalencia inferencia/API y la respuesta 422 a una versión de contrato inválida pasaron. La suite `LaboratoryTest.php` no pudo completar sus casos porque el entorno de aplicación no satisfizo la aserción previa `environment('testing')`; no se alteró la configuración para forzarla. Se mantiene F03 v1.2 congelado y T1 sin promoción. La validez externa y la revisión semántica de etiquetas siguen siendo limitaciones de evaluación, no defectos demostrados del servicio.

## 2. Evidencias históricas recuperadas

### P1: diagnóstico exploratorio de F03

El informe `docs/P1_Diagnostico_F03_v1_2.md` registra seis casos manuales: cuatro tuvieron salida benigna pese a que la referencia exploratoria del tesista era SQLi o XSS; los otros dos coincidieron con su referencia. No se publican aquí insumos individuales. P1 señala que la discrepancia apareció en inferencia nativa y en las salidas documentadas de FastAPI y del prototipo. Las copias del artefacto y su manifiesto cotejadas en esa evaluación tenían las mismas huellas, por lo que no se respalda una discrepancia entre esas copias en disco.

P1 advierte que la trazabilidad histórica por solicitud era parcial y que no se acreditó identidad exacta de todos los insumos entre la interfaz y la ejecución de referencia. Por tanto, esos seis casos son evidencia exploratoria de fallos de clasificación, no una muestra representativa ni una evaluación confirmatoria.

### Evaluación interna FI07 (métricas archivadas, sin leer datos de DS05)

Se consultaron el informe P1 y la proyección agregada `web/resources/data/dashboard-v1.json`, no los registros de DS05. El snapshot identifica `FI07_VALIDATION_20261202T010421_223227Z`, alcance de validación interna P4 y 27.207 solicitudes, con 100 % de cobertura; el registro de ejecución única figura pendiente de cotejo. La matriz agregada, filas reales y columnas predichas en orden benign/SQLi/XSS (sin abstenciones ni errores), es:

| Real \ Predicha | Benign | SQLi | XSS | Total real |
|---|---:|---:|---:|---:|
| Benign | 8.924 | 28 | 2 | 8.954 |
| SQLi | 109 | 14.948 | 12 | 15.069 |
| XSS | 3 | 0 | 3.181 | 3.184 |
| **Total predicho** | **9.036** | **14.976** | **3.195** | **27.207** |

El agregado publicado reporta Macro-F1 **99,48 %**. La omisión estricta (SQLi/XSS predichos benignos) es **112/18.253 = 0,6136 %**: 109 SQLi y 3 XSS. Las falsas alarmas benignas clasificadas como ataque son **30/8.954 = 0,3350 %**. Estas cifras miden concordancia interna con la referencia histórica de P4; no demuestran generalización a aplicaciones o capturas externas ni independencia completa entre train y evaluación.

### MVP.05.04: operación/rendimiento histórico

`docs/mvp05-04.md` documenta PASS histórico C01 con F03, bundle 1.2: **40/40 ventanas, 326.960 solicitudes y 0 errores**. E1 mide FastAPI directo y E2 el recorrido Laravel. En concurrencia 1: E1 379,24 solicitudes/s, p50 2,43 ms y p95 3,65 ms; E2 107,93 solicitudes/s, p50 8,77 ms y p95 13,77 ms. La evidencia corresponde a su sesión y entorno de diciembre de 2026; no equivale a disponibilidad actual ni a precisión predictiva. No se repitió el benchmark.

El paquete `reports/mvp05/MVP0504_Evidencias_Completas.tar.gz` está presente en el repositorio y su huella histórica está registrada en la documentación. En este diagnóstico se reutilizó el informe consolidado, sin ejecutar el benchmark ni extraer y divulgar solicitudes individuales del paquete.

## 3. Versiones, arquitectura y contratos

- **Modelo de referencia:** candidato F03, bundle 1.2, modelo M02; manifiesto con contrato `oe4.http.v1`. Las huellas documentadas para `model.joblib` y `manifest.json` son, respectivamente, `9cd217efc969c059f326d03634ab52432f7fe7ce81aff419115e018983ff243f` y `cb5cec214286628ea0323acba2f8cda0d34c93a77a52f968af12120e1b0afa20`.
- **Representación:** P1 identifica R0-D, texto de ruta, consulta y cuerpo, trigramas de caracteres; el método se captura por contrato pero no forma parte de los atributos R0-D. Los límites documentados son 8.192 caracteres por campo y hasta 10.000 atributos de vocabulario por bloque textual. Clasificador M02 basado en LinearSVC.
- **Captura:** la interfaz Laravel forma un sobre JSON con `contract_version` y `predictors` (method/path/query/body); cada predictor distingue estado de captura (`present`, `empty`, `absent`, `not_captured`, `redacted`) y `raw`.
- **Validación/procesamiento:** FastAPI (`inference/app/main.py`) comprueba disponibilidad del bundle, tipo de contenido, tamaño del mensaje y sobre; `src/validation.py` valida versión exacta, campos, estados, nulabilidad, UTF-8 y límites en bytes. Un contrato incompatible devuelve 422; tipo de contenido distinto, 415; mensaje demasiado grande, 413. Luego transforma la observación, clasifica y devuelve clase, identidad y tiempos.
- **Transporte web:** Laravel envía el cuerpo JSON a `/api/v1/classify`; traduce errores de contrato/tamaño/tipo, fallos upstream, respuesta inválida y desconexión en estados diferenciados. Cuando el motor está desconectado, expone 503. No se registran payloads individuales como parte del resumen público documentado.
- **Resultados comparativos:** T1 en Fase 3A es una condición experimental interna de DS03, no una versión del bundle operativo ni sustituto de F03. v1.2 sigue congelado como referencia. No se localizó en el material Markdown consultado un artefacto independiente identificado con el nombre exacto `T1-EXP-01`; por ello no se le atribuyen métricas adicionales a las de T1 documentadas en Fase 3A.

## 4. Comprobaciones locales realizadas

| Comprobación | Resultado | Interpretación |
|---|---|---|
| Comprobaciones iniciales antes de iniciar Docker Desktop | `docker compose ps` falló al conectar con `dockerDesktopLinuxEngine`; los GET a `127.0.0.1:8080/up` y `127.0.0.1:8000/ready` no conectaron (HTTP 000). | Estado previo a la recuperación: Desktop y los servicios estaban detenidos. |
| Docker Desktop / WSL | Docker Desktop instalado e iniciado. Contexto `desktop-linux`; `docker compose ps` respondió desde WSL después del arranque. | Integración operativa en esta sesión. Al principio la app estaba detenida; no se editaron ajustes de Docker ni de servicios. |
| Recuperación de contenedores | `docker compose up -d --no-build`; ambos contenedores existentes pasaron a `Up (healthy)`. | Se usó la configuración vigente y las imágenes existentes, sin construir. |
| Laravel desde host y FastAPI desde su entorno | `GET /up` HTTP 200; `GET /ready` dentro de `inference` HTTP 200. `web` consultó `http://inference:8000/ready`, HTTP 200. `GET /laboratorio/estado` HTTP 200. | Salud comprobada en el entorno publicado y en la red interna de Compose. |
| Clasificación Laravel → FastAPI | Solicitud ficticia ordinaria: GET, `/productos`, Query y Body ausentes; Laravel devolvió HTTP 200, `benign`, F03, bundle 1.2 y contrato `oe4.http.v1`. | Recorrido completo confirmado con valores ficticios, sin divulgar token de sesión ni contenido sensible. |
| Equivalencia inferencia/API | Tres ejemplos ordinarios ficticios con rutas `/productos`, `/categorias` y `/catalogo`: todos HTTP 200 y coincidencia de clase entre inferencia nativa y API. | PASS. No constituye benchmark ni evaluación predictiva. |
| Validación del contrato | Solicitud ficticia con versión de contrato inválida devolvió 422. | PASS para la regla comprobada. |
| Suite Laravel focalizada | `php artisan test --compact tests/Feature/LaboratoryTest.php`: 10 casos fallaron durante `setUp`, todos en la aserción de que el entorno sea `testing`. | No llegó a ejecutar las aserciones funcionales. Se conserva como limitación del entorno de pruebas; no se limpió caché ni se cambió configuración. |
| Clasificación directa y pruebas adicionales | No se ejecutaron casos de ataque, entrenamientos, benchmarks ni solicitudes externas. | Alcance restringido al contrato y ejemplos benignos solicitados. |
| Benchmark de rendimiento | No repetido. | Se conserva únicamente MVP.05.04 histórico. |

La comprobación HTTP ordinaria quedó **aprobada** mediante el recorrido local Laravel → FastAPI. La suite automatizada de Laravel queda pendiente por su fallo de inicialización de entorno, no por un fallo del recorrido probado.

## 5. Hipótesis contrastadas

| Hipótesis / posible deficiencia | Estado | Evidencia y límite |
|---|---|---|
| H1 — Errores de captura o pérdida de campos | **Inconclusa como causa de los casos P1.** | El contrato distingue ausente/vacío/no capturado y valida forma/valores. P1 documenta incertidumbre de trazabilidad exacta entre insumos manuales e interfaz. No hay trazas completas para atribuir los cuatro errores a captura. |
| H2 — Error de validación HTTP | **No respaldada en las comprobaciones acreditadas; no queda descartada para toda entrada posible.** | El contrato válido pasó por Laravel y FastAPI con respuesta HTTP 200; una versión de contrato inválida recibió 422. La suite Laravel no llegó a sus aserciones por inicialización fuera de `testing`, por lo que queda cobertura automatizada pendiente. Nada atribuye los casos P1 a validación. |
| H3 — Error de procesamiento/transporte/integración | **Descartada como causa en el recorrido benigno verificado; inconclusa para los casos P1 por trazas incompletas.** | La petición Laravel → FastAPI devolvió HTTP 200 y metadatos consistentes; tres casos coincidieron entre inferencia nativa y API. P1 también registró salidas concordantes e identidad de bundle entre copias históricas. La indisponibilidad inicial se explicó por Docker Desktop detenido y contenedores apagados, y se recuperó. No se demuestra por ello ausencia de defectos para todo payload o condición. |
| H4 — Error de clasificación del modelo | **Respaldada.** | P1 documenta cuatro omisiones exploratorias; FI07 agrega 112 omisiones estrictas de 18.253 ataques etiquetados. La causa individual no está determinada. |
| H5 — Cambio de distribución/contexto | **Respaldada como limitación de cobertura; inconclusa como causa de las omisiones concretas.** | P1/OE2 documentan concentración de XSS en una captura y conservación parcial de familias/componentes SQLi tras submuestreo. El control solo-ruta muestra señal contextual en el corpus, pero no estima cuánto causó los errores manuales ni permite atribuir los fallos individuales. |
| H6 — Etiquetas incorrectas | **Inconclusa.** | El mapeo documental es consistente, pero OE2/3B reporta 0 % de revisión semántica independiente acreditada. No puede establecerse tasa de etiquetas erróneas ni validar cada discrepancia exploratoria de forma independiente. |
| H7 — Fuga/sobreajuste en la evaluación | **Inconclusa como causa de errores; limitación del alcance respaldada.** | P1 señala dependencias débiles de captura/ruta en P4 que restringen la interpretación externa. No demuestra que hayan causado los fallos observados. |
| H8 — Desbalanceo como corrección suficiente | **Descartada para T2/T3 bajo el criterio preespecificado de Fase 3A; inconclusa como estrategia general o explicación de los fallos de F03.** | T2/T3 no alcanzaron el criterio principal frente a T1; T1 permanece comparador interno. El experimento no prueba todas las estrategias de balanceo ni resuelve validez externa o errores individuales. |

## 6. Contraste con T1, T2 y OE2

OE2 Fase 3A informa cinco pliegues agrupados por componente fuerte y **126.969 observaciones fuera de pliegue por condición**, con 100 % de cobertura. Matrices (filas reales/columnas predichas, orden benign/SQLi/XSS):

| Condición | Matriz | Omisiones / 85.183 | Falsas alarmas / 41.786 | Macro-F1 |
|---|---|---:|---:|---:|
| T0 | `[[41706,73,7],[235,70070,17],[28,3,14830]]` | 263 | 80 | 99,7240 % |
| T1 | `[[41680,101,5],[188,70125,9],[29,7,14825]]` | 217 | 106 | 99,7429 % |
| T2 | `[[41688,93,5],[195,70115,12],[28,6,14827]]` | 223 | 98 | 99,7423 % |
| T3 | `[[41690,90,6],[202,70108,12],[27,6,14828]]` | 229 | 96 | 99,7398 % |

La ponderación T1 frente a T0 redujo omisiones en 46, con aumento de 26 falsas alarmas (comparación descriptiva). T2/T3 no alcanzaron la regla preespecificada de mejora principal frente a T1; sus diferencias pareadas tampoco aportaron evidencia suficiente para promoverlos. Los resultados están condicionados al desarrollo P4 y no resuelven los errores individuales ni la validez externa.

OE2 concluye que la evidencia actual sirve para comparaciones internas, pero no para estimar generalización a aplicaciones SaaS inéditas. El 92,94 % del XSS del corpus procede de una captura; WAMM tiene genealogía de generación no resuelta. Fase 3B registra etiquetas heredadas y ausencia de revisión semántica independiente acreditada. Esto obliga a interpretar las métricas frente a sus etiquetas y grupos, no como medida incuestionable de calidad en despliegue.

La evidencia de MVP.05 y cierres MVP.06–08 acredita recorridos y pruebas previos. Fase 3E había documentado Docker no disponible en su corte. En este cierre se encontró Docker Desktop detenido y contenedores apagados; iniciar la aplicación y levantar los servicios con la configuración vigente restableció salud y clasificación benigna. La suite Laravel focalizada sigue condicionada por su aserción del entorno `testing`.

## 7. Defectos acreditados y limitaciones pendientes

### Acreditados

- F03 v1.2 comete omisiones: evidencia exploratoria P1 y omisiones agregadas en FI07.
- La evaluación FI07 es interna P4; su registro de ejecución única estaba señalado como pendiente de cotejo.
- La representación/dataset presenta concentración y dependencia contextual documentadas, que limitan generalización externa.
- No está acreditada revisión semántica independiente de etiquetas.
- La indisponibilidad inicial de Docker Desktop/servicios fue observada y recuperada; no queda acreditada como fallo persistente del código.

### No acreditados como defectos

- Un fallo del formato o de las reglas del contrato HTTP.
- Pérdida o alteración de campos como causa de los fallos P1.
- Un error de serialización, procesamiento o transporte que explique las predicciones erróneas; el recorrido benigno comprobado pasó.
- Diferencia de modelo entre las copias cotejadas históricamente.
- Fallo de rendimiento en MVP.05.04: el resultado archivado fue PASS; no caracteriza el presente.

### Pendientes

- Resolver por qué la suite Laravel focalizada no recibe el entorno `testing` esperado, sin modificar la configuración operativa, y repetir solo esa suite en un entorno de pruebas apropiado.
- Resolver el cotejo documental del registro FI07 y el vínculo/alcance exacto de T1-EXP-01.
- Acreditar evaluación independiente y externa con grupos/capturas trazables antes de afirmar generalización.
- Realizar revisión semántica independiente de etiquetas conforme al instrumento OE2, con autorizaciones y alcance propios.

## 8. Recomendación de continuidad

La verificación operativa local se considera **cerrada con PASS** para disponibilidad, contrato básico, equivalencia nativa/API e integración Laravel → FastAPI con datos ficticios benignos. Mantener pendiente la causa de inicialización de `LaboratoryTest.php` para completar esa evidencia automatizada. No repetir benchmarks.

Mantener F03 v1.2 y sus artefactos congelados durante esa verificación. Mantener T1 como comparador experimental, sin promoción. Las mejoras de clasificación requieren una decisión metodológica separada y evidencia de transferencia apropiada; las conclusiones de OE2 no respaldan presentar las métricas internas como garantía de generalización.

## Fuentes locales principales

- `docs/P1_Diagnostico_F03_v1_2.md`
- `docs/mvp05-04.md`
- `docs/OE2_Fase_3A_Resultados_Desbalanceo_DS03.md`
- `docs/OE2_Fase_3B_Calidad_Documental.md`
- `docs/OE2_Fase_3E_Cierre_Diagnostico_Verificacion_Operativa.md`
- `docs/OE2_Fase_1_Factibilidad_Representatividad.md`
- `web/resources/data/dashboard-v1.json` (solo agregados)
- `inference/app/main.py`, `inference/src/contracts.py`, `inference/src/validation.py`
- `inference/tests/test_service.py` y Laravel `InferenceService`/`LaboratoryController`

## 9. Cierre consolidado de OE6 · solo evidencia versionada

**Corte documental:** `feature/oe6-gateway`, `7fb6514`; Plan Maestro OE6 v1.15. Esta adenda conserva el corte histórico de las secciones previas y determina qué puede concluirse a partir de la evidencia OE6 acumulada. No modifica el snapshot FI07, modelo, manifiesto, dataset ni informes de ejecución.

### Evaluaciones y alcance

| Línea de evidencia | Resultado conservado | Alcance/estado final |
|---|---|---|
| FI07 / DS05 | 27.207; Macro-F1 99,48 %; 112 omisiones de 18.253 ataques y 30 falsas alarmas de 8.954 benignas, frente a etiquetas históricas | Validación interna P4, no externa. El agregado está cotejado con fuentes publicadas; no es revisión semántica independiente |
| Lock de ejecución única FI07 | `experiment_id=FI07_VALIDATION_20261202T010421_223227Z`; `execution_lock.value=null` en snapshot | **Pendiente no verificable**: D01/P1 cita hash de `evaluation.json`, pero el artefacto individual no está entre los informes locales disponibles; no se infiere ID/lock del experimento |
| Banco benigno Fermenta | 34/34 benignas concordantes, cero falsas alarmas/errores observados | Descriptivo sobre proyecciones finitas, una aplicación y contextos dependientes |
| Banco benigno Inmobiliaria | 14/14 benignas concordantes, cero falsas alarmas/errores observados | Descriptivo de otro banco finito; referencias por diseño y ramas HTTP corroboradas, no mensajes POST completos/replayables |
| OE6.03 integrado | 2 aplicaciones ficticias, 5 eventos, segregación/revocación y recorrido real colector→Redis→worker→F03→SQLite | Acreditación nominal de esa sesión; no se repitió aquí ni demuestra degradación/fidelidad integral |
| E3/E4 | 12 bloques; 120 suites medidas + 24 calentamientos; Δp95 media +1,8856 ms (+1,9606 %) | Campaña local completada. Aceptación estadística del coste de latencia **inconclusa**; representa proxy-only, no E5 |
| Robustez OE6.02 | 22 pruebas de componentes; tres defectos reproducidos/corregidos | Dobles y SQLite temporal; siguen ventanas Redis/SQLite y degradación empresarial integrada sin acreditar |
| E5 y validación triclase externa | Sin campaña E5 ni reserva externa elegible acreditada | **No ejecutados/no acreditados** |

Los denominadores pertenecen a bancos/objetivos diferentes y no se suman. Las métricas de FI07 miden concordancia con etiquetas históricas; la etiqueta semántica independiente y la generalización externa siguen sin acreditarse. Ningún banco benigno estima recall SQLi/XSS o Macro-F1 triclase externo.

### Dictamen técnico-científico

El prototipo local integra una interfaz Laravel, inferencia FastAPI con F03 v1.2 congelado y un circuito experimental separado de Gateway/colector/Redis/worker/SQLite. La integración OE6.03 acredita administración/segregación nominal; la portabilidad con Inmobiliaria es funcional y acotada; la campaña E3/E4 estima descriptivamente el proxy local, con criterio estadístico de latencia inconcluso. El Gateway observacional actual usa allowlist limitada a GET/HEAD, `/` y `/products`, excluye cuerpos y no cubre de manera integral Livewire, POS o pedidos.

La suite determinista OE6.02 corrige duplicación de inferencia/conteo y atomicidad de terminal/contador en SQLite. No resuelve entrega exactamente una vez: Redis BLPOP y SQLite no comparten transacción; una interrupción entre dequeue y claim puede dejar una fila `queued` sin payload recuperable. Persistencia inicial/admisión también abarcan operaciones separadas. Tampoco hay evidencia de fail-open empresarial bajo fallos integrados reales.

**Cierre alcanzable:** cierre documental/técnico del prototipo en el alcance implementado, con **OE6.02 parcial y abierto**. OE6.03 está acreditado dentro del recorrido local; E3/E4 están completados con aceptación estadística inconclusa; E5 no se ejecutó; validación externa triclase no acreditada. No hay base para afirmar monitorización transparente integral ni generalización predictiva. Si los objetivos aprobados exigen E5 o desempeño externo, esos objetivos permanecen no satisfechos hasta decisión explícita del tesista y validación metodológica del asesor; no se redefinen por esta adenda.

### Fuentes vigentes

- [Plan Maestro OE6 v1.15](docs/Plan_Maestro_OE6.md), especialmente secciones 31–33.
- [Protocolo QA Fermenta v1.6](docs/OE6_Fermenta_QA_Protocolo.md).
- [OE2 Fase 1](docs/OE2_Fase_1_Factibilidad_Representatividad.md), [Fase 1C](docs/OE2_Fase_1C_Consolidacion_y_Factibilidad.md) y [D02 semántica de etiquetas](docs/D02_Factibilidad_Validacion_Semantica_Etiquetas.md).
- [Evidencia agregada de robustez](reports/oe6/oe602_robustez_componentes.json).
