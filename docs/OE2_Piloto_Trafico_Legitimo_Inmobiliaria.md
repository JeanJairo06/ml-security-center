# OE2 — Piloto ampliado de tráfico legítimo local

**Versión:** 1.3 — ejecución E2E aislada y cierre de disponibilidad multidominio (5 de diciembre de 2026)

**Fecha:** 5 de diciembre de 2026

**Resultado:** **BLOQUEADO para completar la ampliación multidominio.** El piloto previo de `inmobiliaria` conserva su resultado **PASS limitado a factibilidad local; inconcluso para generalización**. Fermenta aportó cuatro operaciones HTTP aceptadas; DonAndresApp no pudo iniciarse localmente.

**Responsabilidad:** el tesista conserva las decisiones de investigación; el asesor es validador metodológico. La validación/firma del asesor no se obtuvo en esta ejecución y queda pendiente.

**Referencia de inferencia:** F03 v1.2, sin modificación.

## 1. Dictamen ejecutivo

Se obtuvo una muestra piloto de **10 solicitudes HTTP funcionales ordinarias** de la aplicación local `inmobiliaria`, recorriendo inicio de sesión de prueba, navegación, búsqueda, consulta de agenda y un flujo público de captación completado con los datos ficticios del fixture E2E existente. Cada solicitud se clasificó con F03 v1.2. Las diez salidas fueron benignas (**0/10 falsas alarmas**).

El piloto acredita que es posible capturar y evaluar operaciones legítimas de una aplicación propia en un entorno local aislado. Su tamaño (una solicitud por operación, una aplicación y un único fixture E2E) no estima una tasa poblacional ni demuestra cobertura de otras aplicaciones. Las observaciones no se incorporaron al corpus oficial.

## 2. Aplicaciones consideradas

| Aplicación local | Estado/evidencia documental | Decisión para este piloto |
|---|---|---|
| `inmobiliaria` | Repositorio local, commit `8c02e56`; dispone de settings E2E y comandos/flujo de captación con datos declarados ficticios para regresión. | **Seleccionada.** Ejecución solo en loopback y contra base PostgreSQL temporal aislada. |
| `Fermenta` | Repositorio local (`fb7e385`). PHPUnit configura SQLite `:memory:` y `DomainTestHelpers` genera fixtures de prueba; el seeder habitual de usuarios declara incluir datos reales. | Se creó una SQLite temporal nueva, se aplicaron migraciones y se insertaron solo una empresa, cuenta, permisos y producto ficticios a partir de los helpers existentes. Se sirvió solo en loopback; no se usó Compose/MySQL ni se leyó `.env`. Cuatro operaciones aceptadas; una búsqueda POS fue rechazada por CSRF del cliente de captura. |
| `DonAndresApp` | Repositorio local (`b5d3135`). PHPUnit configura SQLite `:memory:` y `DomainTestHelpers` crea algunos datos ficticios; `DatabaseSeeder` llama a un seeder que declara incluir datos reales. No hay `vendor/autoload.php` local ni imagen `donandres-php-dev` disponible. | **No ejecutada.** No fue posible iniciar el runtime HTTP con el estado local disponible. No se ejecutó `DatabaseSeeder`, no se construyó/instaló el runtime, no se accedió a MySQL ni se leyó/usó `.env`. |
| `PLATAFORMABIENESTAR` | README/paquete identifican un starter Angular y mock-server. | Excluida como plantilla con datos simulados, no como una aplicación funcional objetivo para esta muestra. |
| ML Security Center | Servicio propio disponible localmente, pero su Laboratorio es una interfaz de clasificación y sus ejemplos anteriores son sintéticos. | No usado como aplicación objetivo para evitar confundir fixtures del evaluador con operaciones de dominio. |

### Aislamiento y autorización

Se eligió el fixture E2E existente de `inmobiliaria`, no una aplicación creada para aumentar el volumen. La instancia se sirvió únicamente en `127.0.0.1:8001`, con Django en configuración E2E, Sentry deshabilitado y una base Compose nueva bajo el proyecto aislado `oe2-legitimate-pilot`. El único envío público usó datos ficticios del propio fixture. No se consultó una base de datos existente ni se hicieron solicitudes a servicios externos.

Al finalizar el piloto previo de `inmobiliaria`, se detuvo el servidor local y se eliminó el contenedor, red y volumen temporal. Para Fermenta se usó una base SQLite nueva y efímera, un almacenamiento temporal bajo `/tmp` y un servidor en loopback; al finalizar se detuvo y eliminaron DB, fixtures, sesiones y vistas compiladas temporales. No se modificaron archivos de Fermenta; se preservó su árbol con cambios locales preexistentes. DonAndresApp no se inició ni modificó. No se conservaron cuerpos, cookies, tokens, credenciales ni capturas individuales.

## 3. E08 y selección de operaciones

Se consultó la evidencia documental E08 (`git show 791e106:docs/E08_Comparacion_F03_T1_EXP_01.md`) y su resumen en `Plan_Maestro_T2.md`. E08 ejercitó **128 solicitudes sintéticas benignas por modelo** a través del punto de inferencia, con 0/128 falsas alarmas por modelo y 0 desacuerdos. Su evaluación predictiva independiente triclase se declaró inconclusa. No se usaron ni se abrieron sus solicitudes individuales.

Este piloto no reprodujo el benchmark ni reutilizó intencionalmente sus fixtures: los diez eventos proceden de operaciones HTTP de la aplicación local, incluyendo sesión E2E, consultas de interfaz y acceso/envío de un formulario ficticio. No se hizo cotejo fila a fila con E08; por ello no se afirma independencia por identidad exacta de cada estímulo. La diferencia de procedimiento y de población sí está documentada.

| Aplicación | Operación funcional (ID de trazabilidad) | Método | Solicitudes | Respuesta |
|---|---|---|---:|---:|
| `inmobiliaria` | Formulario de acceso (`auth.login.form`) | GET | 1 | 200 |
| `inmobiliaria` | Autenticación E2E (`auth.login.submit`) | POST | 1 | 302 |
| `inmobiliaria` | Vista principal (`workspace.home`) | GET | 1 | 200 |
| `inmobiliaria` | Búsqueda de proyectos (`projects.search`) | GET | 1 | 200 |
| `inmobiliaria` | Consulta de día de agenda (`agenda.day`) | GET | 1 | 200 |
| `inmobiliaria` | Apertura de formulario público (`public.form.open`) | GET | 1 | 200 |
| `inmobiliaria` | Envío de formulario ficticio (`public.form.submit`) | POST | 1 | 302 |
| `inmobiliaria` | Página de confirmación (`public.form.confirmation`) | GET | 1 | 200 |
| `inmobiliaria` | Política informativa (`public.privacy.policy`) | GET | 1 | 200 |
| `inmobiliaria` | Búsqueda de prospectos ficticios (`prospects.search`) | GET | 1 | 200 |
| **Total** | **10 operaciones HTTP** | **8 GET, 2 POST** | **10** | **8×200; 2×302** |

Todos los eventos completaron sus operaciones normalmente: ocho respuestas 200 y dos redirecciones 302 esperadas de formularios.

Estas diez operaciones son la muestra ya acreditada de la versión 1.0. **No se repitieron ni se incluyeron en una campaña nueva.**

## 4. Identidad de F03 y clasificación

El manifiesto/API identificó candidato **F03**, modelo **M02**, bundle **1.2**, contrato `oe4.http.v1`, 23.136 características. SHA-256 verificados tanto en el montaje de inferencia como en el árbol local:

| Artefacto | SHA-256 |
|---|---|
| `model.joblib` | `9cd217efc969c059f326d03634ab52432f7fe7ce81aff419115e018983ff243f` |
| `manifest.json` | `cb5cec214286628ea0323acba2f8cda0d34c93a77a52f968af12120e1b0afa20` |

Las diez representaciones válidas se enviaron al endpoint local de inferencia y se cotejaron con `infer_http_json` usando el bundle cargado. Hubo paridad nativa/API en **10/10**. Las diez salidas fueron `benign`; las falsas alarmas definidas como una salida no benigna sobre una operación esperada legítima fueron **0/10 (0 % observado)**.

Este cero observado es descriptivo del fixture; con diez observaciones no permite estimar de forma precisa la tasa de falsas alarmas de la aplicación ni de una población más amplia.

## 5. Cobertura agregada y contraste histórico

Los estados del piloto se derivaron del HTTP efectivamente enviado. `MIME` se refiere al `Content-Type` **de solicitud declarado**; no se infiere MIME cuando no hubo cuerpo. `Path` estaba presente en las diez solicitudes y era utilizable por el adaptador.

| Indicador | Piloto `inmobiliaria` (n=10) | DS03 benign (n=41.786) | DS04 benign (n=29.722) | FD01 (n=1.040.242) |
|---|---:|---:|---:|---:|
| Method presente | 10/10 (100 %) | 41.786 (100 %) | 29.722 (100 %) | 1.040.242 (100 %) |
| GET | 8 (80 %) | 38.905 (93,11 %) | 27.679 (93,13 %) | 741.100 (71,24 %) |
| POST | 2 (20 %) | 2.512 (6,01 %) | 1.777 (5,98 %) | 295.304 (28,39 %) |
| Otros métodos | 0 | OPTIONS 128, TRACE 241 | OPTIONS 91, TRACE 175 | PUT 2.014, HEAD 1.311, DELETE 457, PATCH 56 |
| Path presente/utilizable | 10/10 | Requerido por el adaptador; sin tasa independiente publicada en el agregado consultado | Requerido por el adaptador; sin tasa independiente publicada en el agregado consultado | 1.040.188 (99,99 %) |
| Query presente | 4 (40 %) | 10.541 (25,23 %) | 7.550 (25,40 %) | 561.181 (53,95 %) |
| Query ausente | 6 (60 %) | 30.372 (72,68 %) | 21.543 (72,48 %) | 471.961 |
| Query vacía / redactada o indeterminada | 0 | 8 vacías; 865 redactadas | 6 vacías; 623 redactadas | 7.046 vacías; 54 indeterminadas |
| Body presente | 2 (20 %) | 1.023 (2,45 %) | 728 (2,45 %) | 240.554 (23,12 %) |
| Body ausente/vacío u otro estado sin valor | 8 ausentes; 0 vacíos/no capturados/redactados | 39.439 vacíos; 548 no capturados; 776 redactados | 28.062 vacíos; 383 no capturados; 549 redactados | 799.688 vacíos en `data`; el formato no distingue de modo equivalente ausencia, no captura y redacción |

### MIME declarado de solicitud

| Categoría MIME | Piloto (n=10) | FD01 (n=1.040.242) |
|---|---:|---:|
| Sin `Content-Type` declarado | 8 (80 %), todos sin cuerpo | 738.865 (71,03 %) |
| `application/x-www-form-urlencoded` | 2 (20 %), ambos POST con cuerpo | 46.382 (4,46 %) |
| JSON | 0 | 133.512 (12,83 %) |
| Texto | 0 | 109.262 (10,50 %) |
| Multipart | 0 | 5.162 (0,50 %) |
| XML / octet-stream / medios / otro | 0 | 7.059 combinados (0,68 %) |

Los agregados consultados de DS03/DS04 no publican un perfil MIME de solicitud comparable; no se interpreta esa falta como MIME ausente. MIME se reporta como descriptor de cobertura y no como un atributo de entrada independiente del contrato F03, que proyecta method, path, query y body.

### Lectura comparativa

- El piloto cubrió GET y POST, pero no los otros métodos presentes en DS03/DS04/FD01. Su 80 % GET está entre la proporción DS03/DS04 (≈93 %) y FD01 (71,24 %); la diferencia es descriptiva y el piloto tiene solo diez eventos.
- La presencia de Query (40 %) superó DS03/DS04 (25,23–25,40 %) y fue menor que FD01 (53,95 %). El piloto no incluyó estados vacío, redactado ni indeterminado.
- La presencia de Body (20 %) quedó entre los corpus históricos benignos de desarrollo (2,45 %) y FD01 (23,12 %). En el piloto ambos cuerpos fueron formularios URL; no hubo JSON ni multipart.
- Path fue usable en todos los eventos. La comparación porcentual con DS03/DS04 no es directa porque su documentación lo registra como requerido por el adaptador, no como un indicador de captura con denominador propio.
- Los porcentajes históricos son agregados de poblaciones distintas: DS03/DS04 son benignos del corpus de desarrollo y FD01 es una referencia agregada externa ya evaluada documentalmente. Ninguno es una muestra pareada con este piloto.

## 6. Limitaciones

1. **Tamaño y alcance:** diez solicitudes de una aplicación, una por operación identificada. No hay repetición por usuarios, sesiones, versiones ni aplicaciones; no se estima una distribución poblacional.
2. **Fixture:** la base y los datos fueron E2E ficticios; las operaciones representan flujos funcionales de esa aplicación, no uso real ni telemetría de producción.
3. **Captura:** un cliente HTTP local ejecutó las operaciones y conservó en memoria solo lo necesario para proyectar el contrato; no se midieron recursos estáticos del navegador ni se guardaron solicitudes individuales.
4. **Cobertura MIME:** solo hubo formularios URL codificados y GET sin MIME declarado. No se cubrieron cuerpos JSON, multipart, cargas ni otras operaciones ordinarias que pudieran existir en la aplicación.
5. **Etiquetado:** la etiqueta esperada `benign` proviene de la naturaleza controlada de la operación ficticia y su fixture, no de una revisión externa independiente de especialistas.
6. **Comparación:** los denominadores/estados de los corpus no son todos equivalentes; MIME comparable está disponible solo para FD01. No se accedió a registros ni particiones congeladas.
7. **Asesoría metodológica:** D02 y D03 asignan al tesista las decisiones investigativas y al asesor la validación metodológica. En este piloto no se registró una firma/validación del asesor; no se le atribuye un dictamen.

## 7. Recomendación de continuidad

El piloto es útil para verificar el procedimiento de captura local, la trazabilidad por aplicación/operación y la compatibilidad funcional de F03 v1.2 con este conjunto acotado de flujos legítimos. **No** es suficiente para afirmar una tasa de falsas alarmas aplicable a otras aplicaciones ni para representar una población diversa.

Se recomienda que el tesista decida si prepara, en coordinación con cada custodio, un runner HTTP E2E separado con SQLite temporal y únicamente fábricas/fixtures ficticios, sin usar los seeders operativos. El asesor valida el método antes de la siguiente ejecución. No se deben iniciar los stacks MySQL existentes ni usar los seeders habituales mientras incluyan datos reales. La ampliación priorizaría operaciones previamente acordadas: (1) autenticación de una cuenta sintética, sin usar cuentas nominales; (2) consulta/búsqueda de catálogo con un término ficticio; (3) búsqueda de producto en el POS sin confirmar venta, pago, caja o ajuste de inventario; y (4) si una función JSON existente puede ejercitarse con un token sintético sin enviar nada a terceros, una sola operación JSON de registro/consulta. La campaña posterior debe capturar el método, Path, Query, Body y MIME efectivamente emitidos y no asumir MIME o formato JSON por el nombre de la función.

Las observaciones previas de `inmobiliaria` permanecen fuera del corpus oficial y no justifican modificar F03, T1, T2 ni datasets.

## 8. Evaluación de disponibilidad multidominio

| Aplicación | Entorno aislado disponible | ¿Se ejecutaron solicitudes nuevas? | Resultado / impedimento |
|---|---|---:|---|
| `inmobiliaria` | El fixture E2E de la versión 1.0 usó un proyecto Compose y volumen efímeros, que fueron eliminados al terminar. | 0 en esta ampliación | Se reutilizan solo los agregados documentados: 10 solicitudes previas, 0 falsas alarmas. No se repitieron. |
| `Fermenta` | SQLite temporal, migraciones y fixtures ficticios creados con helpers; ninguna base operativa conectada. | 7 solicitudes representadas a F03: 5 respuestas 200, 2 respuestas 419; 4 operaciones aceptadas en la ejecución corregida, 3 preflight/rechazo excluidos del denominador operativo. | F03: 7/7 salidas benignas y paridad endpoint/nativa 7/7. Falsas alarmas observadas: **0/4** operaciones aceptadas. La búsqueda POS no completó por CSRF del cliente. |
| `DonAndresApp` | PHPUnit documenta SQLite `:memory:` y helpers, pero no hay `vendor` local ni imagen de runtime disponible. | 0 | Sin runtime, no se ejecutaron solicitudes ni se clasificó tráfico. No se instalaron dependencias ni se construyó imagen. |

### Plan de operaciones definido antes de una futura ejecución

El plan fijado antes del envío seleccionó una sola vez cada operación siguiente. Los resultados observados se indican en la última columna; no se repitió ninguna operación para completar conteos.

| Aplicación | Operación funcional | Método / formato observado | Resultado |
|---|---|---|---|
| Fermenta | Formulario de acceso | GET, HTML | HTTP 200 |
| Fermenta | Inicio de sesión con cuenta ficticia | POST `/livewire/update`, JSON | Un preflight recibió 419 por selección incorrecta del encabezado CSRF; una única petición corregida recibió HTTP 200 y redirección Livewire. El preflight se excluye de los denominadores. |
| Fermenta | Búsqueda de catálogo con término ficticio | GET con Query | HTTP 200 |
| Fermenta | Apertura del POS | GET, HTML | HTTP 200 |
| Fermenta | Búsqueda de producto ficticio en POS | POST `/livewire/update`, JSON | HTTP 419: la captura reutilizó un XSRF anterior a la regeneración de sesión del login. No se reintentó; no hubo confirmación de venta ni modificación de inventario. |
| DonAndresApp | Login, consulta de catálogo/POS y búsqueda con JSON | No ejecutado | Runtime bloqueado: falta `vendor` e imagen local de la aplicación. |

El primer preflight de login generó una página GET y un POST 419. El flujo de ejecución fijado volvió a pedir la página de login y completó el POST tras ajustar el encabezado; el GET duplicado y el POST de preflight se mantienen documentados pero se excluyen como repeticiones de preparación. Para evitar volumen artificial, no se repitió la búsqueda POS tras el 419.

#### Cobertura HTTP observada en Fermenta

| Denominador | Method | Path presente | Query presente / ausente | Body presente / ausente | MIME de solicitud | Estado HTTP |
|---|---|---:|---:|---:|---|---|
| 7 descriptores capturados, incluidos preflight/rechazos | GET 4 / POST 3 | 7/7 | 1 / 6 | 3 / 4 | JSON 3; no declarado 4 | 200: 5; 419: 2 |
| 4 operaciones únicas aceptadas, muestra analítica | GET 3 / POST 1 | 4/4 | 1 / 3 | 1 / 3 | JSON 1; no declarado 3 | 200: 4 |

La solicitud Query fue la búsqueda de catálogo; el único Body de la muestra analítica fue el JSON de autenticación Livewire. Los tres descriptores excluidos fueron la repetición de preparación de la página de acceso y los dos POST rechazados por CSRF. No se contaron para el perfil de operaciones válidas ni para la tasa de falsas alarmas.

El uso de PHPUnit con SQLite `:memory:` y factories muestra capacidad de **pruebas de componentes**, no evidencia de un entorno E2E HTTP listo. Fermenta permitió una base aislada con fixtures ficticios; la autenticación se completó y el catálogo/POS cargaron, pero la búsqueda POS quedó rechazada por CSRF del cliente de captura y no se reintentó. Las siete solicitudes capturadas de Fermenta se clasificaron como `benign` y tuvieron paridad endpoint/nativa; la cobertura y el estimador descriptivo de falsas alarmas se calculan sobre las cuatro operaciones únicas aceptadas (0/4). DonAndresApp no pudo arrancar por dependencias locales ausentes. No se usaron seeders operativos.

## 9. Dictamen consolidado

La aplicación inmobiliaria aporta un piloto funcional acotado, con 10 solicitudes y 0 falsas alarmas observadas. Fermenta demuestra que una SQLite temporal con datos ficticios puede servir parte del flujo HTTP, aunque la búsqueda POS no completó por CSRF del cliente de captura. DonAndresApp sigue sin runtime local. La ampliación multidominio queda incompleta; los resultados no indican un fallo de F03 ni una indisponibilidad del motor de ML.

No se modificaron bases operativas, modelos, datasets ni archivos de las aplicaciones. Se usó una SQLite temporal con fixtures ficticios y se eliminó al finalizar. No se repitieron las diez operaciones acreditadas de `inmobiliaria`, E08 ni benchmarks; no se entrenó y no se envió tráfico a sistemas externos.

## Fuentes documentales

- E08, `git show 791e106:docs/E08_Comparacion_F03_T1_EXP_01.md` en `C:\WorkspaceTesis\ML_SQLi_XSS`; resumen y límites en `docs/Plan_Maestro_T2.md`.
- `C:\WorkspaceTesis\ML_SQLi_XSS\docs\OE2_FD01_Evaluacion.md` — perfil agregado de FD01 y contraste benigno.
- `C:\WorkspaceTesis\ML_SQLi_XSS\docs\Plan_Maestro_T2.md` — agregados DS03/DS04; no se abrieron datasets.
- `/home/jsena/projects/inmobiliaria/apps/e2e_support/management/commands/seed_e2e.py` y settings E2E — fixture ficticio preexistente.
- F03: `inference/models/F03/manifest.json`; bundle montado en solo lectura en el servicio local.
- `docs/D02_Factibilidad_Validacion_Semantica_Etiquetas.md` y `docs/D03_Instrumento_Revision_Academica_Etiquetas.md` — separación de responsabilidades.
- `Fermenta/phpunit.xml`, `Fermenta/AGENTS.md`, `Fermenta/database/seeders/UsersSeeder.php`, `DonAndresApp/phpunit.xml`, `DonAndresApp/tests/Feature/DomainTestHelpers.php`, `DonAndresApp/database/seeders/UsersSeeder.php` — evaluación de configuración de pruebas/seeders, sin conexión a bases de datos.
