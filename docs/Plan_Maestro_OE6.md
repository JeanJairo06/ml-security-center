# Plan Maestro OE6 — Detección y monitorización HTTP multiaplicación mediante Machine Learning

**Versión:** 1.21 · perfil empresarial minimizado y denominadores Fermenta QA
**Base aprobada:** versión 1.0, 5 de diciembre de 2026 (Lima) · **Actualizaciones:** 1.1–1.3, 6 de diciembre de 2026 (Lima); 1.4–1.6, 7 de diciembre de 2026 (Lima); 1.7–1.13, 8 de diciembre de 2026 (la medición operativa de 1.7 corresponde al día 7); 1.14, robustez de componentes posterior a `57fe2ba`; 1.15, consolidación documental de `7fb6514`; 1.16–1.17, visualización local de resultados ya persistidos; 1.18, adaptador Fermenta QA; 1.19, allowlist GET/HEAD de rutas estáticas restringida a una integración; 1.20, conciliación worker/SQLite/Dashboard; 1.21, proyección de negocio y contabilidad minimizada.
**Repositorio:** `ml-security-center` · rama de referencia `main`  
**Línea base documental:** archivo `ml-security-center-main.zip` proporcionado por el tesista  
**Estado vigente:** OE6.01 cerrado. OE6.02 permanece **parcial y abierto**: Fermenta QA transmite GET/HEAD completos de rutas exactas y proyecciones parciales de componentes Livewire con campos allowlisted, conserva F03/`oe4.http.v1` y persiste exclusiones/scope por integración. El Dashboard muestra denominadores y ámbitos. Se preservaron 118 filas históricas con scope `unknown`. Tras desplegar el perfil nuevo hay 34 filas de Fermenta: 19 previas unknown, cuatro nuevas clasificadas complete y once exclusiones non_classifiable; no hay filas partial nuevas, por lo que la creación/edición Livewire desde UI aún necesita demostración manual (protocolo, sección 16). La extensión no equivale a cobertura completa ni fidelidad completa de Livewire. Degradación integrada y recuperación general Redis/SQLite siguen sin acreditarse (sección 32). OE6.03 tiene recorrido integrado local dentro de su alcance. La interfaz Aplicaciones presenta detalle minimizado y refresco de 2 s (sección 35). Portabilidad funcional y bancos benignos son acotados; validación triclase externa no acreditada (sección 33). E3/E4 aceptación estadística inconclusa; E5 no ejecutado. No se acredita monitorización transparente integral, independencia poblacional ni generalización predictiva.
**Responsabilidad:** el tesista dirige la investigación y aprueba sus decisiones; el asesor valida su alineación metodológica. Codex implementa las actividades autorizadas.

> **Decisión central:** evolucionar ML Security Center hacia un sistema de detección y monitorización HTTP independiente del framework, con integración por infraestructura, inferencia desacoplada y F03 v1.2 congelado. Fermenta será el primer caso de estudio en QA; no será una dependencia tecnológica del producto. La validación inicial será observacional, con datos ficticios y sin intervención sobre las solicitudes empresariales.

## 1. Propósito y alcance científico

La línea principal de la tesis se conserva. El cambio se concentra en OE6, con evidencia complementaria para OE5. No se pretende desarrollar un WAF comercial, sustituir Cloudflare ni demostrar prevención de ataques mediante un sistema que únicamente observa tráfico.

La pregunta aplicada propuesta es: **¿en qué medida puede integrarse un clasificador HTTP preentrenado en aplicaciones SaaS de distintos frameworks, sin modificar su código empresarial y con impacto operativo medible, conservando la fidelidad de las entradas y la separación de resultados?**

La unidad de clasificación sigue siendo una solicitud HTTP representada según `oe4.http.v1`, no una acción de negocio, usuario, sesión, archivo o mensaje WebSocket. La unidad estadística dependerá del indicador; para evaluar incertidumbre se deben considerar las dependencias dentro de flujos, sesiones y ejecuciones.

| Objetivo | Decisión |
|---|---|
| OE1 | Conservar antecedentes y revisión sistemática. |
| OE2 | Conservar corpus, etiquetas, particiones y evidencia de representatividad. |
| OE3 | Conservar R0-D y su procesamiento. |
| OE4 | Conservar F03 v1.2 (M02) como modelo operativo congelado. |
| OE5 | Conservar resultados internos; añadir evidencia aplicada con denominadores y alcance separados. |
| OE6 | Ampliar el prototipo con una arquitectura independiente del framework. |

Se difieren nuevos entrenamientos, reconstrucción del dataset, recuperación de `model_text`, nuevos algoritmos y promoción de T1/T2. Se mantienen como antecedentes y líneas de trabajo posibles, no requisitos para implementar OE6.

## 2. Línea base verificable

Se inspeccionaron archivos declarativos y documentos del ZIP suministrado, sin ejecutar aplicaciones ni abrir bases, datasets o secretos. El ZIP no demuestra el HEAD actual de Git ni el estado de un despliegue activo.

| Elemento | Estado en la línea base | Continuidad |
|---|---|---|
| `compose.yaml` | Servicios `web` e `inference`, red `internal`, publicación web en loopback | Conservar la separación de responsabilidades. |
| Motor de inferencia | FastAPI; F03 montado en solo lectura | Reutilizar sin cambiar el contrato. |
| Laravel | Módulos Dashboard, Modelo, Laboratorio | Conservar. |
| Rutas web | `/`, `/modelo`, `/laboratorio`, clasificación y estado; sin middleware de autenticación declarado en estas rutas | Incorporar control de acceso antes de exponer monitorización. |
| Persistencia | `classification_runs`, escritor best-effort, SQLite en volumen nombrado, WAL y busy timeout de 500 ms | Reutilizar principios; separar eventos de monitorización del historial del laboratorio. |
| Cola | `QUEUE_CONNECTION=sync` | Incorporar procesamiento desacoplado. |
| Redis, gateway, registro de aplicaciones y autenticación de integraciones | No declarados como parte de la arquitectura actual | Desarrollo pendiente. |
| Pantalla Historial | MVP.09.02 indica que no se ha implementado | Reconciliar su continuidad con la nueva monitorización; evitar dos módulos redundantes. |

### Arquitectura actual

```mermaid
flowchart LR
    U[Usuario del laboratorio] --> W[Laravel: web]
    W --> I[FastAPI: inference]
    I --> M[F03 v1.2]
    W --> H[(SQLite: classification_runs)]
    D[Snapshot académico OE5] --> W
```

**Identidad que debe preservarse:** F03, M02, bundle 1.2, contrato `oe4.http.v1`, representación R0-D con 23 136 características. El modelo mantiene la clasificación `benign`, `sqli` y `xss`.

- SHA-256 del modelo: `9cd217efc969c059f326d03634ab52432f7fe7ce81aff419115e018983ff243f`.
- SHA-256 del manifiesto: `cb5cec214286628ea0323acba2f8cda0d34c93a77a52f968af12120e1b0afa20`.

Estas huellas proceden de la documentación y configuración revisadas. En implementación se acreditará identidad del bundle efectivamente desplegado; no se afirma haber cargado ni revalidado el modelo en esta revisión documental.

## 3. Evidencias que justifican el cambio

### 3.1. Evaluación predictiva histórica

FI07 / DS05: 27 207 solicitudes, macro-F1 99,48 % respecto a las etiquetas históricas. Se registraron 112 omisiones de 18 253 solicitudes de clases SQLi/XSS y 30 falsas alarmas de 8 954 benignas. La revisión independiente de etiquetas y la confirmación triclase externa siguen pendientes. Los casos exploratorios P1 no permiten inferir una tasa poblacional ni establecer una causa de los errores.

**Cotejo del registro de ejecución única (cierre 1.15).** La evidencia versionada identifica el agregado `FI07_VALIDATION_20261202T010421_223227Z`, sus hojas fuente, conteos/matriz/intervalos y huella agregada `d9e1932116082617644145be4359f10713f800211fa9dcc3018a08716e18269d` (`docs/P1_Diagnostico_F03_v1_2.md`). Sin embargo, `web/resources/data/dashboard-v1.json` conserva `execution_lock.value: null` y el manifiesto publicado no incluye el lock de ejecución. El archivo individual cuyo hash se cita no se encuentra entre los informes versionados disponibles para cotejar. Por lo tanto, se conserva como **pendiente no verificable**; no se infiere un ID, hash de lock ni verificación de ejecución única a partir del nombre del experimento o de la huella del agregado. No se abrió DS05/DS06 y no se repitió FI07.

El corpus tiene asociaciones entre procedencia, clase y disponibilidad de campos. Por ejemplo, en DS04, Body está presente en 2,45 % de benignas, 2,57 % de SQLi y 93,26 % de XSS. La concentración de 92,94 % de las membresías XSS en Figshare (etiquetado por escenario) es un riesgo de validez, no prueba de que el modelo haya aprendido exclusivamente el contexto. No se modifican estas poblaciones para este proyecto de integración.

### 3.2. Rendimiento histórico MVP.05.04

El informe del ZIP acredita 40/40 ventanas, 326 960 solicitudes y cero errores en el entorno histórico C01. E1 fue FastAPI directo; E2, recorrido Laravel–FastAPI del laboratorio. Cada nivel tuvo cinco repeticiones de ventanas nominales de 30 segundos, con calentamiento previo.

| Concurrencia | E1 p95 (ms) | E2 p95 (ms) | Diferencia p95 (ms) | E2/E1 |
|---:|---:|---:|---:|---:|
| 1 | 3,65 | 13,77 | 10,12 | 3,77 |
| 2 | 5,77 | 21,14 | 15,37 | 3,66 |
| 4 | 13,73 | 43,76 | 30,03 | 3,19 |
| 8 | 23,59 | 84,49 | 60,90 | 3,58 |

```mermaid
xychart-beta
    title "MVP.05.04: p95 en milisegundos (E1 y E2)"
    x-axis [1, 2, 4, 8]
    y-axis "ms" 0 --> 100
    line [3.65, 5.77, 13.73, 23.59]
    line [13.77, 21.14, 43.76, 84.49]
```

Primera serie: E1; segunda: E2. Fuente: `docs/mvp05-04.md`. La diferencia corresponde a recorridos completos y no puede atribuirse exclusivamente a FastAPI. Las condiciones de memoria disponible de Windows variaron entre sesiones. No se extrapolan las cifras a Fermenta, ni se repite ese benchmark para obtener la línea base empresarial.

### 3.3. Piloto legítimo multidominio

| Aplicación | Operaciones válidas | Predichas benignas | Falsas alarmas observadas | Query presente | Body presente | JSON |
|---|---:|---:|---:|---:|---:|---:|
| Inmobiliaria | 10 | 10 | 0 | 4 | 2 | 0 |
| Fermenta | 4 | 4 | 0 | 1 | 1 | 1 |
| Total descriptivo | 14 | 14 | 0 | 5 | 3 | 1 |

En Fermenta se clasificaron además tres descriptores excluidos del denominador funcional (preparación/rechazos); los siete fueron benignos con paridad nativa/API. El rechazo CSRF de la búsqueda POS no constituye un fallo de F03. DonAndresApp quedó sin evaluar por falta de dependencias/runtime. El piloto acredita factibilidad acotada, no una tasa poblacional del 0 % ni generalización.

## 4. Fermenta como primer caso de estudio

Fermenta es una aplicación SaaS multiempresa con arquitectura modular Laravel. La evaluación declarativa aportada por el tesista identifica Laravel 12.64.0, Livewire 3.6.4, PHP ^8.2, Blade, Alpine, Tailwind, Vite, MySQL 8, Redis 7, Nginx/PHP-FPM, Reverb y procesos de cola. Estos datos corresponden al repositorio revisado de Fermenta, no a una inspección independiente de su despliegue por este documento. No se encontró un manifiesto QA identificable.

En la muestra de cabeceras de producción facilitada por el tesista se observaron solicitudes convencionales y POST Livewire con `application/json`, de 563, 1 190 y 674 bytes. No se inspeccionaron cuerpos ni se clasificaron esas solicitudes. Cloudflare aparece como intermediario, sin acreditación de plan, reglas WAF o controles concretos. La vista Fetch/XHR es una selección de tráfico y no representa la distribución total.

```mermaid
flowchart LR
    B[Navegador] --> N[Nginx]
    B -->|HTTP convencional y Livewire| N
    N --> P[PHP-FPM / Laravel]
    P --> DB[(MySQL)]
    P --> R[(Redis)]
    P --> Q[Workers y scheduler]
    N --> WS[Reverb / WebSocket]
```

Livewire transmite estado serializado, actualizaciones y llamadas del componente mediante HTTP. Una solicitud de transporte puede contener más de una interacción y no identifica necesariamente una acción empresarial única. F03 puede representar JSON textual dentro de sus límites; esto no demuestra exactitud frente a snapshots Livewire. La concentración de rutas y el mayor uso de Body hacen relevante el estudio de cambio de distribución.

| Canal | Tratamiento inicial |
|---|---|
| Navegación y consultas HTTP convencionales | Elegibles si satisfacen política y contrato. |
| Livewire JSON | Elegible solo en flujos QA previamente definidos con datos ficticios y sin secretos; identificar el tipo de flujo como metadato separado. |
| API JSON ordinaria | Elegible bajo las mismas condiciones. |
| Autenticación, cierre de sesión y operaciones con secretos | Excluir de la observación del contenido; preservar su funcionamiento. |
| Carga multipart, binarios y descargas | Fuera de evaluación inicial del contenido; tránsito normal. |
| WebSockets / Reverb | Tránsito normal; mensajes fuera del contrato y de la clasificación. |
| Salud, recursos estáticos y telemetría | Fuera del objetivo analítico; registrar categorías de exclusión cuando corresponda. |

La ruta de actualización compartida de Livewire impide distinguir de forma fiable todos los flujos sensibles solamente por Path. Por tanto, no se considerará suficiente una allowlist de esa ruta para garantizar privacidad. Si la política no puede asegurar que una observación es admisible sin alterar el significado de la entrada, se excluye y contabiliza. No deshabilitar CSRF, autenticación ni comprobaciones de integridad del framework para facilitar las pruebas.

## 5. Registro consolidado de decisiones arquitectónicas

| ID | Decisión de diseño | Justificación |
|---|---|---|
| DA-01 | F03 y `oe4.http.v1` congelados | Separar mejora de arquitectura de modificación predictiva. |
| DA-02 | Gateway independiente, inicialmente basado en Nginx | Portabilidad sin adaptadores de lenguaje por aplicación. |
| DA-03 | Cero modificaciones previstas en el código empresarial | Integración por infraestructura; criterio verificable, no resultado alcanzado. |
| DA-04 | Modo observación asíncrono | La respuesta empresarial no espera una predicción. |
| DA-05 | FastAPI como servicio interno reutilizado | Preservar la inferencia y evitar reimplementar el pipeline. |
| DA-06 | Colector y cola acotada, aislados del negocio | Controlar coste, saturación y fallos sin condicionar el flujo empresarial. |
| DA-07 | Identidad propia de cada integración, TLS, revocación | Aceptar únicamente observaciones autorizadas. |
| DA-08 | Separación de aplicaciones y de ámbitos académico/operativo | Evitar acceso cruzado y confusión entre predicción y etiqueta real. |
| DA-09 | Minimización previa a la salida del entorno autorizado | No transferir secretos ni conservar contenido crudo. |
| DA-10 | Despliegue local primero; modalidad distribuida como arquitectura objetivo | Evaluar costes locales antes de comunicación remota. |
| DA-11 | Fermenta QA como primer caso; Inmobiliaria como segundo candidato | Comprobar portabilidad Laravel/Django. |
| DA-12 | Laboratorio como diagnóstico auxiliar | La evidencia principal provendrá de flujos empresariales en QA. |
| DA-13 | No bloqueo ni sustitución de Cloudflare u otros controles | El prototipo observa; no previene activamente. |
| DA-14 | E3/E4/E5 como contraste nuevo, E1/E2 como antecedentes | Aislar coste del proxy y coste adicional de observación. |
| DA-15 | Configuración reversible y administración autorizada | Evitar cambios productivos; permitir retirar el prototipo. |

La elección exacta del mecanismo de cola, configuración del gateway, esquema definitivo y criterios numéricos se debe cerrar durante el diseño detallado autorizado. Nginx y Redis son tecnologías propuestas; no componentes ya implementados. No se exige un proxy escrito desde cero.

## 6. Arquitectura objetivo

### 6.1. Vista lógica

```mermaid
flowchart TB
    U[Clientes de prueba] --> CF[Cloudflare u otro borde, si existe]
    CF --> G[ML Security Gateway / Nginx]
    subgraph ORI[Entorno autorizado de la aplicación QA]
        G -->|Flujo HTTP normal| A[Servidor web y aplicación SaaS]
        A --> DB[(Datos ficticios)]
        G -. observación elegible .-> C[Colector: política y normalización]
        C --> B[Buffer acotado / exportador]
    end
    subgraph MSC[ML Security Center]
        R[Recepción autenticada] --> Q[Cola de observaciones]
        Q --> W[Worker de inferencia]
        W --> F[FastAPI / F03 v1.2]
        F --> S[(Resultados minimizados)]
        S --> D[Monitorización multiaplicación]
        H[Registro y autorización de integraciones] --> R
        H --> D
        AC[Dashboard académico y Laboratorio] -. ámbito separado .-> D
    end
    B -. envío asíncrono autorizado .-> R
```

El diagrama representa responsabilidades, no una topología obligatoria de contenedores. En un despliegue local pueden coexistir en un servidor. Los límites de confianza, redes y credenciales permanecen separados. El flujo original no depende de la clasificación, persistencia ni presentación de resultados. La aplicación sigue utilizando sus controles de seguridad normales. El gateway, por ser proxy, sí permanece en el camino crítico de la solicitud.

### 6.2. Responsabilidades y reutilización

| Componente | Responsabilidad | Estado |
|---|---|---|
| ML Security Gateway | Intermediación HTTP y observación acotada independiente del framework. | Nuevo |
| Colector local | Política de elegibilidad, minimización y representación contractual; excluir entradas no admisibles. | Nuevo |
| Exportador / cola | Entrega best-effort, límites y contabilidad de observaciones. | Nuevo |
| Recepción central | Identidad de integración, validación y admisión. | Nuevo |
| Worker | Consumir observaciones admitidas y llamar al motor existente fuera del camino crítico. | Nuevo |
| FastAPI | Inferencia F03 y validación vigente. | Reutilizar |
| Persistencia | Resultados, estados y tiempos sin contenido crudo. | Ampliar |
| Laravel | Administración, consulta y monitorización multiaplicación. | Ampliar |
| Dashboard académico / Modelo / Laboratorio | Evidencia histórica, identidad del modelo y diagnóstico. | Conservar |

La cola de observación será independiente de los trabajos de negocio. Redis es una opción para la cola, no el repositorio duradero de evidencias. SQLite local puede conservarse para el primer piloto con un escritor controlado. Una migración a PostgreSQL queda condicionada a requisitos reales de concurrencia o multiinstancia; no se justifica anticiparla sin evidencia.

### 6.3. Secuencia de una solicitud funcional

```mermaid
sequenceDiagram
    participant U as Cliente QA
    participant G as Gateway
    participant A as Aplicación SaaS
    participant C as Colector y cola
    participant M as ML Security Center / F03
    U->>G: Solicitud HTTP ordinaria
    par Flujo empresarial
        G->>A: Solicitud original
        A-->>G: Respuesta empresarial
        G-->>U: Respuesta normal
    and Observación best-effort
        G-->>C: Observación autorizada
        C-->>M: Evento admitido, fuera del camino crítico
        M->>M: Clasificar y registrar resultado
    end
    Note over G,M: La predicción no controla la respuesta empresarial
```

El envío asíncrono no implica latencia cero: existen costes de intermediación, lectura de cuerpo, copias, validación y encolamiento, además de contención de recursos. No se promete orden temporal entre respuesta empresarial e inferencia. Una implementación mediante mirroring requiere evaluar el buffering y el coste de lectura del cuerpo. El mecanismo concreto deberá preservar el tráfico habitual y no exportar cabeceras ni campos sensibles.

## 7. Alternativas consideradas y modalidades de despliegue

| Alternativa | Código empresarial | Latencia / dependencia | Decisión |
|---|---|---|---|
| Middleware síncrono Laravel + FastAPI | Cambia | Espera inferencia; depende de framework | No priorizar |
| Middleware asíncrono Laravel + cola | Cambia | Desacopla inferencia; adaptador específico | No priorizar |
| Motor Python persistente / IPC | Depende de integración | Posible reducción de sobrecarga, por medir | Diferir |
| Inferencia nativa PHP / conversión de pipeline | Cambia | Exige equivalencia de preprocesamiento y predicción | Diferir |
| Mirroring en servidor web existente | No | Requiere configuración; costes de observación | Opción de integración |
| Gateway independiente basado en proxy | No previsto | Coste de proxy; portable | Principal |
| Envoy u otro proxy maduro | No previsto | Nueva tecnología y operación | Alternativa si se justifica |
| Registros HTTP / captura de red | No necesariamente | Campos limitados; HTTPS restringe observación | No sustituye el contrato completo |

```mermaid
flowchart TB
    subgraph A[Modalidad A: servidor QA único]
        GA[Gateway y colector] --> AA[Aplicación]
        GA -. observación .-> MA[ML Security Center]
    end
    subgraph B[Modalidad B: infraestructura del cliente]
        GB[Gateway y colector] --> AB[Aplicación]
    end
    subgraph Central[Servidor central autorizado]
        MB[ML Security Center]
    end
    GB -. envío asíncrono autenticado .-> MB
    subgraph C[Modalidad C: gateway remoto - diferida]
        GC[Gateway remoto] --> AC[Aplicación en otro servidor]
        GC -. observación .-> MC[ML Security Center]
    end
```

| Modalidad | Ventajas | Riesgos / costes | Prioridad |
|---|---|---|---|
| A. Todo local en procesos separados | Menos red, datos bajo control, reproducibilidad | Contención de CPU/RAM y almacenamiento | Primer experimento |
| B. Gateway/colector local y centro remoto | Administración central; integra varios clientes | Demora de detección, entrega y privacidad de tránsito | Arquitectura objetivo; validar después |
| C. Gateway remoto en camino empresarial | Centralización del borde | Salto de red adicional y dependencia de disponibilidad | Diferida |

En B la comunicación remota de observaciones no debe bloquear la respuesta original. Puede incrementar el tiempo de detección y la pérdida de observaciones. No se exige ejecutar las tres modalidades para cerrar el MVP de tesis; la evaluación de B deberá decidirse según recursos y evidencia, y C queda fuera del alcance inicial.

## 8. Incorporación y autenticación de aplicaciones

La incorporación requiere autorización del propietario/custodio y acceso administrativo al entorno de despliegue. Una URL pública no es autorización. El propietario no instala un middleware de su framework: configura o instala un componente de infraestructura compatible y autoriza únicamente el alcance de observación definido.

```mermaid
flowchart LR
    A[Registro por administrador autorizado] --> B[Identidad de integración]
    B --> C[Configuración del gateway / colector QA]
    C --> D[Validación de conexión y privacidad]
    D --> E[Activación de observación]
    E --> F[Monitorización segregada]
    E --> X[Desactivación o revocación]
```

Distinguir tres identidades: usuario empresarial (mantiene su autenticación original), administrador de ML Security Center y servicio de integración. No reutilizar cookies o credenciales de usuario de Fermenta.

**Mínimo de seguridad propuesto:** credencial individual revocable por integración sobre TLS, autorización de alcance por aplicación, control de acceso de administradores, separación de registros, límites de recepción y auditoría de altas, bajas y cambios. Una API key individual es una opción inicial de menor complejidad; OAuth 2.0 Client Credentials y mTLS quedan como alternativas si los requisitos lo justifican. No incluir secretos en Git, capturas ni documentación. La identidad autenticada debe determinar la aplicación autorizada, no confiar únicamente en un identificador que llegue en el evento.

### 8.1. Modelo conceptual de administración y resultados

```mermaid
erDiagram
    ADMINISTRADOR ||--o{ AUTORIZACION : posee
    APLICACION ||--o{ AUTORIZACION : delimita
    APLICACION ||--o{ INTEGRACION : incorpora
    INTEGRACION ||--o{ OBSERVACION_RESULTADO : origina
    ADMINISTRADOR {
        string id PK
        string estado
    }
    APLICACION {
        string id PK
        string nombre
        string entorno
        string estado
    }
    AUTORIZACION {
        string administrador_id FK
        string aplicacion_id FK
        string rol
    }
    INTEGRACION {
        string id PK
        string aplicacion_id FK
        string estado
        string politica_version
    }
    OBSERVACION_RESULTADO {
        string evento_id PK
        string integracion_id FK
        datetime fecha_utc
        string estado
        string prediccion
        string modelo_version
        string contrato_version
        float inferencia_ms
    }
```

El esquema es conceptual, no una migración aprobada. El registro de resultados debe incluir estado y versión de política, identificación opaca del evento, contexto de campaña, versión de modelo/contrato, tiempos permitidos y códigos de error acotados. No incorporar raw HTTP ni identidades empresariales. Las etiquetas de referencia de campañas controladas se gestionarán separadamente y no se derivarán de la predicción. No alterar filas históricas de `classification_runs` para atribuirlas a una aplicación sin evidencia.

## 9. Contrato, fidelidad y privacidad

### 9.1. Contrato congelado

| Campo | Límite individual en bytes | Condición |
|---|---:|---|
| Method | 7 | `present` obligatorio |
| Path | 5 131 | `present` obligatorio |
| Query | 2 120 | Estado según observación real |
| Body | 11 033 | Texto UTF-8 admisible según contrato |
| Solicitud observada total | 11 077 | Límite conjunto adicional |
| Mensaje JSON externo | 70 558 | Límite de sobre (`11077 × 6 + 4096`) |

Fuente: `inference/app/config.py` y `inference/src/contracts.py` del ZIP. Estados: `present`, `empty`, `absent`, `not_captured`, `redacted`. Los límites de bytes del contrato no equivalen a los límites internos de caracteres del procesamiento ni a los límites del servidor web. No ampliar límites ni truncar silenciosamente para introducir solicitudes incompatibles.

**Política de fidelidad:** conservar el significado de la representación original en las solicitudes admitidas. No eliminar snapshots de Livewire, transformar JSON ni modificar R0-D como adaptación encubierta. Si la redacción requerida altera campos relevantes, excluir de la evaluación principal o registrar una categoría parcial separada, sin sumar sus resultados a las entradas completas. Una observación `redacted` no equivale a campo `absent`.

### 9.2. Protección de datos

Trabajar primero en QA aislado con datos ficticios, incluyendo sesiones de prueba autorizadas. Excluir credenciales, cookies, tokens, secretos, identificadores personales y contenido sensible de la observación y de las evidencias. No almacenar cuerpos, URLs completas, cabeceras, archivos o trazas de excepciones; aplicar minimización antes de encolar o exportar. Evitar que logs, colas fallidas, reintentos, volcados o métricas laterales conserven contenido excluido. Mantener retención mínima documentada, control de acceso y separación de datos por aplicación.

La gobernanza de producción, autorización para observar datos reales y requisitos legales específicos se mantienen fuera de la ejecución inicial. No copiar una base operativa para construir QA; replicar configuración tecnológica con datos ficticios. No modificar políticas de seguridad de las aplicaciones o de Cloudflare. No incluir pruebas de ataque en producción ni utilizar tráfico de terceros.

## 10. Disponibilidad y degradación controlada

| Incidencia | Comportamiento requerido |
|---|---|
| Motor indisponible | El flujo empresarial continúa; contabilizar fallo o descarte. |
| Cola saturada | Descarte controlado y contabilizado; no bloquear solicitudes. |
| Observación no admisible | Excluir o registrar estado parcial según política. |
| Fallo de autenticación del colector | No admitir el evento; registrar error sin secretos. |
| Error de persistencia o dashboard | No alterar respuesta empresarial. |
| Caída del gateway | Puede afectar el acceso; requiere reversión y plan de disponibilidad. |
| Tráfico WebSocket o archivo fuera de alcance | No clasificar contenido; mantener comportamiento normal. |

La condición fail-open se refiere a **fallos de la observación ML**, nunca a deshabilitar controles de autenticación, autorización, CSRF o seguridad de la aplicación. No se garantiza continuidad ante caída total del proxy. Los límites, política de descarte y separación de recursos deben definirse antes de ejecutar campañas.

## 11. Relación con Cloudflare

Cloudflare es un referente arquitectónico comercial de proxy inverso y servicios WAF; sus funciones de inspección y puntuación de riesgo no equivalen al clasificador triclase académico. La solución propuesta puede coexistir con controles de borde ya existentes y no los sustituye. Si hay un filtro upstream, nuestro conjunto observado es el tráfico que llega al entorno de estudio, no necesariamente la población de entrada original. Las alertas de un proveedor tampoco constituyen por sí solas referencia semántica independiente.

```mermaid
flowchart LR
    U[Cliente] --> C[Cloudflare, si existe]
    C --> G[Gateway ML observacional]
    G --> A[Aplicación QA]
    G -. observación .-> M[F03 / monitorización]
```

No se afirma que Fermenta tenga habilitada una capacidad WAF específica. No se requieren cambios en su dominio productivo, DNS ni configuración de Cloudflare para comenzar el estudio local/QA. El objetivo no es comparar productos comerciales ni reproducir una infraestructura global.

## 12. Implicaciones de instalación para el propietario

| Componente objetivo | Intervención prevista |
|---|---|
| Código empresarial, controladores, modelos, componentes UI y migraciones | Ninguna. |
| Esquema de base empresarial | Ninguna. |
| Datos de QA | Fixtures ficticios autorizados. |
| Nginx / proxy / configuración de contenedores | Ajustes reversibles para conectar el gateway. |
| Red, HTTPS, rutas y compatibilidad WebSocket | Verificación y configuración necesarias según despliegue. |
| Seguridad de aplicación | Conservar sin debilitamiento. |
| Gateway/colector | Instalación, registro y vinculación de identidad autorizada. |
| Operación del entorno | Administración, actualización y reversión documentadas. |

Se demostrará ausencia de modificaciones empresariales mediante comparación de versiones y archivos, no mediante declaración de intención. El paso por un nuevo proxy puede exigir cambios de despliegue, por lo que no se promete instalación universal sin configuración.

## 13. Plan experimental aplicado

### 13.1. Escenarios

```mermaid
flowchart LR
    subgraph E3[E3: referencia empresarial]
        C3[Cliente QA] --> A3[Aplicación]
    end
    subgraph E4[E4: coste del gateway]
        C4[Cliente QA] --> G4[Gateway] --> A4[Aplicación]
    end
    subgraph E5[E5: observación ML]
        C5[Cliente QA] --> G5[Gateway] --> A5[Aplicación]
        G5 -. observación .-> M5[Cola y F03]
    end
```

- **E3:** aplicación sin gateway de investigación; referencia de rendimiento.
- **E4:** mismo despliegue con gateway, sin observación ni inferencia; estima coste del proxy.
- **E5:** mismo gateway con observación asíncrona, admisión e inferencia habilitadas; estima coste adicional de la observación.

E1/E2 permanecen como antecedente histórico, no como controles comparables a E3–E5. No es necesario reproducir un escenario síncrono en Fermenta para responder a la pregunta principal. La modalidad distribuida se evaluará separadamente, si se autoriza, sin mezclar latencia de red y efecto del proxy en una sola comparación.

### 13.2. Población y condiciones

Fermenta QA con versión fijada, arquitectura equivalente en lo relevante a producción y dependencias aisladas. Utilizar flujos ordinarios completos de catálogo, clientes ficticios, pedidos, POS, inventario y reportes según disponibilidad y política de datos. Autenticación puede ser prerrequisito funcional sin formar parte de las solicitudes cuyo contenido se observa. Registrar categorías y operaciones antes de conocer predicciones; no seleccionar únicamente las que F03 clasifique bien.

Ejecutar el mismo plan funcional en escenarios comparables: versión, fixtures, estado inicial, recursos, cliente, calentamiento, concurrencia, orden de corridas y criterio de repetición fijados antes de medir. Restaurar datos ficticios entre corridas cuando sea necesario para no alterar la carga. Las repeticiones de rendimiento no se suman automáticamente a la muestra predictiva independiente. Tratar sesiones, campañas y operaciones relacionadas como agrupaciones para la incertidumbre. No abrir DS05/DS06 ni utilizar los resultados de QA para ajustar F03 durante la evaluación.

### 13.3. Métricas y denominadores

| Dimensión | Indicador | Definición |
|---|---|---|
| Rendimiento | Latencias p50/p95/p99 empresariales | Medidas desde el cliente; reportar por flujo y concurrencia. |
| Rendimiento | Sobrecarga proxy | p95(E4) menos p95(E3), además de comparación por corridas. |
| Rendimiento | Sobrecarga observación | p95(E5) menos p95(E4), con mismas condiciones. |
| Rendimiento | Sobrecarga total | p95(E5) menos p95(E3), ms y cambio relativo si base positiva. |
| Recursos | CPU, RAM, tasa de operaciones y errores | Medir aplicación, gateway y motor por separado. |
| Detección | Latencia extremo a extremo | Tiempo desde observación hasta resultado; distinguir espera de cola e inferencia. |
| Cobertura | Elegibilidad | Solicitudes elegibles / solicitudes dentro del alcance de medición. |
| Cobertura | Clasificación efectiva | Clasificadas con éxito / elegibles. |
| Pérdida | Descarte o fallo | Conteos por causa y tasa sobre denominador explícito. |
| Predicción | FAR | Predicciones no benignas / solicitudes benignas con referencia conocida y clasificación exitosa. |
| Predicción | Cobertura benigna | Benignas clasificadas / benignas de referencia elegibles. |
| Portabilidad | Integración en segundo framework | Mismo motor/contrato/gateway sin cambiar código empresarial. |
| Continuidad | Operaciones funcionales completadas | Resultado normal esperado, incluidos escenarios de degradación controlada. |

Registrar el embudo con estados mutuamente excluyentes al cierre de la ventana, evitando doble conteo por entrega repetida y manteniendo un estado pendiente explícito mientras no termine el procesamiento.

```mermaid
flowchart TD
    O[Solicitudes dentro del alcance] --> X[Excluidas por política o canal]
    O --> E[Elegibles]
    E --> R[Rechazadas / no admitidas]
    E --> A[Admitidas]
    A --> D[Descartadas o fallidas]
    A --> P[Pendientes al cierre]
    A --> S[Clasificadas con éxito]
    S --> B[Predicción benign]
    S --> L[Predicción sqli]
    S --> Z[Predicción xss]
```

Una respuesta HTTP 200 no acredita por sí sola una etiqueta benigna. La referencia se determina por el protocolo funcional autorizado y el fixture conocido, no por el código HTTP ni la predicción. Mostrar siempre el número de elegibles y no clasificadas junto con FAR. No calcular recall externo de SQLi/XSS ni macro-F1 triclase con una campaña exclusivamente benigna. La validación independiente de etiquetas se conserva como necesidad metodológica separada, bajo especialistas autorizados; no es un requisito para empezar a implementar el gateway observacional.

### 13.4. Criterios de aceptación

| Criterio | Condición propuesta |
|---|---|
| Integridad | Identidad F03 y contrato sin cambios. |
| Independencia | Código empresarial intacto; configuración reversible. |
| Compatibilidad | Flujos previstos completados sin regresiones atribuibles al gateway. |
| Privacidad | Cero conservación o transferencia de contenido prohibido; exclusiones contabilizadas. |
| Autorización | Integraciones no autorizadas no admitidas; separación de resultados. |
| Robustez | Fallos de observación no condicionan funcionalidad empresarial en las pruebas previstas. |
| Rendimiento | Presupuesto de sobrecarga p95/p99 y recursos fijado antes de campaña. |
| Cobertura | Umbral mínimo de observaciones clasificadas y máximo de pérdidas fijados antes de campaña. |
| FAR | Límite tolerable e incertidumbre predefinidos según población y diseño. |
| Portabilidad | Segundo framework validado si se pretende afirmar portabilidad empírica entre frameworks. |

Los umbrales numéricos, tamaño de muestra, número de sesiones/repeticiones, concurrencia, retención y política de exclusión son decisiones pendientes del tesista. No inventarlos como si ya estuvieran aprobados. Determinarlos con la finalidad de uso, el presupuesto de recursos y la precisión necesaria; no adaptar criterios después de observar predicciones para conseguir un PASS.

## 14. Monitorización y separación de resultados

```mermaid
flowchart TB
    UI[ML Security Center] --> A[Dashboard académico]
    UI --> M[Modelo congelado]
    UI --> L[Laboratorio / diagnóstico]
    UI --> I[Aplicaciones e integraciones]
    UI --> O[Monitorización operativa]
    I --> AUTH[Administración y autorización]
    O --> C[Cobertura y estados de observación]
    O --> P[Distribución de predicciones]
    O --> T[Latencia y recursos]
    O --> H[Historial operativo filtrado por aplicación]
```

La pantalla de monitorización presentará totales, cobertura, exclusiones, pérdidas, predicciones por clase, latencias, estado del modelo y periodo de campaña. Falsas alarmas solo se muestran para campañas con referencia conocida. Las alertas `sqli` y `xss` se etiquetan como predicciones, no incidentes confirmados. Los resultados de OE5 conservan su fuente histórica e inmutabilidad; la nueva telemetría no modifica las métricas académicas existentes. MVP.09.02 aporta un precedente de persistencia minimizada, no un módulo multiaplicación ya implementado.

## 15. Plan de implementación y entregables

| Actividad | Objetivo concreto | Cierre esperado |
|---|---|---|
| OE6.01 — Diseño y documentación | Consolidar el presente plan, contrastar con main y cerrar las decisiones pendientes imprescindibles. | Documento rector versionado, sin implementación. |
| OE6.02 — Gateway y observación | Construir recorrido mínimo en QA, con normalización, cola acotada y conexión interna al motor congelado. | Integración funcional controlada, sin cambios empresariales; métricas y manejo de fallos básicos. |
| OE6.03 — Administración multiaplicación | Completar identidad de integraciones, revocación, autorización, separación, persistencia y monitorización. | Acceso segregado y recepción autorizada; reutilización de módulos existentes. |
| OE6.04 — Evaluación y consolidación | Ejecutar E3–E5 en Fermenta QA, contrastar portabilidad en Inmobiliaria si es viable y consolidar resultados. | Evidencias, limitaciones y discusión; sin promoción automática de otro modelo. |

En OE6.02 los componentes deben permanecer en un entorno local aislado y no admitir integraciones externas sin controles. La autenticación, minimización y segregación son requisitos previos a habilitar recepción remota, no mejoras opcionales posteriores. La secuencia puede ajustar dependencias sin crear subfases innecesarias.

### Reglas de continuidad para Codex

- Tomar `main` como base; verificar HEAD/estado Git en su entorno antes de cambios y preservar modificaciones ajenas. Proponer rama de trabajo según flujo Git vigente; no asumir ni fusionar sin autorización.
- Mantener una sola versión vigente de este plan. Conservar informes históricos sin reescribir sus resultados. En `docs/Plan_Maestro_Mejora_F03_v1_2.md`, registrar brevemente la nueva prioridad y enlazar este documento cuando el tesista lo apruebe.
- Versionar solo documentación, código, configuraciones declarativas y pruebas necesarias. Excluir secretos, bases, datos crudos, bundles duplicados, temporales y reportes residuales. Commits en español mediante Conventional Commits.
- No repetir auditorías, benchmarks históricos ni comprobaciones ya acreditadas, salvo dependencia concreta del cambio nuevo.
- Implementar únicamente la actividad autorizada. Informar resultados, limitaciones, archivos, commit y estado Git; no iniciar actividades adicionales por defecto.

## 16. Alcance mínimo y decisiones diferidas

| Incluido en el diseño de OE6 | Diferido / fuera de alcance inicial |
|---|---|
| Gateway independiente, colector y observación asíncrona | WAF preventivo y bloqueo automático |
| F03, FastAPI y contrato existente | Reentrenamiento, ajuste de representación y nuevos datasets |
| Registro, autenticación, revocación y segregación | Facturación, suscripciones, autoservicio comercial |
| Monitorización multiaplicación e historial minimizado | DNS automático e infraestructura global |
| QA local y diseño para despliegue distribuido | Intervención en producción o datos personales reales |
| Evaluación de latencia, cobertura y continuidad | Inspección de mensajes WebSocket y archivos binarios |
| Fermenta y segundo candidato Django | Compatibilidad universal con todos los protocolos/frameworks |

## 17. Interpretación de resultados y contribución a la tesis

| Resultado posible | Interpretación defendible |
|---|---|
| Baja sobrecarga, cobertura alta, pocas falsas alarmas | Viabilidad observacional en el entorno y población evaluados. |
| Alta demora de detección con respuesta normal | Desacoplamiento empresarial posible, pero capacidad de monitorización limitada. |
| Pérdidas o exclusiones numerosas | Cobertura insuficiente; investigar límites de captura antes de atribuir fallo al modelo. |
| Falsas alarmas frecuentes en Livewire | Evidencia de dificultad de transferencia al dominio observado; no identifica por sí sola la causa. |
| Regresión funcional o saturación | Limitación arquitectónica; reconsiderar gateway, recursos o mecanismo de observación. |
| Integración válida Laravel y Django | Evidencia de portabilidad entre esos dos casos, no universal. |
| Validación triclase externa ausente | No afirmar eficacia externa de detección ni prevención; explicitar la limitación. |

Un resultado desfavorable no se oculta ni se redefine como favorable. Puede contribuir al conocimiento de condiciones y limitaciones. Si los objetivos aprobados exigen una validación externa triclase o prevención, habrá que obtener evidencia apropiada o reconsiderar su delimitación con validación metodológica; la evaluación benigna integrada no satisface esos requisitos por sí sola.

## 18. Fuentes y pendientes de decisión

**Fuentes de la línea base del ZIP** (rutas relativas al repositorio):

- `compose.yaml`; `web/routes/web.php`; `inference/app/config.py`; `inference/src/contracts.py`.
- `docs/mvp05-04.md`; `docs/mvp07.md`; `docs/mvp08.md`; `docs/mvp09-01.md`; `docs/mvp09-02.md`.
- `docs/P1_Diagnostico_F03_v1_2.md`; `docs/OE2_Fase_3A_Resultados_Desbalanceo_DS03.md`; `docs/OE2_Fase_3B_Calidad_Documental.md`; `docs/OE2_Fase_3E_Cierre_Diagnostico_Verificacion_Operativa.md`.
- `docs/OE2_Piloto_Trafico_Legitimo_Inmobiliaria.md` v1.3; `docs/D02_Factibilidad_Validacion_Semantica_Etiquetas.md`; `docs/D03_Instrumento_Revision_Academica_Etiquetas.md`; `docs/Plan_Maestro_Mejora_F03_v1_2.md`.

**Fuentes complementarias aportadas en la conversación:** evaluación arquitectónica de Fermenta realizada en solo lectura; observaciones de cabeceras HTTP de producción con tokens de sesión retirados; decisiones de diseño discutidas por el tesista. Los detalles de despliegue de Fermenta y la configuración de Cloudflare no fueron verificados directamente en esta elaboración.

**Referencias técnicas para contrastar durante la implementación:** documentación oficial de [Nginx mirror](https://nginx.org/en/docs/http/ngx_http_mirror_module.html), [Nginx WebSocket](https://nginx.org/en/docs/http/websocket.html), [Livewire 3](https://livewire.laravel.com/docs/3.x/hydration), [Cloudflare WAF](https://developers.cloudflare.com/waf/) y [SQLite WAL](https://sqlite.org/wal.html). Se indican como referencias de diseño, no como fuentes nuevamente consultadas durante esta consolidación.

**Pendientes de aprobación:** especificación del entorno QA, topología de red y HTTPS, política concreta de elegibilidad Livewire y privacidad, mecanismo y capacidad de colas, identidad de servicio, persistencia definitiva, retención, presupuesto de sobrecarga, criterios cuantitativos y diseño muestral de E3–E5. Definir también si se ejecutará modalidad distribuida y segundo caso de estudio en el alcance de tesis.

**Conclusión:** se propone preservar el modelo y el trabajo acreditado, y trasladar la validación aplicada a una arquitectura observacional, portable y desacoplada. Este plan no certifica ninguna implementación nueva ni autoriza por sí solo una campaña. Su aprobación corresponde al tesista; la validación metodológica al asesor.

## 36. Integración opt-in de Fermenta QA · alcance parcial

El protocolo vigente [`OE6_Fermenta_QA_Protocolo.md`, sección 14](OE6_Fermenta_QA_Protocolo.md) documenta el adaptador separado en Fermenta, sus allowlists, activación/reversión y prueba. Se limita al entorno `APP_ENV=qa` con habilitación explícita y no captura headers/cookies/body bruto. El receptor actual solo admite GET/HEAD en paths/query acotados; operaciones POST, `/livewire/update` y otras rutas se excluyen. La selección de campos empresariales Livewire está implementada como proyección local explícita, pero no se envía al colector por incompatibilidad con sus limitaciones vigentes.

El adaptador y colector comparten un perfil QA adicional, restringido al integration ID dedicado, para GET/HEAD exactos sin query en `/products/bakery`, `/products/purchase-sales` y `/products/raw-materials`. Se envían solo Method/Path; Query queda `absent`, Body `not_captured`; la petición POST hacia colector lleva body vacío. Query strings, POST empresariales, Livewire, subpaths y demás rutas siguen excluidos. Suite PHP: 6 pruebas/37 aserciones; suite colector: 15 pruebas; ambas pasan. Se actualizaron solo colector y PHP. Se conciliaron siete envíos nuevos con siete filas `succeeded`; las siete predicciones fueron benignas F03 v1.2. El dashboard API devuelve 8 observaciones (1 offset previo) para 24h/7d/all; la pantalla estática requiere recarga y no hace polling. No se halló defecto de identidad, worker, persistencia o filtro temporal (protocolo, sección 15). **OE6.02 abierto; E5 no ejecutado; no se declara cobertura completa ni cumplimiento de E5.**

## 19. OE6.02 · Implementación local autorizada

**Estado.** Código de OE6.02 incorporado en `feature/oe6-gateway`, creada desde `main` en `3053872`; implementación base en `ca47428`. Se añadió una fixture QA ficticia propia del repositorio. Docker Desktop estuvo disponible y se levantó la pila. Un recorrido `GET` por Gateway devolvió HTTP 200 y produjo un resultado F03 v1.2/M02 en SQLite. No se conectaron Fermenta ni Inmobiliaria ni se accedió a producción. La validación queda **parcial**, no es cierre técnico: las pruebas integradas de fallos, saturación, autorización negativa y latencia comparativa no se ejecutaron. No iniciar OE6.03.

### Arquitectura añadida

```mermaid
flowchart LR
    C[Cliente local] -->|127.0.0.1:8081| G[Nginx Gateway]
    G -->|proxy HTTP normal| QA[Fixture QA ficticia]
    G -. subrequest autenticado; sin body/cabeceras .-> COL[Colector Python]
    COL -->|FIFO; máximo 128| R[(Redis autenticado; AOF)]
    W[Worker Python] --> R
    W -->|POST oe4.http.v1| F[FastAPI / F03 v1.2]
    COL --> DB[(SQLite observacional)]
    W --> DB
```

Compose conserva `web` e `inference`; agrega `observation-gateway`, `qa-app`, `observation-collector`, `observation-worker` y `observation-redis`. La publicación del Gateway es loopback (`127.0.0.1:8081`) mediante la red de entrada `oe6-entry`, necesaria para publicar el puerto de host; el Gateway también se conecta a `oe6-observation`, red privada para fixture y colector. Cola/colector/worker e inferencia/worker permanecen en redes privadas separadas; Redis no publica puertos. `inference` también permanece en la red previa `internal`, sin cambios de aplicación. Los componentes Python usan una sola imagen con comandos de colector y worker separados. La base `observations.sqlite` usa un volumen nuevo, independiente de `classification-history`.

### Autorización, minimización y contrato

- El Gateway inyecta una clave de integración de 256 bits configurada localmente y el colector la compara en tiempo constante. El token no se versiona. Una única integración `local-qa` es la configuración inicial; su revocación es manual mediante cambio del token y recreación de los servicios. Redis exige una contraseña independiente. No hay endpoint del colector, Redis ni worker publicado al host.
- En QA local se usa HTTP únicamente dentro de redes privadas y loopback. No hay recepción remota. Antes de una modalidad distribuida se requiere TLS y administración individual de identidades; esa modalidad no está habilitada.
- La corrección de enrutamiento fuerza `POST` en el subrequest y evita propagar sus argumentos URI a la ruta fija del colector. El colector valida la ruta por separado de la URI observada transmitida como metadato.
- Nginx usa `ngx_http_mirror_module` y enruta el flujo funcional solo a la fixture. El subrequest omite headers originales y body; transfiere method, URI original y metadatos de longitud/transferencia. El body se marca `not_captured`, y las solicitudes con body se excluyen. Cookies, Authorization y demás headers no se entregan al colector. El Gateway desactiva buffering de request hacia disco; logs de acceso desactivados.
- La allowlist experimental admite solo `GET`/`HEAD`, paths exactos `/` y `/products`, y parámetros enumerados `page`, `category=demo|fictional`, `sort=name|newest|price_asc|price_desc`. Se excluyen body, WebSocket, rutas/métodos/keys desconocidos, claves duplicadas, valores sensibles y excesos de límites. Es una fixture acotada, no una política general para SaaS.
- El colector genera la forma `oe4.http.v1` sin transformar los campos admitidos. Aplica los límites congelados 7 / 5 131 / 2 120 / 11 033 bytes por campo, 11 077 por solicitud y 70 558 por sobre. F03, preprocesamiento, contrato y datasets no se modificaron.
- El payload de cola solo contiene el sobre permitido, UUID aleatorio y timestamps. SQLite guarda integration ID, estado, predicción allowlist, identidad F03/M02/1.2/contrato, tiempos y códigos fijos. No tiene columnas de Path, Query, Body, headers, cookies, credenciales, IP ni PII. Directorio 0700, DB 0600, WAL y espera de lock de 500 ms.

### Cola, worker y continuidad

La cola Redis dedicada usa script Lua atómico para imponer FIFO. Su capacidad predeterminada es 128 pendientes y se puede reducir localmente mediante `OE6_QUEUE_CAPACITY` para una prueba controlada; esa configuración de capacidad reducida no fue ejecutada de forma integrada. Redis está configurado con autenticación, `noeviction`, máximo de memoria de 64 MiB, AOF y volumen propio. El worker llama al endpoint FastAPI existente con timeout de 3 s, valida identidad F03/M02/bundle 1.2/`oe4.http.v1` y persiste solo los campos permitidos. No reintenta una inferencia fallida; registra estado/código y contador. Al iniciar, convierte filas que quedaron `processing` en fallo contabilizado. Los errores de inferencia no se propagan a la respuesta empresarial. La caída del Gateway sí puede interrumpir el tráfico; no se afirma fail-open ante pérdida total del proxy.

El colector distingue y cuenta eventos elegibles/admitidos, rechazos de autenticación, exclusiones por regla, descartes por cola llena o no disponible, fallos de inferencia, respuestas inválidas e interrupciones del worker. Resultados operativos y eventos del Laboratorio permanecen segregados. No se añadió dashboard, retención automática, registro multiintegración ni control de acceso de usuarios; el alcance es una integración local autenticada.

### Validación y resultados

| Validación | Resultado |
|---|---|
| Pruebas del colector, autenticación, allowlist, minimización, saturación, persistencia, fallos de inferencia y validación de respuesta | **9 pruebas previamente aprobadas** con dobles. Se añadió y ejecutó por separado `test_event_counters_reconcile_deltas_across_admit_exclude_discard_and_reject`: aprobado. No se volvió a ejecutar el suite completo. |
| Sintaxis Python | `py_compile` aprobado en Python 3.12 y la imagen de colector basada en Python 3.13.15 se construyó. |
| Compose e imágenes | Compose se resolvió con secretos efímeros locales; las imágenes web, inference, Gateway y observación se construyeron. El stack se reanudó con imágenes/volúmenes existentes y luego se detuvo sin eliminar volúmenes. |
| Nginx | `nginx -t` aprobado tras corregir el enrutamiento del subrequest. |
| Huellas F03 | Modelo SHA-256 `9cd217efc969c059f326d03634ab52432f7fe7ce81aff419115e018983ff243f`; manifiesto `cb5cec214286628ea0323acba2f8cda0d34c93a77a52f968af12120e1b0afa20`, iguales a la línea base OE6.01. Ningún archivo `inference/models/F03` fue cambiado. |
| Recorrido Gateway → fixture → colector → Redis → worker → FastAPI → SQLite | Un `GET` ficticio devolvió HTTP 200 (218 bytes) y produjo una predicción `benign`, F03/M02, bundle 1.2, contrato `oe4.http.v1`. Los otros dos eventos exitosos del volumen provinieron de pruebas directas autorizadas al colector. |
| Estado persistido y contadores observados | En la consulta se registraron 3 eventos `succeeded`/`processed`, 3 `eligible`/`admitted` y 2 `receiver_calls` desde que se añadió ese contador. El volumen ya contenía pruebas directas anteriores; no se registró baseline de contadores, por lo que estas cifras no son una conciliación por delta. |
| Caída de inferencia; saturación con capacidad reducida; rechazo integrado de identidad | **Pendientes**. Las pruebas unitarias de esos componentes usan dobles y no sustituyen los escenarios integrados. |
| Conciliación determinista de contadores | La prueba con doble de cola verificó deltas para recepción, evento admitido, ruta excluida, cola llena y clave no autorizada. Es una prueba de componente; no representa conteos de un despliegue ni sustituye el baseline integrado. |
| Comparación F03 de fixtures funcionales completas frente a Body `not_captured` | **Sin resultado**. La primera llamada local al endpoint de inferencia devolvió `ConnectionRefusedError` al iniciar el contenedor; no se registraron predicciones para esa comparación. No se repitió en esta sesión. |
| Comparación 50+50 de latencia empresarial y demora observacional | **Pendiente**. No hay medición comparable con observación habilitada/deshabilitada. No se reutiliza MVP.05.04 ni se inicia E3–E5. |

**Reproducción pendiente de pruebas finales:** mantener `web/.env`; generar secretos efímeros independientes para `OE6_INTEGRATION_TOKEN` y `OE6_REDIS_PASSWORD`; reanudar con las imágenes existentes o reconstruir si cambió el código. Confirmar baseline de contadores y estados antes de cada caso; usar exclusivamente la fixture en loopback. Conservar volúmenes y no ejecutar `docker compose down -v` mientras haya evidencias.

**Limitaciones y dictamen.** El impedimento previo no fue Docker ni permisos: el daemon estuvo disponible y los servicios pudieron iniciarse. Las pruebas restantes de fallo/carga de red no se realizaron por una restricción de seguridad de la sesión de asistencia sobre operaciones de tráfico. La evaluación diferencial de salidas F03 para entradas completas y parciales no se completó: además del `ConnectionRefusedError` inicial, no se reportan resultados que caractericen posibles puntos ciegos del clasificador. No hay verificación integrada de continuidad ante inferencia caída, saturación o rechazo de una identidad no autorizada; tampoco baseline por delta ni latencia comparativa. La cobertura implementada se limita a method/path y query ausente/presente en la allowlist; Body permanece `not_captured` para eventos admitidos y las solicitudes con Body se excluyen. No se puede concluir suficiencia predictiva para Fermenta QA: mantener esa integración pendiente hasta una revisión metodológica y una evaluación de fidelidad autorizada. La indisponibilidad total previa a la admisión no puede contarse en SQLite; la clave individual tiene ciclo manual y no hay administración multiaplicación. **Dictamen: OE6.02 implementado con validación parcial; no cerrado.** No iniciar OE6.03.

## 20. OE6.02 · Validación funcional nativa de F03 v1.2

**Ejecución.** Evaluación local, aislada y sin red, mediante `src.inference.infer_http_json` y el cargador verificado `load_bundle`. Se utilizó la imagen existente `ml-security-center-inference:dev`, con el directorio del modelo montado en solo lectura. No se modificaron F03, su preprocesamiento, el contrato ni los datasets; tampoco se inició una integración con aplicaciones. Identidad comprobada: F03/M02, bundle 1.2, `oe4.http.v1`. Las huellas locales del modelo y manifiesto coincidieron con las registradas en la sección 19.

Las 12 entradas fueron fixtures sintéticas de operaciones empresariales ordinarias (consultas de catálogo e inventario, búsquedas, consultas de pedidos/reportes, registro ficticio, creación de pedido y actualización de productos/perfil/inventario). Cada entrada tuvo referencia funcional `benign`; no se incluyeron solicitudes de ataque ni se evaluaron condiciones de evasión. No se conservaron solicitudes individuales ni predicciones por fixture.

| Indicador agregado | Resultado |
|---|---:|
| Entradas evaluadas | 12 |
| Clasificaciones correctas (`benign`) | 12 (100 %) |
| Falsas alarmas (salida no benigna en fixture benigna) | 0 |
| Errores de procesamiento | 0 |
| Formato `method` + `path` solamente | 2 |
| Consulta HTTP presente | 4 |
| Consulta vacía | 1 |
| Cuerpo JSON presente | 5 |
| Campos Query/Body ausentes | Representados en los casos sin esos campos; los 12 incluyeron method y path presentes |
| Tiempo nativo por entrada, media / mediana | 1,6779 ms / 0,9702 ms |
| Tiempo nativo por entrada, mínimo / máximo observado | 0,8714 ms / 9,2874 ms |

El tiempo se midió alrededor de la función nativa completa `infer_http_json` e incluye validación/parsing del sobre, transformación del vectorizador y predicción. Son mediciones descriptivas de una sola corrida corta y secuencial; no representan únicamente el estimador, percentiles estables ni una comparación de latencia empresarial/observacional. La clasificación correcta se refiere exclusivamente a la referencia benigna de estas fixtures.

**Cobertura, limitaciones y dictamen de continuidad.** La cobertura confirma el procesamiento nativo de method/path, query HTTP presente/vacío/ausente y body JSON presente/ausente en ejemplos pequeños. No acredita cobertura exhaustiva de métodos, tamaños, distribuciones ni variaciones entre aplicaciones. Al ser un conjunto sintético pequeño de una sola clase, no estima sensibilidad para SQLi/XSS, precisión poblacional ni generalización a SaaS; tampoco mide el recorrido Gateway→aplicación ni el comportamiento en QA. Estas evidencias son simulaciones funcionales controladas, no tráfico empresarial observado. No se repitieron comprobaciones de infraestructura.

**Dictamen:** el resultado benigno observado es favorable dentro del alcance limitado de esta muestra. No basta para autorizar o concluir continuidad operativa hacia Fermenta QA: mantener Fermenta desconectada hasta completar la revisión metodológica y los criterios integrados pendientes de OE6.02 (fallo, saturación, autorización negativa y latencia comparativa), y acordar una evaluación QA autorizada que no altere F03 ni busque evadir el clasificador. OE6.02 permanece **abierto y no cerrado**; OE6.03 no se inicia. Esta adición documenta resultados agregados únicamente y no reemplaza las limitaciones históricas de la sección 19.

## 21. OE6.03 · Gestión segura de aplicaciones autorizadas

**Alcance ejecutado.** Se incorporó un plano administrativo local para registrar alias de aplicaciones autorizadas, crear identidades independientes y revocables, consultar agregados segregados por integración y dejar trazabilidad de altas y cambios de estado. Se mantuvo el colector, el almacenamiento SQLite y el Gateway existentes. No se añadieron campos de observación HTTP ni se conectaron Fermenta, Inmobiliaria u otra aplicación externa.

### Funcionalidad y controles

- El Dashboard enlaza a una sección protegida de Aplicaciones. La administración utiliza una sesión autenticada con hash bcrypt configurado fuera del repositorio, regeneración/invalidez de sesión, CSRF en formularios y limitación local de intentos de acceso. El puerto web de Compose continúa publicado solo en loopback.
- El servicio web se comunica con el API administrativo del colector mediante una red Docker interna dedicada y un secreto `OE6_ADMIN_API_TOKEN` independiente. El colector exige el secreto en tiempo constante. No se publica el puerto administrativo al host.
- El alta exige confirmación explícita de autorización y un alias sin datos personales. Cada alta genera una clave aleatoria de 256 bits. Se muestra una sola vez al administrador; el repositorio guarda únicamente SHA-256 de la clave, nunca el valor en claro. La respuesta de listado no incluye claves ni hashes.
- Cada solicitud elegible queda asociada al ID que inyecta el Gateway junto con su identidad. El colector comprueba ID, hash y estado activo antes de admitirla. El estado puede pasar entre `active` e `inactive`; `revoked` es terminal. Un estado inactivo o revocado rechaza la identidad y no admite eventos.
- El resumen segregado informa estado de integración, observaciones persistidas, clasificaciones exitosas, errores y hora de última observación. La disponibilidad mostrada es **habilitación administrativa de la integración**, no una sonda de disponibilidad del SaaS. La auditoría conserva ID, actor técnico fijo `local-admin`, acción, fecha y transición de estado; no registra claves ni contenido HTTP.
- Las filas históricas sin registro de aplicación se conservan y aparecen como integraciones inactivas, sin asignarles credenciales ni reactivarlas automáticamente. Los volúmenes y resultados existentes no se eliminan.
- Si no hay identidad configurada en el Gateway, se usa `unconfigured` con una clave ficticia fija que no existe en el registro; el colector rechaza esos eventos. Para iniciar la interfaz de administración solo se deben configurar fuera del repositorio `OE6_ADMIN_API_TOKEN` (64 dígitos hexadecimales aleatorios), `OE6_ADMIN_PASSWORD_HASH` (hash bcrypt de una frase de acceso local robusta; si se usa el `.env` de Compose, guardar el hash entre comillas simples) y el secreto Redis ya requerido. El ID y la clave de integración del Gateway quedan vacíos al inicio. Tras un alta, la clave se copia al gestor local de secretos y se configura junto con su ID en `OE6_INTEGRATION_TOKEN` y `OE6_INTEGRATION_ID` solo cuando exista autorización para esa conexión. No almacenar ningún valor secreto en Git.

### Pruebas locales y resultados

| Evidencia | Resultado |
|---|---|
| Pruebas de funcionalidad web (PHPUnit) | **37 aprobadas, 563 aserciones**. Incluyen acceso anónimo, contraseñas válidas e inválidas, validación de alias/confirmación, vista de agregados, envío del secreto administrativo y operación de cambio de estado con API simulado. |
| Pruebas del colector (HTTP local, SQLite temporal, datos ficticios) | **12 aprobadas**. Verifican rechazo de clave administrativa incorrecta, alta autorizada, almacenamiento hash-only, segregación de eventos de dos integraciones, agregados, rechazo por revocación e irreversibilidad de revocación. Las pruebas existentes de observación y worker permanecieron aprobadas. |
| Integridad de almacenamiento | Las pruebas consultaron solo agregados y hashes; no encontraron claves en listados. El permiso SQLite continúa en 0600 y el directorio observacional en 0700. |
| Infraestructura modificada | `docker compose config --quiet`, compilación de imágenes del colector y Gateway, `nginx -t` (permisos del config generado: 0600), `npm run build`, `py_compile`, `sh -n`, `vendor/bin/pint --dirty --format agent` y `git diff --check`: **aprobados**. Vite indicó que `fontaine` es opcional para fallback de fuentes; el build terminó correctamente y no se añadió dependencia. |
| Prueba completa web↔colector en Compose | **No ejecutada**. Las llamadas web se probaron con cliente HTTP simulado; el plano administrativo del colector se probó localmente contra su servidor de pruebas y SQLite temporal. No se repitieron comprobaciones históricas de infraestructura. |
| Aplicaciones autorizadas conectadas | **Ninguna**. Fermenta e Inmobiliaria permanecen desconectadas; tampoco se capturó tráfico real ni se añadieron datos experimentales de negocio. |

### Limitaciones y dictamen

La administración ofrece identidades múltiples y el colector puede segregar resultados por ID, pero el Compose mantiene un único Gateway parametrizado: aún no se ejecutó un despliegue paralelo con varios Gateway, uno por aplicación. El actor de auditoría es un seudónimo compartido; no existen cuentas individuales, roles, flujo de aprobación documental, rotación automática, ni TLS entre servicios Docker locales. La autorización se registra como confirmación del administrador, no como validación externa del acuerdo. El resumen cuenta eventos que alcanzaron persistencia; exclusiones previas a la admisión no se asignan a una aplicación. La “disponibilidad” no mide salud remota.

**Dictamen OE6.03:** las funciones administrativas y los controles de identidad quedan implementados y acreditados por pruebas locales con dobles y fixtures ficticias; resta la verificación integrada del recorrido web↔colector bajo Compose y cualquier evaluación QA autorizada posterior. No se concede continuidad a Fermenta ni Inmobiliaria en esta actividad. **OE6.02 se mantiene en validación parcial y abierto**, conforme a las secciones 19–20; no se modificaron el modelo, contrato ni datasets. OE6.04 no se inicia.

## 22. OE6.03 · Validación integrada y preparación empresarial

**Evidencia:** `OE603-INT-20261207`, ejecutada el 7 de diciembre de 2026 sobre `feature/oe6-gateway`, base `b5fb9c4`. [Resumen agregado versionado](../reports/oe6/oe603_integracion_20261207.json). Esta ejecución completa la verificación local pendiente de web↔colector de la sección 21; conserva sus resultados históricos y no declara cerrado OE6.02.

### Entorno y procedimiento realizado

1. El primer intento encontró Docker Desktop detenido (endpoint `dockerDesktopLinuxEngine` inexistente). Se inició el motor local y se recuperó la integración WSL; no fue un bloqueo permanente. Compose se levantó con las imágenes del workspace, secretos aleatorios de prueba y hash bcrypt en archivos temporales externos con permisos 0600. Se desactivó `APP_DEBUG` mediante una sobreescritura temporal; Compose utilizó `web/.env` sin que se inspeccionara su contenido ni se alterara el archivo. Se conservaron los volúmenes existentes y los endpoints de host en loopback.
2. Un cliente HTTP automatizado utilizó los formularios HTML administrativos reales con cookie de sesión y CSRF: acceso anónimo, intento con contraseña ficticia incorrecta, ingreso válido y dos altas autorizadas (`OE603 Integrada Ficticia A/B`). El servicio web llamó al API real del colector dentro de Compose; no se usaron dobles ni escrituras directas para registrar aplicaciones o resultados. Las dos aplicaciones comenzaron con cero observaciones. Las claves de un solo vistazo se retuvieron solo en archivos temporales externos y no aparecieron en el listado posterior.
3. Desde el contenedor colector se enviaron sobres de metadatos ficticios por el endpoint existente `POST /v1/observations`, con identidades individuales: dos eventos para A y uno para B. Los campos admitidos fueron `GET`, `/products`, query `category=fictional`, sin body capturado. Se rechazó una combinación de ID de A con clave de B. Los eventos pasaron por Redis, worker e inferencia real, sin cambiar la allowlist ni el contrato.
4. Se revocó A mediante su formulario administrativo. Se intentó un evento más con su identidad original y se rechazó; se admitieron otros dos de B. Se consultó el HTML de Aplicaciones y se conciliaron sus agregados con SQLite. La consulta verificó también identidad F03/M02/1.2/`oe4.http.v1` y correspondencia del hash de las credenciales, sin divulgarlo.
5. Se revocó B al terminar y se cerró la sesión administrativa. El acceso posterior volvió al ingreso. Se preservaron los resultados y las cuatro entradas de auditoría (dos altas y dos revocaciones); se retiraron los contenedores de prueba sin eliminar volúmenes y se eliminaron los archivos temporales con secretos.

### Resultados integrados

| Comprobación | Evidencia observada |
|---|---|
| Dashboard → colector | Dos altas y consultas reales desde la interfaz HTML; agregados recibidos y renderizados. |
| Acceso administrativo | Anónimo redirigido al ingreso; contraseña incorrecta rechazada; sesión válida permitió operar. API administrativo sin secreto: HTTP 401. |
| Identidad individual | ID de A con clave de B: HTTP 401; no se admitió el evento. |
| Revocación efectiva | A revocada por interfaz: HTTP 401 con su clave original; su total permaneció en 2. B siguió admitiendo dos eventos. |
| A, antes/después de revocar | 2 observaciones, 2 clasificaciones `benign`, 0 errores; estado final `revoked`. |
| B, antes/después de revocar A | Pasó de 1 a 3 observaciones/clasificaciones `benign`, 0 errores. Se revocó B durante la limpieza. |
| Conciliación por delta | 7 llamadas al receptor = 5 eventos elegibles/admitidos/procesados + 2 rechazos de identidad. Cada fase tuvo baseline de contadores; se excluyeron los totales históricos del volumen. |
| Dashboard y segregación | Las tarjetas de A/B mostraron respectivamente 2/3 observaciones y clasificaciones, con 0 errores; coincidieron con SQLite. Una identidad revocada conservó sus resultados históricos. |
| Integridad predictiva | Los cinco resultados portaron F03/M02/bundle 1.2/contrato vigente. Modelo y manifiesto mantuvieron las huellas de la sección 19. |
| Terminología | Se reemplazó «Disponibilidad integración» por **«Habilitación de integración»** y se aclaró que no mide disponibilidad ni salud del SaaS. El campo interno `availability` se conserva por compatibilidad; solo expresa habilitación. |

No se repitieron suites históricas, benchmarks, pruebas de caída ni saturación. La verificación nueva fue el recorrido integrado con formularios reales y eventos ficticios explícitos. La compilación de la pila fue necesaria para desplegar el workspace; no se presenta como nueva acreditación predictiva. El HTML renderizado verificó el cambio de denominación; el cierre incluyó `git diff --check` e integridad de artefactos.

### Requisitos concretos para una futura incorporación de Fermenta QA

| Requisito previo | Evidencia necesaria para decidir incorporación |
|---|---|
| Autorización y alcance | El tesista debe fijar responsable, instancia QA, alias, versión/commit de Fermenta, operaciones permitidas, ventana y criterio de interrupción; el asesor valida su alineación metodológica. No autoriza producción. |
| Entorno reproducible | QA aislado, dependencias locales/controladas y datos ficticios restaurables, sin PII, cuentas reales ni servicios empresariales externos. Registrar versión, estado inicial y recursos de la corrida. |
| Compatibilidad de observación | Inventariar methods/paths/query/body de los flujos seleccionados. La allowlist actual solo admite GET/HEAD, `/` y `/products` con parámetros enumerados; excluye bodies y marca Body `not_captured`. Por tanto no acredita pedidos, POS o Livewire de Fermenta. Cualquier ampliación de captura/allowlist requiere una actividad expresamente autorizada posterior y evaluación de minimización/fidelidad; no se realiza aquí. |
| Identidad y secretos | Registrar una aplicación exclusiva de QA, custodiar la clave de un solo vistazo fuera de Git y configurar ID/clave del Gateway de esa instancia. Acreditar autenticación, revocación y segregación con baseline por aplicación antes de usarla. No reutilizar identidades temporales revocadas de esta corrida. |
| Topología y transporte | Definir el Gateway de Fermenta sin dirigirle tráfico todavía. Conservar redes internas y loopback si es un único host; antes de comunicar hosts distintos se requiere TLS y gestión de identidades adecuada al despliegue. Este ensayo no habilita recepción remota. |
| Pendientes operativos de OE6.02 | Completar evidencia integrada de inferencia indisponible, saturación, continuidad empresarial, latencia habilitada/deshabilitada y fidelidad de representación. La evidencia de autenticación directa de esta sección no sustituye esos escenarios ni demuestra dos Gateway simultáneos. |
| Diseño experimental | Prefijar flujos funcionales, denominadores, agrupaciones, referencia benigna y tratamiento de errores/exclusiones. Mantener separado rendimiento predictivo, admisión y latencia. No ajustar F03 con datos de QA ni abrir datasets históricos para esta incorporación. |
| Operación y cierre | Acordar custodia/retención de agregados y auditoría, administración local por el actor compartido y procedimiento de revocación y retirada conservando evidencias. Si se exigen cuentas/roles individuales, resolverlo antes de habilitar ese escenario. |

**Limitaciones.** Los cinco eventos repiten una fixture benigna y no son una muestra independiente de operaciones empresariales: no se estima una tasa poblacional de falsas alarmas ni capacidad ante SQLi/XSS. El cliente utilizó formularios HTTP reales, pero no se evaluó JavaScript ni se realizó inspección visual de navegador. El ingreso fue explícito al colector, sin captura de tráfico empresarial ni dos Gateway simultáneos. No hubo prueba de disponibilidad remota, fallos o rendimiento. Subsisten el actor administrativo compartido y las restricciones de body/allowlist; Fermenta e Inmobiliaria permanecen desconectadas.

**Dictamen técnico.** Recorrido integrado local de OE6.03 **acreditado dentro del alcance ejecutado**: administración autenticada, identidades individuales, rechazo por revocación, procesamiento real y segregación/visualización de agregados. Preparación empresarial **condicionada** a los requisitos anteriores y a los pendientes visibles de OE6.02, que permanece parcial y abierto. No se declara aptitud para todos los flujos de Fermenta ni se inicia OE6.04. El tesista conserva la decisión de continuidad y el asesor su validación metodológica.

## 23. OE6.04 · Preparación autorizada del caso Fermenta QA

**Autorización y versión.** El tesista confirmó expresamente preparar una copia QA aislada de `~/projects/Fermenta` en `fb7e385b4451a2ef5887d2fb9f2941d3ab2c6789`, excluyendo sus cambios locales preexistentes. Esa autorización habilita solo la preparación descrita aquí; no el experimento definitivo E3–E5. No se utilizó la versión diferente de `Fermenta-Laboratorio-Seguridad`.

[Protocolo reproducible y requisitos](OE6_Fermenta_QA_Protocolo.md) · [Resumen agregado](../reports/oe6/oe604_fermenta_preparacion.json) · [Fixtures explícitas](../benchmarks/fermenta_qa/fixtures.json) · [Preparación/restauración](../benchmarks/fermenta_qa/prepare.py).

| Preparación | Estado y evidencia |
|---|---|
| Fuente y entorno | Archivo Git del commit fijado, sin cambios de negocio. Copia en `/tmp/opencode/fermenta-qa-fb7e385`, runtime sin red ni puertos. Laravel 12.64.0, Livewire 3.6.4, PHP 8.3.37, PHPUnit 11.5.56. |
| Datos ficticios | Base SQLite nueva: empresa y MAIN, cuenta técnica, cliente y dos productos. Stocks iniciales 100/50, sin pedidos ni ventas iniciales. Helpers originales; sin `DatabaseSeeder`, bases operativas ni secretos de Fermenta. |
| Restauración | Baseline 0600 con huella local; restauración verificada tras cambio ficticio de control. Inicializador externo transaccional y con guardas de entorno/ruta. |
| Funcionalidad | **12 pruebas seleccionadas, 44 aserciones, 0 fallos/errores** en productos, clientes, pedidos, ventas/POS, inventario y consultas. El primer bloque de PHPUnit informó 33 deprecaciones de la suite original. Son pruebas de Actions/componentes/consultas, no un despliegue HTTP empresarial equivalente ni una campaña predictiva. |
| Entradas explícitas | **12/12 sobres válidos** `oe4.http.v1`: 6 GET y 6 POST, seis proyecciones JSON de updates/calls de Livewire. Datos declarados sintéticos; no capturados. Sin snapshots, cookies, CSRF ni credenciales. No son mensajes Livewire completos ni transacciones cuya fidelidad esté acreditada. |
| Perfil observacional | Inspección estática del código existente: **0/12 elegibles**, seis paths excluidos y seis bodies no capturados. No se enviaron eventos ni se amplió la captura/allowlist. |
| Identidad exclusiva | `Fermenta QA fb7e385`, `int_81505426fff04eb79888f7a46a528af9`, **inactive**, 0 observaciones/clasificaciones/errores. Clave solo en archivo local externo 0600; custodia temporal que requiere traslado al gestor de secretos antes de campaña. Sin configurar Gateway. |
| Infraestructura y cierre | Solo se inició colector/Redis para aprovisionar la identidad y se retiraron sus contenedores conservando volúmenes. Pruebas Fermenta en contenedores efímeros sin red. F03 no se cargó ni ejecutó. No se repitió OE6.03. |

**Incidencias de preparación resueltas.** Se corrigieron únicamente los scripts externos de fixture: el proceso de consola necesitaba un HOME temporal escribible y el campo de cuenta correcto es `username`. Se descartó la baseline parcial del intento fallido; el inicializador final captura errores, comprueba conteos y crea datos en transacción. No se corrigió ni alteró la lógica empresarial.

**Protocolo.** El documento vinculado fija fuente, locks y datos de partida, mapea módulos/pruebas, declara los sobres antes de inferir, separa funcionalidad de clasificación y rendimiento, define conteos/FAR/cobertura/errores y cuantiles, y exige resultados segregados por integración/campaña fuera del contrato. La futura evaluación explícita no interceptará ni duplicará tráfico y no sustituye el mecanismo de captura requerido para E5. Tamaño muestral, agrupaciones, repeticiones, concurrencia, calentamiento, orden, presupuestos, umbrales y retención siguen pendientes de ratificación del tesista y validación metodológica del asesor.

**Pendientes y dictamen de preparación.** Versión autorizada, QA headless ficticio/restaurable, flujos seleccionados, fixtures y una identidad inactiva quedan preparados de forma reproducible. **Preparación parcial; no listo para E3–E5.** Falta la topología QA equivalente a empresa y su validación HTTP/cliente completo, resolver elegibilidad/fidelidad y la asociación persistente de una campaña explícita sin ampliar captura en esta actividad, y completar los criterios operativos pendientes de OE6.02. La muestra sintética pequeña no estima generalización ni rendimiento predictivo. Fermenta permanece sin conexión al observador, Inmobiliaria no se incorpora y **OE6.02 continúa abierto**. F03, su preprocesamiento, contrato y datasets se mantienen íntegros.

## 24. OE6.04 · Validación funcional HTTP empresarial y evaluación nativa

**Base:** `3821e11`, Fermenta `fb7e385`, autorización expresa para QA y entradas ficticias. [Protocolo actualizado v1.1](OE6_Fermenta_QA_Protocolo.md#8-validación-http-empresarial-y-evaluación-nativa-independiente) · [Resumen agregado](../reports/oe6/oe604_fermenta_validacion_20261207.json). Las evidencias preparatorias de la sección 23 y su JSON se conservan como históricas.

### Canal funcional HTTP

Se reutilizó la copia autorizada y la receta ficticia, conservando la baseline SQLite acreditada. La topología nueva **Nginx/PHP-FPM/MySQL/Redis/worker/Reverb** se ejecutó en red Docker interna, sin puertos publicados, producción ni Gateway ML. Versiones observadas: PHP 8.2.33, MySQL 8.0.46, Redis 7.4.11, Nginx 1.31.4, con Laravel 12.64.0 y Livewire 3.6.4 del lock. Se verificaron los requisitos de plataforma y se construyeron assets sin actualizar dependencias. Es representativa para los flujos probados; no demuestra equivalencia exhaustiva con producción.

Con `APP_ENV=qa`, el cliente realizó login HTTP real, mantuvo sesión/CSRF y reutilizó los snapshots firmados originales sin alterarlos. Las credenciales y el protocolo completo permanecieron en memoria del cliente, sin almacenamiento ni transferencia a F03. **Seis flujos con postcondiciones verificadas en MySQL:** edición de producto, actualización de cliente, creación de pedido, ajuste de stock, venta/POS confirmada y pagada, y consulta de cuentas por cobrar. La conciliación confirmó pedido de 20, venta de 10, stock `100 + 2 − 1 = 101`, dos movimientos y cero jobs fallidos. Worker y Reverb estuvieron activos; la entrega WebSocket no se evaluó.

Los tramos exitosos tuvieron 25 respuestas terminales HTTP 200 (10 GET y 15 POST, incluidos prerrequisitos de ingreso); se excluyen redirecciones intermedias e intentos preparatorios fallidos y **no se declara disponibilidad ni una campaña sin incidencias**. Se preservan tres hallazgos: configuración FCM/VAPID inicialmente ausente (500, resuelto solo con configuración), edición de producto sin proveedor rechazada por MySQL estricto (1366, no corregida en Fermenta; fixture completada con proveedor ficticio), y ajustes del cliente al alias de modal/parámetros de eventos. El producto ya guardado antes del fallo de decodificación se verificó en MySQL sin repetirlo. `npm ci` notificó seis avisos de dependencias; se mantuvo el lock y no se inició investigación de vulnerabilidades.

### Canal predictivo explícito independiente

Una pasada nativa de las **doce fixtures congeladas**, hash `cd4e3c43…ceac9c25`, con `load_bundle` e `infer_http_json`, sin modificar F03/preprocesamiento ni comparar variantes:

| Indicador | Resultado |
|---|---:|
| Planificadas/evaluadas/clasificadas | 12 / 12 / 12 |
| Coincidencias `benign` | 12 |
| Falsas alarmas / errores de procesamiento | 0 / 0 |
| FAR observada | 0/12 (0 % solo en esta muestra) |
| Tiempo nativo medio / mediano | 1,7446 / 1,0568 ms |
| Mínimo / máximo / p95 de rango más próximo | 0,8973 / 9,0465 / 9,0465 ms |

Se midió parser + transformación + predicción, con primera inferencia incluida y carga del bundle excluida; sin calentamiento ni repeticiones. Son métricas descriptivas de N=12, no un SLO ni latencia empresarial. Las seis proyecciones JSON continúan sin ser mensajes Livewire completos; la validación HTTP no demuestra su fidelidad transaccional ni independencia estadística. No se publicaron salidas por caso. El perfil observacional conserva la exclusión histórica **0/12 elegibles**; no se repitió esa comprobación ni se amplió captura.

### Custodia, cierre y viabilidad experimental

Al no disponer de un gestor de secretos autorizado ni uso observacional inmediato, se **revocó** `int_81505426fff04eb79888f7a46a528af9` mediante el API existente. Estado y conteos comprobados: `revoked`, cero observaciones/clasificaciones/errores. Se eliminó su archivo temporal de clave; no se afirma haber implementado un gestor. La evaluación nativa se registra como evidencia externa asociada al caso de estudio, no como resultados de esa integración en el Dashboard.

Se retiró la topología HTTP temporal con su volumen MySQL ficticio nuevo, tras guardar los agregados. La baseline SQLite previa, los volúmenes históricos de ML Security Center y los cambios locales preexistentes de Fermenta se conservaron. Los secretos de sesión se eliminaron. No se repitieron las pruebas acreditadas de OE6.03 ni las pruebas headless previas.

**Dictamen:** topología local representativa y flujos HTTP seleccionados acreditados con las condiciones e incidencias descritas; comportamiento benigno de F03 favorable únicamente sobre las entradas explícitas sintéticas. **E3–E5 aún no son viables como experimento definitivo**: faltan fidelidad/elegibilidad, criterios operativos abiertos de OE6.02, diseño y presupuestos ratificados, custodia/identidad de campaña y segregación persistente de la evaluación explícita. No se midió sobrecarga empresarial, degradación ni comportamiento visual completo. **OE6.02 sigue abierto**, Fermenta no se conectó al observador e Inmobiliaria no se incorporó.

## 25. OE6.04 · Evaluación operativa preliminar simultánea

**Base:** `d051323`, Fermenta `fb7e385`. [Protocolo v1.2, sección 9](OE6_Fermenta_QA_Protocolo.md#9-evaluación-operativa-preliminar-ejecución-simultánea-ab) · [Plan preespecificado](../benchmarks/fermenta_qa/operational_plan.json) · [Comparación inicial](../reports/oe6/oe604_operacion_preliminar_20261207.json) · [Repetición instrumentada](../reports/oe6/oe604_operacion_recursos_20261207.json). Se reutilizaron los seis flujos como carga de medición, no como una nueva auditoría funcional.

### Modalidades, comparabilidad y límites de captura

Las dos pilas permanecieron encendidas: seis servicios Fermenta (Nginx, PHP-FPM, MySQL, Redis, worker, Reverb) y cinco de ML Security Center (web, inferencia, colector, Redis y worker). La interfaz web ML mantuvo loopback y Fermenta no publicó puertos. Solo el cliente experimental unió ambas redes privadas; no se inició el Gateway ML ni se copió tráfico empresarial.

- **A:** seis flujos legítimos, sin eventos al colector.
- **B:** los mismos flujos con dos sondas explícitas por flujo, un emisor serial independiente. Sonda reutilizada de OE6.03: `GET /products?category=fictional`, longitud observada 0, sin contenido procedente de Fermenta.
- Por ejecución: calentamiento B excluido, luego **A–B–B–A**, dos corridas por modalidad, concurrencia empresarial 1, emisor 1, pausas de 0,5 s y drenaje máximo 20 s. Antes de cada corrida se restauró el mismo snapshot MySQL y se vació solo el Redis QA de Fermenta. No se reinició F03 ni se borraron evidencias ML entre modalidades.

Los modelos, contrato, exclusiones y doce proyecciones anteriores permanecieron intactos. Estas proyecciones continúan fuera de la elegibilidad del colector; las sondas no son una representación de los flujos de Fermenta. El hecho de registrarlas con una identidad del caso de estudio no las convierte en solicitudes empresariales observadas ni en monitorización transparente.

### Resultados iniciales y conciliación

| Indicador | A | B |
|---|---:|---:|
| Corridas / ejecuciones de flujo | 2 / 12 | 2 / 12 |
| Medidas cliente de `get/update`, sin login | 38 | 38 |
| Media / mediana empresarial, ms | 62,0878 / 57,5542 | 63,1037 / 60,3860 |
| p95 descriptivo, ms | 102,6469 | 113,1250 |
| Errores empresariales / inconsistencias | 0 / 0 | 0 / 0 |
| Sondas admitidas/procesadas medidas | 0 / 0 | 24 / 24 |
| Fallos, descartes o pendientes medidos | 0 | 0 |

La diferencia descriptiva fue +1,0159 ms de media (+1,636 %) y +10,4781 ms de p95. Con dos corridas y medidas correlacionadas dentro de los mismos flujos, no se estima sobrecarga causal ni se aprueba un SLO. Se incluyen lectura y procesamiento local del cliente, no solo servidor. Las verificaciones originales de estado confirmaron producto/cliente actualizados, pedido/venta correctos, stock 101, dos movimientos y cero jobs fallidos en cada corrida.

En B, 24 respuestas 202 coincidieron con deltas 24 de elegibles, admitidos y procesados, y 24 filas `succeeded`, todas `benign`. Otras 12 sondas de calentamiento se excluyeron de las métricas. La demora registrada `observation_ms` fue media **109,9017 ms**, mediana 92,1560 y p95 206,4260; cola media 52,9972 ms e inferencia informada por servicio media 1,6158 ms. La demora del worker empieza en `accepted_at` y se calcula antes de la escritura final; no es tiempo desde una solicitud empresarial ni disponibilidad del Dashboard. Veintidós de los 24 intervalos registrados de evento se solaparon con ventanas de flujo, sin demostrar coincidencia exacta de CPU.

### Recursos, incidencia de instrumentación y repetición separada

El primer archivo no acredita recursos: el lector rechazó el JSON con secuencias ANSI de Docker. Se conservó esa evidencia y se corrigió solo la lectura de telemetría, comprobándola en un contenedor auxiliar aislado. Para completar el requisito afectado se repitió el mismo plan con otra identidad, **sin sobrescribir ni agrupar las ejecuciones** y sin seleccionar por latencia.

La repetición capturó los once servicios en ambas modalidades: 22 lecturas CLI por servicio en A y 17 en B, 429 lecturas seleccionadas por ventana, sin errores de decodificación. Motor Docker de 12 CPU lógicas y 10.427.711.488 bytes; no se reservó hardware exclusivo. Son lecturas de CPU/memoria de Docker (memoria con caché descontada, no RSS), potencialmente correlacionadas por refresco/intervalo. El generador y las herramientas no se midieron como parte de los servicios.

| Servicio | CPU media A / B, % Docker | Memoria máxima muestreada A / B, MiB |
|---|---:|---:|
| PHP-FPM Fermenta | 37,1173 / 21,8094 | 82,66 / 83,16 |
| MySQL Fermenta | 17,0200 / 5,1553 | 530,70 / 503,60 |
| Inferencia F03 | 0,3541 / 4,6418 | 104,60 / 104,90 |
| Colector ML | 13,8009 / 4,1194 | 34,24 / 25,61 |
| Worker ML | 0,0155 / 0,7494 | 24,85 / 25,52 |

Las demás lecturas constan en el JSON. La repetición tuvo cero errores/inconsistencias y otros 24 eventos medidos procesados, más 12 de calentamiento. Sus medias HTTP fueron **121,8907 ms A y 60,3169 ms B**; p95 383,1848 y 106,6931. La última corrida A presentó un máximo de **1.281,1124 ms** que se mantuvo, sin atribuirlo a una causa no verificada. No se afirma una mejora por procesar sondas: la variación entre ejecuciones impide interpretar causalmente las diferencias. Su demora media de sonda fue 107,6229 ms, p95 167,2070.

### Cierre y dictamen

Se conservaron 36 resultados por identidad (24 medidos + 12 de calentamiento): `int_4c70bdb946e34063b6b4f3e5e0b35bfd` y `int_fbd92e7f7c2f437aadd2b097f9c2a72a`, **ambas revocadas**. Las 72 filas de resultado, sin solicitudes, siguen segregadas en SQLite; no se convierten en 72 muestras predictivas independientes. La consulta final del volumen en solo lectura confirmó 36 `succeeded` por identidad y ambos estados `revoked`. Se retiraron contenedores, redes, volúmenes MySQL QA nuevos y secretos/dumps temporales; se verificó la conservación de volúmenes históricos, F03 y cambios locales de Fermenta. Los scripts no eliminaron la baseline SQLite, pero una inspección posterior encontró `/tmp/opencode` vacío, sin causa determinada aquí: no se acredita la persistencia de esa copia/baseline temporal y debe recrearse antes de otra corrida. Los informes versionados y los volúmenes Docker históricos permanecen; no se repitió la evaluación para reponer temporales.

**Dictamen técnico:** coexistencia y continuidad nominal de los seis flujos acreditadas para esta carga pequeña, con sondas explícitas conciliadas y evidencia preliminar de recursos en la repetición. No hubo estrés, captura de tráfico, monitorización transparente ni evaluación nueva de cobertura predictiva empresarial. El tamaño, variabilidad, instrumentación y alcance de sondas impiden aprobar presupuestos de sobrecarga, inferir causalidad o generalizar. **OE6.02 continúa abierto; E3–E5 no se declaran ejecutados**, y siguen pendientes fidelidad/elegibilidad, degradación, diseño definitivo y criterios ratificados por el tesista/asesor. Inmobiliaria no se incorporó.

## 26. OE6.04 · Preparación de la colección predictiva benigna

**Base:** `a619db0`, Fermenta `fb7e385`. [Protocolo v1.3, sección 10](OE6_Fermenta_QA_Protocolo.md#10-preparación-y-congelación-de-la-colección-predictiva-benigna) · [Colección](../benchmarks/fermenta_qa/benign_v1/collection.json) · [Congelación y auditoría](../benchmarks/fermenta_qa/benign_v1/freeze.json). Versión `oe604.fermenta.benign.bank.v1`, SHA-256 **`85c125533c46a42cf74d5a15d0b7523d4b20a4b2097dfdfd3a646143d2b65ce8`**.

### Población, tamaño y distribución

Se definió un banco finito intencional de predictores declarados para operaciones legítimas de los seis flujos QA, no una muestra de tráfico productivo. Cada unidad incluye intención, contexto ficticio, permisos/precondiciones, resultado esperado, referencia benigna previa a predicciones, anclaje de código y un sobre `oe4.http.v1`. Se excluyen datos personales/credenciales/transporte de sesión, ataques/evasión, otros módulos/versiones, duplicados, entradas ya evaluadas y variaciones repetitivas de la misma intención.

Se redactaron **36 candidatos explícitos, sin multiplicar las doce fixtures previas**, y se congelaron **34 entradas únicas**. El límite de 300 fue un presupuesto, no una cuota para rellenar. Este tamaño describe el catálogo revisado de esta versión, no un máximo exhaustivo del dominio ni una suficiencia confirmatoria.

| Familia | Incluidos | Grupos de componente/contexto |
|---|---:|---:|
| Productos | 6 | 2 |
| Clientes | 5 | 1 |
| Pedidos | 6 | 1 |
| Ventas/POS | 7 | 1 |
| Inventario | 5 | 2 |
| Consultas | 5 | 1 |
| **Total** | **34** | **8** |

Formatos: **11 GET con query, 1 GET sin query y 22 POST con proyección JSON**. Se revisaron búsquedas/filtros, precios, unidades/conversión, stock mínimo, estados de wizard, descuentos, carrito, confirmación al contado, auditoría, conteo/disminución/apertura de stock y consultas financieras. La familia clientes se limita a controles de listado para excluir identidad personal. Los JSON no contienen snapshots, checksum, memo ni CSRF, y no son mensajes Livewire completos ni replayables.

### Referencia, duplicados y dependencias

La referencia `benign` se asignó por diseño/revisión estática de operaciones y precondiciones ordinarias, independiente de predicciones y de HTTP 200. El manifiesto conserva huellas de diez archivos leídos del commit fijado con `git show`, sin alterar los cambios locales. **Los escenarios nuevos no se ejecutaron individualmente**; la acreditación histórica de seis flujos no se trasladó como si fueran 34 pruebas nuevas aprobadas. La ratificación funcional del tesista y la validación metodológica del asesor siguen pendientes antes de inferir.

Dos candidatos legítimos de `resetFilters` (inventario `FQB-I06` y consultas `FQB-Q06`) se mapearon a `FQB-C05`: sus predictores proyectados son idénticos. Se excluyeron del denominador como entradas nuevas, no por resultados del modelo. Los 34 incluidos son distintos en bytes de predictores y tras normalizar query/estructura JSON para auditoría; no colisionan con las doce fixtures previamente evaluadas. La normalización de auditoría no cambia los datos congelados ni el preprocesamiento de F03.

Se identificaron **6 familias, 8 grupos de componente/contexto, 33 plantillas estructurales y 1 aplicación/versión**. Los ordenamientos de clientes y saldos comparten plantilla, y los 22 JSON comparten ruta/formato. Estas agrupaciones no acreditan independencia; `effective_sample_size` queda `null`. No se calcularon colisiones vectorizadas ni correlación de errores, porque no se cargó el modelo.

### Justificación estadística, congelación y dictamen

El alcance admisible es una futura FAR **descriptiva del banco finito**, con errores/pendientes y cobertura sobre 34 visibles, además de estratos por familia/formato. No hay base para aplicar una cota binomial poblacional o afirmar FAR <1 %. El presupuesto teórico de 299 observaciones con cero alarmas para una cota unilateral del 95 % <1 % exige condiciones IID que aquí no están establecidas. Repeticiones, nuevos IDs o sondas operativas no convierten este banco en esa muestra. Cualquier objetivo poblacional requiere un diseño adicional ratificado, sin modificar unilateralmente los objetivos científicos aprobados.

El constructor y sus huellas, los 34 sobres y los anclajes de fuente quedaron congelados como `frozen_for_review_before_inference`. El verificador detecta cambios de datos/constructor/fuentes y rehúsa sobrescribir el directorio. Se aprobaron seis pruebas metodológicas de deduplicación, exposición previa, minimización y dependencia; **34/34 sobres pasaron el parser congelado, 0 inferencias**. Solo se usaron código fuente, metadatos y el parser existente: no se iniciaron QA, pilotos, campañas operativas ni E3–E5, ni se modificó F03, contrato, captura o datasets históricos.

**Dictamen:** colección preparada para revisión y evaluación descriptiva posterior expresamente autorizada; **no evaluada ni acreditada como muestra poblacional independiente/suficiente**. El tesista decide sobre referencia, alcance y cualquier ampliación; el asesor valida su alineación metodológica. La ausencia de fidelidad completa, las dependencias, la aplicación única y las variantes funcionales no cubiertas deben permanecer en las conclusiones. OE6.02 sigue abierto e Inmobiliaria permanece fuera del alcance.

## 27. OE6.04 · Evaluación predictiva descriptiva del banco benigno

**Base:** `ab32de4`, Fermenta `fb7e385`. [Revisión estática previa](../reports/oe6/benign_v1_evaluation/preflight.json) · [Resultado agregado](../reports/oe6/benign_v1_evaluation/results.json) · [Protocolo v1.4, sección 11](OE6_Fermenta_QA_Protocolo.md#11-evaluación-predictiva-descriptiva-del-banco-benigno-v1). La petición actual autorizó una única evaluación descriptiva, sin ampliar las garantías de referencia de la preparación.

### Revisión y ejecución

Se verificaron la colección `85c12553…d2b65ce8`, congelación `f0ca85e8…1e762680`, constructor y diez blobs de código de Fermenta. Antes de inferir se revisaron las 34 referencias, intenciones y precondiciones normales (permisos, contexto ficticio, filtros, importes, fechas, stock y confirmaciones). **Referencia por diseño/revisión estática, no ejecución empresarial individual ni confirmación humana independiente o firma del asesor.** Esa distinción permanece en la evidencia y la conclusión.

Una sola pasada nativa de F03/M02/bundle 1.2/contrato `oe4.http.v1`, en orden congelado, sin calentamiento ni reintentos, el **8 de diciembre de 2026 a las 16:13:20 UTC**. Imagen fija `sha256:24425761aa1baa0e08ec92ed235a358bb76e367af5d20a5b677d23a0d823dbb4`; contenedor sin red, raíz/modelo/colección/código en solo lectura y solo evidencia escribible. No se ejecutó Fermenta ni se alteró la captura. El ejecutor rehúsa sobrescribir `results.json` y conserva todas las salidas como clasificación o error en agregados.

| Indicador | Resultado |
|---|---:|
| Planificadas / intentadas / clasificadas | 34 / 34 / 34 |
| Concordancias con referencia declarada | 34/34 (100 %) |
| Falsas alarmas observadas | 0 |
| FAR descriptiva entre clasificadas | 0/34 (0 %) |
| Errores de procesamiento / pendientes | 0 / 0 |
| Cobertura del banco | 34/34 (100 %) |
| Tiempo nativo medio / mediano | 1,7789 / 1,2090 ms |
| p95 de rango más próximo | 2,3251 ms |
| Mínimo / máximo | 1,0215 / 16,1431 ms |

Se procesaron productos 6/6, clientes 5/5, pedidos 6/6, ventas/POS 7/7, inventario 5/5 y consultas 5/5. Formatos: 11/11 GET con query, 1/1 GET sin query y 22/22 proyecciones POST JSON; errores 0. La cobertura es del banco, no del Gateway ni de transacciones completas. No se publicaron resultados individuales.

El tiempo incluye parser, transformación, predicción nativa y extracción de etiqueta, excluyendo serialización y carga del bundle. Primera inferencia incluida; sin retirar el máximo. El p95 corresponde a la posición 33 de 34 valores. Se registraron intentos completos y clasificadas por separado, coincidentes en esta pasada sin errores. Estas mediciones no son latencia empresarial ni un SLO acreditado.

### Integridad y dictamen

Coincidieron antes/después las huellas de modelo, manifiesto, colección y congelación; también se registraron huellas del ejecutor y revisión previa. Las banderas de no inferencia de la congelación permanecen como evidencia histórica, no se reescriben para reflejar la ejecución posterior. Cuatro pruebas con doble, sin F03, verificaron que el agregador conserva alarmas/errores y sus denominadores. No se repitieron evaluaciones anteriores ni se seleccionaron/ajustaron entradas según predicciones.

**Dictamen científico:** ausencia de falsas alarmas observadas y de errores sobre las 34 entradas declaradas, con concordancia total respecto de sus referencias benignas por diseño. Es un resultado **descriptivo condicionado a este banco finito**, una aplicación/versión y su representación. No acredita independencia, FAR poblacional cero o <1 %, recall de SQLi/XSS, macro-F1 triclase, fidelidad de los 22 JSON incompletos ni monitorización transparente. Ocho grupos y 33 plantillas no equivalen a unidades IID. No se suman estas cifras con las doce fixtures o sondas operativas para producir un soporte independiente mayor. **OE6.02 continúa abierto y E3–E5 no se ejecutaron.** Las decisiones de investigación y su validación metodológica siguen bajo responsabilidad del tesista y asesor.

## 28. OE6.04 · Portabilidad funcional con Inmobiliaria QA

**Base:** ML Security Center `7c9f223`. El tesista confirmó expresamente en esta sesión incorporar **`inmobiliaria@8c02e56d2104b13e44486036acb713d3a91789df`**, sobre una copia QA aislada, con operaciones legítimas, datos ficticios y sondas explícitas. La autorización no incluye producción, interceptación, nuevas capturas ni inferencia de la colección sin congelación/ratificación. El asesor conserva la validación metodológica; no se atribuye una firma no obtenida.

[Evidencia agregada](../reports/oe6/oe604_inmobiliaria_portabilidad.json) · [Topología](../benchmarks/inmobiliaria_qa/compose.qa.yaml) · [Cliente HTTP](../benchmarks/inmobiliaria_qa/http_client.py) · [Colección congelada](../benchmarks/inmobiliaria_qa/benign_v1/collection.json) · [Manifiesto](../benchmarks/inmobiliaria_qa/benign_v1/freeze.json).

### Antecedentes, versión y topología

Se reutilizó en lectura el [piloto histórico OE2](OE2_Piloto_Trafico_Legitimo_Inmobiliaria.md) como antecedente, **sin repetir sus clasificaciones ni incorporar sus diez solicitudes al nuevo banco**. Se aprovechó el comando original `prepare_e2e_opportunity` y sus helpers de cuenta, workspace, proyecto/contacto ficticios y oportunidad inicial; no se reutilizó una base operativa. Se excluyeron `.env*` al extraer el commit a `/tmp/opencode/inmobiliaria-qa-8c02e56`. El árbol original permaneció limpio en `8c02e56`.

Topología nueva bajo `oe604-inmobiliaria-qa`: **Gunicorn/Django/WhiteNoise + PostgreSQL**, red interna, sin puertos de host. El cliente efímero fue el único componente unido además a la red privada del colector ML. La aplicación no recibió Redis, Celery, adaptadores ML ni middleware de captura. Se levantó la infraestructura ML existente, sin reconstrucción ni nuevas validaciones de su infraestructura, para administración y tres sondas del perfil vigente. Su web mantuvo la publicación existente en loopback.

Versiones cotejadas contra `uv.lock`: Python **3.13.15**, Django **5.2.17**, Gunicorn **26.2.0**, psycopg **3.3.5**, django-environ **0.14.0**, WhiteNoise **6.12.0**, uuid6 **2025.0.1** y sentry-sdk **2.69.2**. PostgreSQL observado **17.11**. Se reutilizó el entorno virtual construido con uv (0.12.10), ejecutando gestión con `uv run --no-sync` y modo offline; no se actualizaron dependencias. Los assets se reconstruyeron sin red con Node 22 y la caché de dependencias cotejada con el lock (42 paquetes instalados coincidentes); la caché original se montó en solo lectura.

**Adaptación de settings necesaria:** el perfil E2E original desactiva rate limiting, por lo que no se usó tal cual para esta evidencia. El módulo externo `qa_settings.py` parte de `config.settings.base`, conserva sus middleware y añade el WhiteNoise ya usado en despliegue, habilita helpers de datos E2E sin nuevas vistas/modelos, fija DEBUG falso, CSP en enforcement, Sentry deshabilitado y **rate limiting activo**. Se conservaron autenticación, sesiones, CSRF y resolución/permisos por workspace. HTTP solo interno; no es acreditación de TLS ni equivalencia productiva exhaustiva.

La cuenta ficticia del fixture recibió una contraseña aleatoria fuera de Git **antes de iniciar Gunicorn**. Secretos de app, PostgreSQL e integración quedaron en archivos 0600 bajo directorio 0700. El fixture original contiene contactos/teléfonos declarados ficticios, usados solo dentro de QA; sus identidades no se trasladaron al modelo ni a la colección. Se generó un backup PostgreSQL custom del esquema `public` antes de mutar datos, siguiendo el formato de respaldo existente. Su huella consta en el informe; **no se repitió la auditoría histórica de restauración**.

### Operaciones HTTP y postcondiciones

El cliente ejecutó formularios reales con cookie de sesión, CSRF emitido por Django y parámetros de negocio explícitos. No se utilizó `Client.login`, autenticación forzada ni desactivación de middleware. El acceso privado anónimo redirigió al ingreso; luego se autenticó la cuenta ficticia con una única membresía activa. Solo se conservaron en memoria cookies, tokens y HTML necesarios; no se guardaron cuerpos ni se duplicaron requests hacia ML.

| Área | Operaciones semánticas completadas |
|---|---|
| Proyectos | Consulta/búsqueda del proyecto ficticio |
| Comercial | Detalle, perfil, historial, filtro por etapa/estado, transición nueva → seguimiento y nota |
| Tareas | Creación de llamada, reprogramación y registro de resultado `contacted` |
| Visitas | Programación con contacto exitoso, reprogramación y cancelación |
| Agenda | Consulta del día que mostró la visita reprogramada antes de cancelarla |

**Resultado:** 14 operaciones previstas completadas, 0 errores empresariales; 21 respuestas terminales 200 y 10 redirecciones 302 esperadas, incluidos prerrequisitos y navegación auxiliar. No se confunden esos conteos HTTP con número de escenarios independientes. La consulta ORM final confirmó: una oportunidad abierta en seguimiento, una nota y una llamada contactada, tarea completada, notas de reprogramación conservadas, visita cancelada, consistencia de workspace y cuatro transiciones en el historial. Es evidencia HTTP SSR; no se ejecutó navegador visual ni se acreditó toda la interacción JavaScript/HTMX.

### Banco benigno nuevo, todavía sin inferencia

Versión **`oe604.inmobiliaria.benign.bank.v1`**, SHA-256 **`328f27c115b2bb6c3b6c583e9d9df2e6a090e3d4c90a0b1b61d03f9c0e8ff8a8`**. Se congeló después de la preparación de datos y **antes de emitir las sondas ML**. El constructor usa el parser congelado, no el modelo, y registra anclajes/huellas de siete archivos del commit seleccionado. Las referencias benignas se fijaron por diseño y fuentes, no por predicciones.

| Familia | Escenarios | Grupos de contexto |
|---|---:|---:|
| Proyectos | 1 | 1 |
| Comercial | 6 | 2 |
| Tareas | 3 | 1 |
| Visitas | 3 | 1 |
| Agenda | 1 | 1 |
| **Total** | **14** | **6** |

Formatos: tres GET con query, tres GET sin query, siete proyecciones de campos de formulario URL-encoded y una proyección POST de negocio vacía (cancelación cuyo único material de transporte omitido es CSRF). Las 14 entradas son únicas exacta/canónicamente y válidas para `oe4.http.v1`. No hubo cuota artificial ni barridos de IDs/valores. Los UUIDv7 del banco son **simbólicos/ficticios**, no los UUID generados para la ejecución HTTP; el banco no es replayable.

Las 14 claves de operación del banco coinciden con las ramas semánticas ejecutadas; **eso no significa ejecución exacta de los catorce sobres congelados**. Las proyecciones excluyen CSRF, sesión, credenciales y datos personales que no deben remitirse al modelo; no son mensajes POST completos ni solicitudes capturadas. Cada caso exige su contexto/precondiciones, no una ejecución secuencial contra los UUID simbólicos. Un solo workspace, oportunidad y versión generan dependencia: seis grupos no son seis ensayos independientes, y el tamaño efectivo queda `null`.

**Estado:** `frozen_not_inferred_pending_scope_ratification`. La ratificación del alcance y referencia por el tesista, con validación metodológica del asesor, precederá cualquier evaluación futura. No se ejecutó inferencia ni se calculó FAR sobre este banco; no se sumó con Fermenta ni con el piloto OE2. Se aprobaron cuatro pruebas de guardas metodológicas sobre duplicados, proyección vacía, exclusión de CSRF y ausencia de independencia acreditada, sin ejecutar Django ni F03 en esas pruebas.

### Circuito común e identidad exclusiva

Se registró **Inmobiliaria QA 8c02e56**, identidad **`int_1f860d0db3884da19bd50b807ca71c11`**, por el API administrativo autenticado existente. El cliente reutilizó la sonda de control ya acreditada `GET /products?category=fictional`, declarada e independiente del tráfico de Inmobiliaria. Fueron **tres sondas** enviadas con clave individual, no catorce entradas del nuevo banco ni solicitudes del negocio.

Conciliación: tres respuestas 202, deltas de tres llamadas/elegibles/admitidos/procesados y tres filas `succeeded` (`benign`) bajo esa identidad. Se mantuvieron los conteos de resultados de las demás aplicaciones. El worker existente validó el modelo/contrato congelados; no se crearon endpoints ni normalizadores nuevos. Esto acredita comunicación/autenticación, admisión, cola Redis, worker, F03 y persistencia segregada **del circuito explícito**, no captura de Django ni efectividad predictiva en ese dominio.

La identidad terminó **`revoked`** mediante el API existente. Se eliminaron secretos y dump temporales y se retiraron los contenedores/red/volumen PostgreSQL propios de QA; se conservaron los volúmenes históricos ML y las evidencias agregadas. La copia bajo `/tmp` es temporal, no un almacén persistente. No se atribuye una evaluación de seguridad nueva a la revocación ni se repitieron las campañas Fermenta.

### Matriz de reutilización y adaptaciones

| Componente | Resultado de portabilidad |
|---|---|
| F03, preprocesamiento, artefactos y `oe4.http.v1` | Reutilizados sin cambios; huellas originales conservadas. El parser acepta GET y proyecciones form sin adaptación al framework. |
| Inferencia FastAPI, colector/allowlist, Redis, worker y SQLite | Reutilizados sin cambios de producto ni captura; tres sondas consumieron el circuito acreditado. |
| Administración y segregación | API, registro, claves, revocación y conteos existentes; identidad exclusiva del segundo caso. No se duplicó Dashboard. |
| Emisor de sondas | Se extrajo la misma función a un helper común sin cookies de negocio; reutilizada por los dos clientes. El cliente administrativo parametriza el alias, conservando su valor anterior por defecto. |
| Topología y configuración | Nuevo Compose privado Django/PostgreSQL y settings QA externos; no se impusieron dependencias empresariales de Fermenta a Inmobiliaria. |
| Cliente funcional | Adaptación de código de prueba a SSR/formularios/CSRF/redirecciones y workspace; no es un adaptador dentro de la lógica empresarial ni dentro del modelo. |
| Datos de referencia | Helpers E2E comerciales existentes, credenciales temporales y nueva colección declarativa. Las formas/UUID de Inmobiliaria requieren contexto propio; no se copió el banco de Fermenta. |

### Reproducción, cobertura y dictamen

La receta reutiliza una copia del commit, excluyendo `.env*`, y dependencias con locks cotejados. `benchmarks/inmobiliaria_qa/run.py` espera `/tmp/opencode/inmobiliaria-qa-8c02e56` con assets construidos y directorio privado vacío. Las imágenes/runtime exactos constan en la evidencia. Para otra ejecución expresamente autorizada, recrear esos prerrequisitos, usar un volumen QA nuevo y un nombre de informe distinto; no sobrescribir ni reclasificar esta evidencia. El constructor/verificador se invoca con:

```bash
python3 benchmarks/inmobiliaria_qa/collection.py check
python3 -m unittest discover -s benchmarks/inmobiliaria_qa -p test_collection.py -v
# Solo para una nueva ejecución autorizada con QA y dependencias preparados:
python3 benchmarks/inmobiliaria_qa/run.py reports/oe6/nueva_portabilidad_inmobiliaria.json
```

**Cobertura/limitaciones:** un caso Django/PostgreSQL además del caso Laravel/MySQL, una cuenta/workspace y un recorrido comercial relacionado; no muestra aleatoria de arquitecturas, usuarios o sesiones. No se ejercitó la captación pública porque requiere material firmado y datos de identidad, ni se probó tráfico real, compatibilidad universal, navegador completo, rendimiento, degradación o monitorización transparente. El perfil del Gateway continúa acotado a su fixture original, no a las rutas/formularios empresariales nuevos. La colección aún no tiene resultados predictivos ni fidelidad de mensajes completos acreditada; sus contextos y referencias deben ratificarse antes de inferir.

**Dictamen técnico:** portabilidad funcional **acotada del plano administrativo, contrato y procesamiento explícito** acreditada en el segundo caso, conservando lógica empresarial y controles propios; fue necesario adaptar despliegue y cliente de prueba, no F03 ni su contrato. No se acredita portabilidad de captura transparente ni generalización predictiva entre frameworks. El resultado no cierra **OE6.02**, no modifica objetivos aprobados y **E3–E5 permanecen sin ejecutar**. El tesista conserva las decisiones de investigación y el asesor su validación metodológica.

## 29. OE6.04 · Evaluación predictiva descriptiva de Inmobiliaria y comparación de bancos

**Base:** ML Security Center `9dfac9f`, Plan Maestro v1.10 e Inmobiliaria `8c02e56d2104b13e44486036acb713d3a91789df`. En la solicitud posterior a la sección 28, el **tesista ratificó expresamente el alcance de las 14 referencias y autorizó una única pasada nativa**. Esa autorización supera el pendiente de ratificación para esta actividad; no modifica las referencias ni acredita una firma independiente del asesor. El tesista conserva las decisiones de investigación y el asesor la validación de alineación metodológica.

[Revisión previa](../reports/oe6/inmobiliaria_benign_v1_evaluation/preflight.json) · [Resultado agregado](../reports/oe6/inmobiliaria_benign_v1_evaluation/results.json) · [Aislamiento e integridad antes/después](../reports/oe6/inmobiliaria_benign_v1_evaluation/execution.json) · [Comparación agregada](../reports/oe6/oe604_comparacion_bancos_benignos.json) · [Perfil Inmobiliaria](../benchmarks/inmobiliaria_qa/evaluate_benign_bank.py) · [Lanzador exclusivo](../benchmarks/inmobiliaria_qa/run_benign_evaluation.py).

### Revisión previa e integridad

Se verificaron las huellas de colección, congelación, constructor y F03, así como los siete blobs fuente del commit autorizado y los catorce anclajes/líneas. Las catorce claves semánticas coinciden con las operaciones HTTP acreditadas en la sección 28 y sus postcondiciones ORM satisfactorias. Las referencias siguen siendo **benignas por diseño funcional y fuentes fijadas**, ahora ratificadas por el tesista; la correspondencia semántica no convierte los UUID simbólicos y proyecciones en los mensajes HTTP exactos ejecutados. Las fechas son relativas al fixture histórico; no se reprodujeron las operaciones de negocio para evaluar el modelo.

| Artefacto protegido | SHA-256 antes y después |
|---|---|
| Colección Inmobiliaria | `328f27c115b2bb6c3b6c583e9d9df2e6a090e3d4c90a0b1b61d03f9c0e8ff8a8` |
| Manifiesto de congelación | `418d206d87581ef755da730d05557e48f265b2ec78304891f7ef0c02cc87b4d4` |
| Constructor congelado | `4ab1b9ba4b13b8ab025f139fe12de978e6852c205d659690c6816389d759fe06` |
| F03 `model.joblib` | `9cd217efc969c059f326d03634ab52432f7fe7ce81aff419115e018983ff243f` |
| Manifiesto F03 | `cb5cec214286628ea0323acba2f8cda0d34c93a77a52f968af12120e1b0afa20` |
| Evidencia funcional previa | `14d831aa79b8846ca9c2759c44fa98dc54c57c6329df51b5db59f65629b8760b` |

La revisión previa quedó fijada con huella `ecd079488249a97cce40f9f7e53095d3312147aec802211010c28c8c2626da13`. El resultado registra además las huellas del ejecutor común y del perfil. **Colección y congelación no se reescribieron:** sus banderas `not_inferred` y `pending_scope_ratification` se conservan como evidencia histórica del momento de preparación; esta sección y el nuevo informe documentan la ratificación y evaluación posteriores.

### Procedimiento y resultado de la pasada única

Se parametrizó el ejecutor de Fermenta para admitir el perfil Inmobiliaria, **sin cambiar el agregador, sus denominadores ni el cálculo temporal**. Se reutilizaron `load_bundle`, `infer_http_json`, parser y preprocesamiento originales. No se ejecutó el perfil Fermenta. El agregador recorre el orden congelado y conserva cada intento como clasificación o error; las etiquetas nativas inválidas también cuentan como error, sin selección ni reintentos.

La pasada se ejecutó el **8 de diciembre de 2026 a las 20:00:22 UTC**, con F03/M02/bundle **1.2**/`oe4.http.v1` y la misma imagen local fija de Fermenta: `sha256:24425761aa1baa0e08ec92ed235a358bb76e367af5d20a5b677d23a0d823dbb4`. Se inspeccionó el contenedor antes de iniciarlo: red `none`, raíz y montajes de modelo/colección/código/evidencia funcional en solo lectura; únicamente el directorio de salida escribible, usuario no privilegiado, capacidades retiradas y `no-new-privileges`. No se iniciaron Django, PostgreSQL, colector, Gateway ni aplicaciones externas. El contenedor salió con código 0, sin OOM, y fue retirado.

El lanzador reserva exclusivamente `execution.json` antes del inicio y rehúsa lanzar si ya existe ese archivo o `results.json`; el ejecutor abre su resultado en modo exclusivo. Hubo **una pasada, cero inferencias de calentamiento y cero reintentos**. El comando y aislamiento observado quedan en `execution.json`; el lanzador no debe volver a ejecutarse sobre esta evidencia. Las comprobaciones sin inferencia son:

```bash
python3 benchmarks/inmobiliaria_qa/collection.py check
python3 -m unittest discover -s benchmarks/fermenta_qa -p test_evaluate_benign_bank.py -v
python3 -m unittest discover -s benchmarks/inmobiliaria_qa -p 'test_*.py' -v
```

**Resultado Inmobiliaria:** 14 planificadas, 14 evaluadas/intentos, 14 clasificadas; **14/14 concordancias (100 %)** con la referencia benigna, **0/14 falsas alarmas observadas (0 % descriptivo)**, 0 errores y 0 pendientes. Predicciones agregadas: `benign=14`, `sqli=0`, `xss=0`. Cobertura de clasificación: **14/14 (100 %)** del banco, no de una población de tráfico.

| Cobertura Inmobiliaria | Planificadas/evaluadas/clasificadas | Errores |
|---|---:|---:|
| Proyectos | 1/1/1 | 0 |
| Comercial | 6/6/6 | 0 |
| Tareas | 3/3/3 | 0 |
| Visitas | 3/3/3 | 0 |
| Agenda | 1/1/1 | 0 |
| GET con query | 3/3/3 | 0 |
| GET sin query | 3/3/3 | 0 |
| Proyección form de negocio | 7/7/7 | 0 |
| Proyección de negocio vacía | 1/1/1 | 0 |

Familias y formatos son **dos particiones del mismo banco**, no conteos acumulables. El único POST de negocio vacío representa la cancelación omitiendo CSRF; no se presenta como una solicitud completa. Las catorce entradas son únicas exacta/canónicamente y comparten seis grupos de contexto relacionados; no se acredita independencia ni tamaño efectivo.

### Comparación descriptiva con Fermenta

Se leyó el informe histórico de Fermenta, sin volver a inferir sus 34 entradas. Su SHA-256 permanece `7d9b858aac3ba9897dcfbba1d533e39df652dac5cfa4f67935254b6c380d8973`; la comparación enlaza las huellas de ambos informes. Los resultados de Inmobiliaria quedan en `results.json`, SHA-256 `617ca98e591ddc5053fbe116fbcb7995738cfbdecff26a7fc364b4ef6d356b62`.

| Métrica | Fermenta · Laravel/MySQL | Inmobiliaria · Django/PostgreSQL |
|---|---:|---:|
| Planificadas / evaluadas / clasificadas | 34 / 34 / 34 | 14 / 14 / 14 |
| Concordancia con referencia benigna | 34/34 (100 %) | 14/14 (100 %) |
| Falsas alarmas observadas / clasificadas | 0/34 (0 % descriptivo) | 0/14 (0 % descriptivo) |
| Errores / pendientes | 0 / 0 | 0 / 0 |
| Cobertura de clasificación del banco | 34/34 (100 %) | 14/14 (100 %) |
| Familias / formatos / grupos de dependencia | 6 / 3 / 8 | 5 / 4 / 6 |
| Media nativa (ms) | 1.7789 | 1.9528 |
| Mediana nativa (ms) | 1.2090 | 1.3514 |
| p95 nativo, rango más próximo (ms) | 2.3251 | 10.0430 |
| Mínimo / máximo nativo (ms) | 1.0215 / 16.1431 | 0.9834 / 10.0430 |

Los tiempos incluyen parser, transformación, `predict_with_scores` y extracción de etiqueta; excluyen serialización/carga del modelo e incluyen el primer intento sin calentamiento. En ambos bancos, la serie de intentos coincide con la de clasificaciones porque no hubo errores. **No son latencias extremo a extremo ni un ensayo controlado de rendimiento.** El p95 usa `ceil(0.95*n)`: posición 33/34 en Fermenta y 14/14 en Inmobiliaria, donde coincide con el máximo. Las diferencias de tamaño, representación y resolución de cola no permiten atribuir un efecto al framework ni ordenar rendimiento.

### Limitaciones, controles y dictamen científico

La referencia de Fermenta es estática y no acredita ejecución empresarial individual de sus 34 entradas; incluye 22 proyecciones Livewire JSON incompletas. Inmobiliaria tiene corroboración de catorce ramas HTTP, **no de los sobres exactos congelados**, y ocho proyecciones form de negocio (siete no vacías y una vacía). Ninguno de esos bancos equivale a tráfico capturado ni acredita fidelidad completa del transporte. No se ampliaron capturas ni se generaron solicitudes de ataque o evasión; no hubo entrenamiento, cambios de umbral, F03, contrato o datasets históricos.

Son dos bancos intencionales, una aplicación/versión por arquitectura y contextos relacionados. **No se agrupan sus denominadores, ni se suman sondas, fixtures anteriores o grupos como muestras independientes.** El tamaño efectivo sigue `null`; no se estimaron intervalos poblacionales. Cero falsas alarmas observadas no acredita FAR poblacional cero o <1 %. Al no incluir ataques etiquetados, no se estima recall SQLi/XSS ni macro-F1 triclase. Tampoco se acredita rendimiento operacional, monitorización transparente, degradación o generalización predictiva entre frameworks.

Antes de inferir pasaron cuatro pruebas del agregador con doble y siete pruebas de Inmobiliaria: guardas de integridad/ratificación/pasada única y metodología de la colección, sin cargar F03. Se comprobó asimismo que el agregador, resumen temporal y revisión previa de Fermenta conservaron su estructura lógica. Se preservaron todas las salidas agregadas e integridad antes/después, sin selección ni repetición por resultados.

**Dictamen científico:** F03 v1.2 mostró **concordancia total con las referencias benignas declaradas y ausencia de falsas alarmas/errores observados** en las 14 representaciones congeladas de Inmobiliaria. Junto con el resultado histórico de Fermenta, aporta evidencia descriptiva de procesamiento nativo satisfactorio en dos bancos de aplicaciones tecnológicamente distintas, cada uno con su denominador y límites. No demuestra generalización predictiva ni garantías poblacionales. **OE6.02 continúa abierto y E3–E5 permanecen sin ejecutar.**

## 30. OE6.04 · Viabilidad E3–E4 y diseño del coste arquitectónico del Gateway

**Base:** `9a02efb`, Fermenta `fb7e385`, Plan Maestro v1.11. La solicitud actual autorizó acreditar el contraste de rutas empresariales **E3 directo / E4 Gateway convencional sin observación** y establecer diseño, presupuesto y criterios antes de la campaña definitiva, para ratificación. El [protocolo v1.5, sección 12](OE6_Fermenta_QA_Protocolo.md#12-coste-arquitectónico-del-gateway-viabilidad-e3e4-y-propuesta-emparejada) contiene la especificación completa; las secciones anteriores preservan sus cortes históricos.

[Evidencia funcional agregada](../reports/oe6/oe604_e3_e4_viabilidad.json) · [Topología](../benchmarks/fermenta_qa/compose.proxy-cost.yaml) · [Perfil sin observación](../benchmarks/fermenta_qa/proxy_only.conf) · [Plan propuesto](../benchmarks/fermenta_qa/proxy_cost_plan.json) · [Análisis emparejado](../benchmarks/fermenta_qa/proxy_cost_analysis.py).

### Viabilidad acreditada y ausencia de ML

Se recreó una copia QA del commit autorizado sin los cambios locales preexistentes de Fermenta ni `.env*`, verificando **1.298 archivos exportados contra blobs Git antes/después**. Se reutilizaron topología Nginx/PHP-FPM/MySQL/Redis/queue/Reverb, fixture y seis flujos HTTP, `TimedClient`, `Resources` y conciliación empresarial. Los 162 paquetes PHP y 93 Node instalados coincidieron con locks. La preparación offline de assets tuvo dependencias ausentes/discordantes: se hizo build separado con versiones exactas, antes de crear secretos/datos QA; el runtime empresarial quedó en redes internas, sin puertos publicados. Los cambios locales del repositorio original permanecieron idénticos.

En E3, el cliente llega al Nginx empresarial sin Gateway activo. En E4, una segunda red interna hace resolver el mismo origen `app.fermenta.test` al Gateway; se verificó que la ruta termina en él y que reenvía al mismo backend preservando `Host` y los controles originales. La imagen del Gateway ejecuta un perfil Nginx exclusivo, con **`mirror off`, un upstream empresarial y cero destinos observacionales**, sin entrypoint/template de observación, claves de integración ni servicios ML. Logs y buffering hacia disco deshabilitados mediante configuración externa en ambos recorridos; no se archivó contenido HTTP.

El **8 de diciembre de 2026, 20:26:12–20:30:07 UTC**, se ejecutó exclusivamente una suite de seis flujos por modo, orden **E3→E4**, sin calentamiento ni repetición extensa. Se restauró el mismo dump MySQL y Redis QA antes de cada suite; nueve guardas iniciales pasaron en ambas. Resultado:

| Indicador | E3 | E4 |
|---|---:|---:|
| Flujos correctos | 6/6 | 6/6 |
| Llamadas HTTP medidas sin error | 19/19 | 19/19 |
| Postcondiciones empresariales | 8/8 | 8/8 |
| Errores de negocio | 0 | 0 |
| Servicios con recursos muestreados | 6/6 | 7/7 |
| Filas por servicio / errores de decodificación | 9 / 0 | 8 / 0 |

Persistieron producto/cliente editados, pedido de 20, venta pagada de 10, stock 101, dos movimientos y cero jobs fallidos. El JSON conserva latencias diagnósticas; **no se estima sobrecarga ni se interpreta causalmente la menor latencia puntual E4**. El orden fijo, ausencia de calentamiento equilibrado y caches hacen improcedente tal conclusión. Las lecturas CLI acreditan instrumentación, no independencia ni picos instantáneos.

### Propuesta definitiva pendiente de ratificación

Plan **`oe604.gateway.proxy-cost.paired.v1`**, SHA-256 **`cab150e3e905eb77cad805223d6fd54e747921584b7eb079536b9d38bc7bec77`**, fijado antes de la comprobación funcional:

- **12 bloques emparejados**, seis E3→E4 y seis E4→E3, orden barajado prefijado con semilla `20261208`. Cinco suites medidas más una de calentamiento por celda; concurrencia 1, pausas de 0,5 s y restauración/sesión nueva antes de cada suite. Backend constante; Gateway detenido en E3 y calentado en E4.
- **Presupuesto:** 24 celdas, 120 suites medidas + 24 de calentamiento; 2.280 llamadas medidas, 456 de calentamiento y 432 métodos de login excluidos. 144 restauraciones; **90 minutos máximos** incluida preparación, sin ampliación adaptativa ni reintentos. Son métodos cliente, no muestras independientes ni conteos de mensajes de red.
- **Estimando principal:** media de diferencias de p95 E4−E3 por bloque, cada p95 de celda sobre 95 llamadas con mezcla fija. Reportar también cuantiles agrupados, diferencias relativas con base positiva, flujos, errores, tasa de operaciones y CPU/RAM por servicio/pila. No confundir diferencia de cuantiles agrupados con media de diferencias emparejadas.
- **Precisión condicionada:** bajo independencia/estabilidad aproximada defendible de los doce bloques y diferencias compatibles con la aproximación normal de la t, semiancho t95 ≈`2,201×s_d/√12`; con `s_d` hipotética de 10/20/50 ms, semianchos **6,35/12,71/31,77 ms**. Objetivo 10 ms exige `s_d≲15,74 ms`, no garantizado ni inferido de estas dos suites. Sin supuesto defendible: descriptivos e intervalos `null`, aceptación estadística no concluyente.
- **Criterios propuestos:** cero errores y postcondiciones completas; extremos superiores de intervalos condicionales de sobrecarga media p95 **≤20 ms y ≤10 %**, ambos. Guardas de recursos: Gateway media ≤0,10 core y máximo muestreado ≤64 MiB; incremento medio de pila ≤0,10 core y ≤128 MiB. Son presupuestos de ingeniería sin aprobación/SLO implícitos; los intervalos marginales no acreditan confianza conjunta del 95 %.
- **Recursos y calidad:** imágenes fijadas, cuotas por servicio y motor 12 vCPU/10.427.703.296 bytes registrados. Muestreo primario durante suites medidas incluidas pausas fijas, sin preparación/restauración/login/calentamiento; cobertura mínima por servicio/celda y huecos fijados en el protocolo. Parar ante fallo funcional/aislamiento/integridad, timeout, OOM/reinicio o plazo; conservar parciales sin reemplazar bloques. El bloque es la unidad de análisis, no sus requests, suites o lecturas.

El presupuesto prioriza precisión descriptiva por bloques y resolución mínima del p95 de celda; no promete potencia, independencia, FAR poblacional ni una campaña de capacidad/estrés. El p99 de celda, rango 95/95, coincide con el máximo y queda exploratorio. La validación con cinco pruebas sintéticas protege orden, presupuesto, denominadores, intervalos condicionados y preservación de celdas incompletas; no ejecuta QA ni F03.

### Integridad, límites y dictamen

Fuente empresarial, F03/manifiesto, bancos e informes predictivos conservaron sus huellas. Se retiraron contenedores/redes/volumen MySQL propios y secretos/dump temporales; no se iniciaron servicios ML ni se tocaron sus volúmenes históricos. La copia `/tmp` y sus dependencias son efímeras y deben recrearse para otra ejecución autorizada.

Se acredita únicamente el recorrido HTTP de un operador/tenant, local y sin TLS ni cliente visual/WebSocket completo. La futura comparación medirá el salto/configuración convencional fijados, incluida red de contenedores, sin extrapolación a despliegue distribuido o universal. Restaurar datos/Redis no elimina caches de OS/InnoDB y el host virtualizado comparte recursos. La fidelidad/elegibilidad pendiente de captura **no bloquea E3/E4 proxy-only**, pero permanece como pendiente para E5 y OE6.02.

**Dictamen:** **viabilidad funcional mínima E3/E4 acreditada** y **diseño comparativo listo para ratificación del tesista**, con validación metodológica del asesor y precisión condicionada explícita. La campaña definitiva y la cuantificación del coste arquitectónico siguen pendientes; no se aprueban presupuestos por los dos recorridos diagnósticos. **E5 no ejecutado, OE6.02 abierto y sin fusión de ramas.**

## 31. OE6.04 · Campaña definitiva E3–E4

**Base:** `ee1e168`, Fermenta `fb7e385`, Plan Maestro v1.12 y protocolo v1.5. El tesista ratificó diseño, presupuesto, secuencia, criterios y reglas de interrupción, aceptando un resultado inconcluso. La [ratificación separada](../reports/oe6/e3_e4_campaign/ratification.json) conserva el diseño original, SHA-256 **`cab150e3e905eb77cad805223d6fd54e747921584b7eb079536b9d38bc7bec77`**, incluidas sus banderas históricas de propuesta. El [protocolo v1.6, sección 13](OE6_Fermenta_QA_Protocolo.md#13-campaña-definitiva-e3e4-ratificada) detalla métodos, doce bloques, flujos, recursos, criterios y límites. Las secciones previas conservan sus cortes históricos.

[Resultado definitivo](../reports/oe6/e3_e4_campaign/results.json) · [Auditoría](../reports/oe6/e3_e4_campaign/audit.json) · [Ejecutor](../benchmarks/fermenta_qa/proxy_campaign.py) · [Agregación de recursos/criterios](../benchmarks/fermenta_qa/proxy_campaign_metrics.py).

### Ejecución e integridad

La campaña única reutilizó la topología e imágenes fijadas, copia QA/locks/assets verificados, fixture y seis flujos, `TimedClient`, `Resources`, restauración y análisis emparejado. La entrada definitiva interrumpe al primer fallo y preserva parciales; una guarda evita que una fila CLI de un servicio detenido termine el muestreador. Pasaron **14 pruebas con dobles/datos sintéticos** antes de iniciar negocio. No se repitió la viabilidad ni se habilitaron observación, inferencia o E5.

Se ejecutó el orden literal de doce bloques, seis E3→E4 y seis E4→E3; cada celda tuvo una suite de calentamiento excluida y cinco medidas. Restauración del mismo dump MySQL y Redis QA antes de cada suite, nueva sesión y controles originales conservados. E3 sin Gateway activo; E4 proxy-only, ruta efectiva verificada, `mirror off`, sin claves ni destinos observacionales, redes internas y cero puertos publicados. Los contenedores backend conservaron identidad/cuotas y no hubo OOM/reinicio inesperado.

Marcas registradas **2026-12-08 21:05:30,642321–22:30:54,330875 UTC**. Presupuesto monotónico incluida limpieza: **5.027,7404 s (83,80 min)**; resta de marcas civiles: **5.123,6886 s (85,39 min)**. Se preserva la discrepancia sin atribuir una causa verificada; ambos tiempos quedan bajo 90 minutos. El timeout global/latencias cliente usan reloj monotónico, los recursos marcas civiles de ventanas con validación de huecos; no se repitieron corridas para reconciliar relojes.

| Conteo final | Resultado |
|---|---:|
| Bloques / celdas completados | 12 / 24 |
| Suites medidas / calentamiento | 120 / 24 |
| Restauraciones verificadas | 144 |
| Flujos medidos / calentamiento | 720 / 144 |
| Llamadas medidas / calentamiento | 2.280 / 456 |
| Métodos de login excluidos / total incluido login | 432 / 3.168 |
| Errores HTTP medidos / de negocio / suites pendientes | 0 / 0 / 0 |

Todas las suites pasaron nueve guardas iniciales y ocho postcondiciones, incluidos pedido de 20, venta pagada de 10, stock 101 y cero jobs fallidos. Métodos cliente y redirecciones no se equiparan a requests de red ni a unidades independientes.

### Coste descriptivo observado

**Estimando principal:** media de doce diferencias p95 E4−E3, cada p95 de celda sobre 95 llamadas: **+1,8856 ms**, desviación entre bloques **6,8380 ms**; media de cambios relativos **+1,9606 %**. Rango de diferencias **−7,7384 a +14,2166 ms**, íntegro, sin recortes/reemplazos. Valores negativos no acreditan mejora causal.

| Métrica | E3 | E4 |
|---|---:|---:|
| Llamadas medidas agrupadas | 1.140 | 1.140 |
| Media / mediana HTTP (ms) | 63,6449 / 60,2833 | 65,6889 / 62,0939 |
| p95 / p99 HTTP (ms) | 107,1061 / 128,3599 | 110,8411 / 131,9972 |
| Mínimo / máximo conservado (ms) | 35,0590 / 167,3339 | 36,9064 / 167,4724 |
| CPU media de pila (cores) | 0,348613 | 0,360295 |
| RAM media de pila (MiB) | 840,8841 | 840,3058 |
| Máximo RAM de pila por batch CLI (MiB) | 847,222 | 850,609 |

La diferencia de p95 agrupados, **+3,7350 ms**, es secundaria y distinta de la media emparejada. Cada flujo conserva 60 duraciones por modalidad en el informe; tasa cerrada sobre tiempo activo **4,8762 flujos/s E3** y **4,7768 E4**, no capacidad máxima. La instrumentación incluye lectura/decodificación del cliente, sin login, pausas ni restauración en latencias empresariales.

Recursos: **6.639 filas, 156 series servicio×celda válidas**, mínimo 40 filas y hueco máximo **1,1624 s**, cero errores de decodificación. Las integrales sin imputar bordes cubrieron **82,07–92,42 %** de cada ventana; las pausas fijas se incluyen y las fases excluidas no se conectan. Filas repetidas no son ensayos independientes. Gateway: **0,002511 core de media**, **2,9503 MiB de RAM media** y **4,508 MiB de máximo muestreado**. Incremento medio de pila: **+0,011682 core / −0,5783 MiB**; se mantiene el bloque 1 con −35,3365 MiB y no se afirma ahorro de memoria ni causa verificada. Generador y orquestador se registran por separado; no son consumo total del host.

### Criterios, incertidumbre y dictamen

- **Satisfactorios:** funcionalidad/postcondiciones, aislamiento, presupuesto/orden, cobertura de recursos y guardas muestreadas Gateway ≤0,10 core/64 MiB e incremento de pila ≤0,10 core/128 MiB.
- **Inconclusos:** aceptación absoluta **≤20 ms** y relativa **≤10 %**, porque exigían extremos superiores de intervalos válidos, no estimaciones puntuales. Ambos puntos están bajo sus límites; no se convierten por ello en PASS.
- **No evaluables:** precisión formal de semiancho 10 ms y condición completa de dedicación del host físico. Ausencia de otras cargas Docker verificada no acredita exclusividad de host/virtualización.
- **Incompatibles observados:** ninguno; esta ausencia no resuelve los criterios inconclusos/no evaluables.

El analizador preespecificado mantuvo los intervalos en **`null`**: no se justificó suficientemente independencia/estabilidad de doce bloques de una sesión, con caches persistentes y host virtualizado no exclusivo acreditado. No se afirma que un solo host haga imposible la independencia; los diagnósticos de orden/serie tampoco la prueban. Diferencia media con E3 primero **+0,7693 ms**, con E4 primero **+3,0019 ms**; primeros seis bloques **+0,1454 ms**, últimos seis **+3,6258 ms**. Se conservan como descriptivos, sin tests alternativos ni cambios de diseño. La precisión formal no se declara suficiente o insuficiente solo por la desviación observada.

La auditoría posterior pasó **20 comprobaciones**, sin tráfico nuevo ni ML, y concilió conteos, orden, estimadores, criterios, cuotas y huellas. Resultado SHA-256 **`ba00a7e6dda7e504649650ff5f416d34929c9a59f4a96abd6493b8c44699bd51`**; las 1.298 fuentes exportadas, cambios locales originales de Fermenta, F03/manifiesto y bancos/informes predictivos permanecieron intactos. Se retiró infraestructura temporal propia y secretos/dump sin errores, preservando volúmenes históricos.

**Dictamen científico:** campaña E3/E4 completada con continuidad funcional y coste descriptivo local bajo, condicionado a esta configuración HTTP, versión, cliente y carga secuencial. **Aceptación estadística de latencia inconclusa**, sin aprobación universal/SLO ni incumplimiento probado. No acredita captura transparente, coste ML, rendimiento distribuido, capacidad máxima o degradación. No se suman requests/lecturas a N=12 ni se repiten resultados predictivos. El tesista conserva las decisiones y el asesor su validación metodológica. **E5 no ejecutado y OE6.02 abierto; sin fusión de ramas.**

## 32. OE6.02 · Robustez y consistencia determinista del procesamiento asíncrono

**Base:** `57fe2ba`, Plan Maestro v1.13. Alcance autorizado: reutilizar pruebas OE6.02/OE6.03 y completar fallos de componentes con dobles y almacenamiento temporal, corrigiendo únicamente defectos reproducidos. [Evidencia agregada y matriz](../reports/oe6/oe602_robustez_componentes.json) · [Pruebas nuevas](../observation/tests/test_robustness.py) · [Pruebas existentes reutilizadas](../observation/tests/test_observation.py) · [Implementación](../observation/app.py). No se creó otro protocolo ni se reejecutaron campañas empresariales/predictivas.

### Criterios revisados y nivel de evidencia

La sección 10 exige contener errores de observación y contabilizarlos sin afectar al negocio. La evidencia integrada nominal OE6.03 de la sección 22 ya acredita administración, rechazo por identidad/revocación, segregación y procesamiento real de eventos ficticios. La campaña E3/E4 de la sección 31 solo acredita proxy sin observación; no sustituye fallos del circuito asíncrono ni E5. Los cortes históricos de las secciones 19–31 se conservan.

| Criterio pendiente/revisado | Resultado nuevo de componente | Evidencia integrada / pendiente |
|---|---|---|
| Motor indisponible | `URLError` determinista: estado `inference_failed`, contador y una llamada al doble, sin reinferencia | Caída real y continuidad empresarial: pendientes |
| Capacidad de cola agotada | Doble devuelve no admisible; handler produce `discarded/queue_full` y contador | No se indujo saturación, ni se validó Lua contra Redis real |
| Cola indisponible | Excepción de `enqueue`: descarte `queue_unavailable` conciliado | Fallo Redis integrado y respuesta empresarial: pendientes |
| Persistencia terminal fallida | Trigger SQLite aborta contador; transición completa revierte y deja `processing` recuperable | No acredita disco lleno, caída de volumen o fail-open empresarial real |
| Recuperación de `processing` | Estado y contador se recuperan juntos una vez; segunda ejecución recupera cero; fallo del contador revierte todo | Limitado al arranque de worker único, no coordinación distribuida |
| Entrega terminal repetida / evento sin fila | No se llama inferencia ni se duplica contador; retorno `ignored` | No promete transporte exactly-once |
| Conciliación de admisión/exclusión/descarte/rechazo | Caso histórico por delta reutilizado; descartes queue_full/unavailable nuevos conciliados | Antecedente integrado nominal conservado; no nuevo embudo integrado de fallos |
| Conciliación de terminales y pendientes | Cinco filas: un éxito, dos fallos (uno recuperado), una respuesta inválida y un queued pendiente; contadores terminales exactos | Pendientes se conservan; no se inventa un resultado de procesamiento |
| Persistencia totalmente caída antes del claim | Inferencia no llamada; `internal_failure` contenido incluso si falla su contador; fila sigue `queued` | **Ventana BLPOP→claim sin recuperación garantizada**, pendiente |
| Identidad/segregación | Pruebas administrativas negativas y agregados por app reutilizados | Integración OE6.03 ya acreditada, no repetida |

### Defectos reproducidos y correcciones

La primera ejecución de siete pruebas nuevas obtuvo **tres fallos** que se conservan como hallazgos en el informe:

1. **Entrega terminal duplicada:** se repetían inferencia y contador `processed`. Se cambió el claim a una actualización condicional `queued→processing`; si no afecta una fila, se ignora el evento. Una fila terminal/procesando no vuelve a reclamarse.
2. **Evento sin fila persistida:** el worker infería y devolvía éxito aunque el UPDATE no afectase ninguna fila. La comprobación de `rowcount` evita inferir sin claim confirmado.
3. **Resultado terminal sin contador:** al fallar la escritura de `processed`, ya existía `succeeded/benign` confirmado. `update_result` permite ahora guardar transición y contador en **la misma transacción SQLite**, condicionada a su estado previo. Un fallo hace rollback de ambos; permanece `processing` para recuperación posterior. Los descartes por cola y los fallos/respuestas inválidas usan también escritura conjunta, sin cambio del esquema ni recalcular contadores históricos.

Los errores SQLite que alcanzan el bucle worker se contienen con la misma pausa de un segundo usada ante Redis, sin reintentar inferencia del evento. Si tampoco puede persistirse `worker_internal_failure`, se evita una excepción secundaria: **no se afirma que ese contador exista durablemente durante caída total**. El retorno `internal_failure` no es una clasificación. Un fallo al persistir un terminal de inferencia puede propagarse hasta el bucle; la fila `processing` queda recuperable al siguiente arranque. No se incorporó un outbox, protocolo de ack ni un rediseño multiworker en esta corrección acotada.

### Ejecución y alcance de las pruebas

Resultado final: **22/22 pruebas aprobadas**, cero fallos y errores: **12 existentes + 10 nuevas**. Se usó la imagen local `sha256:0fc2e5657a3721cbfa00ffc30e2b79c88882252e414fbeaeab37af2a84ddcae5`, con código montado en solo lectura, raíz read-only, `--network none` y `/tmp` en tmpfs. Cada caso utiliza SQLite real independiente en un directorio temporal; las fallas son dobles o triggers SQL `RAISE(ABORT)`, sin motor F03 ni Redis real. Las diez pruebas nuevas invocan componentes directamente sin sockets. Las existentes reutilizan HTTP loopback dentro del mismo contenedor para handler/administración, con cola doble: **son pruebas de componentes, no el recorrido Compose Redis→F03 ni continuidad empresarial**.

```bash
docker run --rm --network none --read-only --tmpfs /tmp --entrypoint python \
  --mount "type=bind,src=$PWD/observation,dst=/evaluation,readonly" \
  ml-security-center-observation:dev \
  -m unittest discover -s /evaluation/tests -v
```

La capacidad agotada se representa mediante retorno falso del doble y verificación del script utilizado; esto no demuestra atomicidad/concurrencia Redis en ejecución real. Las predicciones benignas son salidas ficticias del doble, **no evaluaciones predictivas**. No hubo E3/E4, nuevas clasificaciones benignas, E5, capturas ampliadas, tráfico real ni acceso externo. El contenedor se retiró y no se montaron volúmenes históricos. Se verificaron hashes F03/manifiesto, colecciones e informes históricos idénticos a la base; las huellas de implementación/pruebas usadas constan en el informe.

### Límites persistentes y dictamen OE6.02

- **Redis/SQLite no comparten transacción.** `BLPOP` retira destructivamente el payload antes del claim SQLite; una caída o fallo previo al claim puede dejar una fila `queued` sin payload disponible. La prueba de persistencia totalmente caída reproduce ese límite; `recover_interrupted_results` solo recupera `processing`, no reconstruye sobres ni cierra arbitrariamente queued.
- Persistencia inicial, publicación en Redis y contador `admitted` siguen separados. Una interrupción entre ellos, una publicación ambigua o caída total de almacenamiento impiden garantizar conciliación global durable/exactly-once. Las nuevas transacciones resuelven consistencia local terminal, **no esas ventanas interalmacenes**.
- La recuperación de `processing` al arranque supone worker serial único; no se acredita seguridad con otro worker activo. Tampoco hay recuperación integrada demostrada de disco, proceso o Redis reales.
- Permanecen pendientes integrados obligatorios: continuidad empresarial ante inferencia/cola/persistencia fallidas, agotamiento real controlado sin estrés, captura/fidelidad y evaluación con observación habilitada. La autorización negativa integrada nominal ya existe; no se vuelve a exigir como si no estuviera acreditada.
- E3/E4 aporta coste de proxy convencional; su aceptación estadística sigue inconclusa y no acredita coste/degradación de observación. Las pruebas deterministas no reemplazan un E5 autorizado ni resuelven universalidad/TLS/retención productiva.

**Dictamen:** evidencia de robustez de componentes **ampliada y satisfactoria dentro de los casos deterministas**, con tres defectos locales reproducidos corregidos, recuperación idempotente de `processing` y contadores terminales atómicos. **OE6.02 permanece parcial y abierto**: subsisten recuperación/entrega interalmacenes y criterios integrados obligatorios sin acreditar. No se presentan dobles como degradación integrada ni se atribuye a la evidencia un cierre que no permite. El tesista dirige las decisiones y el asesor valida su alineación metodológica; **E5 no ejecutado, sin fusión de ramas**.

## 33. Consolidación científica y dictamen de factibilidad externa

**Base de cierre:** rama `feature/oe6-gateway`, commit `7fb6514` (resumen); F03/M02/bundle 1.2 congelado. Esta sección consolida exclusivamente las evidencias locales ya versionadas de OE2, OE5 y OE6. No se ejecutaron pruebas, inferencias, consultas externas ni campañas nuevas.

### 33.1. Matriz definitiva de cumplimiento

| Objetivo/área | Evidencia vigente | Dictamen de cierre |
|---|---|---|
| **OE6.01 — diseño y límites** | Plan Maestro v1.15, decisiones, protocolos, privacidad y límites por actividad | **Cerrado documentalmente**; no implica validez externa ni despliegue productivo |
| **OE6.02 — Gateway, cola, worker y observación** | Recorrido inicial de fixture, integración nominal OE6.03, pruebas de componentes y recuperación (`secciones 19–22, 32`) | **Parcial; abierto.** Casos deterministas aprobados; falta degradación integrada y quedan pérdidas posibles entre Redis/SQLite |
| **OE6.03 — administración multiaplicación** | Integración local web↔colector: dos identidades ficticias, rechazo cruzado/revocación, cinco eventos procesados, deltas y segregación (`sección 22`, `reports/oe6/oe603_integracion_20261207.json`) | **Acreditado dentro del recorrido local ejecutado**; no acredita despliegue multi-Gateway, TLS remoto, roles individuales ni salud real de SaaS |
| **Portabilidad funcional** | 14 operaciones HTTP de Inmobiliaria y postcondiciones; comparación de dos casos Laravel/Django (`secciones 28–29`) | **Acotada y descriptiva.** No demuestra captura transparente ni generalización predictiva |
| **OE5 / FI07, DS05** | Métricas internas P4 sobre 27.207 registros, incluidas métricas por clase e intervalos cotejados documentalmente (`dashboard-v1.json`, `docs/mvp07-02.md`) | **Validación interna conservada.** Registro de ejecución única sin lock verificable; etiquetas heredadas, no semánticamente independientes |
| **Evaluaciones benignas Fermenta/Inmobiliaria** | 34/34 y 14/14 concordancias benignas, cada banco con su denominador (`reports/oe6/benign_v1_evaluation/`, `inmobiliaria_benign_v1_evaluation/`) | **Descriptivas de bancos finitos.** No estiman FAR poblacional, recall de ataques ni Macro-F1 triclase externa |
| **E3 — ruta directa** | Doce bloques emparejados de campaña empresarial funcional | **Completado en la campaña E3/E4** |
| **E4 — Gateway proxy-only** | Misma campaña: 12 bloques; proxy convencional, observación deshabilitada | **Completado dentro de configuración local**, proxy y cliente medidos |
| **Coste del proxy E4−E3** | Media p95 emparejada +1,8856 ms (+1,9606 %); criterios absolutos/relativos sin intervalos válidos | **Descriptivo; aceptación estadística inconclusa** |
| **E5 — observación asíncrona en camino empresarial** | Ninguna campaña E5 ejecutada | **No ejecutado; no cumplido ni sustituido por OE6.03, pruebas dobles o E3/E4** |
| **Validación externa triclase de F03** | Ninguna reserva externa elegible acreditada en el inventario OE2 | **No acreditada; no factible con la evidencia disponible** |
| **Monitorización transparente integral** | Gateway/allowlist experimental solo cubren método/path y query limitado; Body no capturado; Livewire/body queda fuera | **No acreditada** |
| **Integridad del modelo/datasets** | Huellas F03/manifiesto y bancos congelados preservadas en actividades | **Conservados**, sin entrenamiento, modificación o reconstrucción |

### 33.2. Resultados científicos consolidados y denominadores

| Evidencia | Denominador / resultado | Alcance defendible |
|---|---|---|
| FI07 / DS05 | N=27.207; Macro-F1 99,48 %; omisiones 112/18.253; falsas alarmas 30/8.954 | Validación interna P4 contra etiquetas históricas. El cotejo de ejecución única no se resuelve por falta de artefacto de lock disponible |
| OE2 Fase 3A | 126.969 predicciones fuera de pliegue por condición en el desarrollo agrupado P4 | Comparación interna de tratamientos; T2/T3 no superaron criterio principal frente a T1; no es prueba externa |
| Fermenta, banco benigno | 34/34 benignas concordantes; 0 falsas alarmas/errores observados | Una aplicación y proyecciones declarativas; selección intencional y dependencias, sin garantía poblacional |
| Inmobiliaria, banco benigno | 14/14 benignas concordantes; 0 falsas alarmas/errores observados | Segundo caso y sus proyecciones; referencias ratificadas por diseño, no mensajes HTTP completos/replayables |
| E3/E4 | 120 suites medidas + 24 calentamientos; 12 bloques; cero errores de flujo. Δp95 medio +1,8856 ms / +1,9606 % | Coste descriptivo del proxy convencional local. Criterio de aceptación de latencia **inconcluso**, no PASS ni fallo demostrado |
| Robustez asíncrona determinista | 22/22 pruebas de componentes; tres defectos locales corregidos | No es evidencia de caída real de Redis/F03 ni de fail-open empresarial extremo a extremo |
| OE6.03 integrado | Cinco eventos ficticios procesados y segregados en el recorrido local acreditado | Integración nominal real en esa sesión; no prueba E5 ni degradación bajo fallo |

Estos denominadores pertenecen a preguntas y unidades distintas: no se suman para aumentar N. Los bancos benignos no contienen ataques etiquetados; no sustentan recall SQLi/XSS. FI07 es interna y el registro `execution_lock` sigue nulo en el snapshot oficial; la mera huella `evaluation.json` citada en P1 no proporciona un lock local cotejable. El estado definitivo es **pendiente de cotejo**, no evidencia de incumplimiento ni permiso para reconstruir el identificador.

### 33.3. Factibilidad externa triclase y objetivos originales

La revisión documental OE2/Fase 1C acredita **cero colecciones nuevas elegibles** para constituir una reserva confirmatoria. Los candidatos revisados tienen al menos una carencia indispensable: unidad distinta o mixta (texto, URL, JSON o eventos DOM), etiqueta no acreditada por solicitud, linaje/independencia desconocidos, licencia/permiso del derivado no verificados o soporte por aplicación/captura insuficiente. El corpus de desarrollo tiene clases y métricas internas, pero una partición de filas/componentes del mismo linaje no se convierte retroactivamente en una reserva externa independiente para F03.

En consecuencia, es defendible sostener **rendimiento interno condicionado a P4 y sus etiquetas históricas**, junto con resultados funcionales/benignos descriptivos y límites de integración. No es defendible afirmar validación externa triclase, generalización a SaaS inéditos, corrección semántica independiente de todas las etiquetas ni eficacia de monitorización transparente. Si el objetivo aprobado requiere esos resultados externos, permanece no satisfecho; su cambio o delimitación formal corresponde al tesista y al asesor por el proceso académico aplicable, no a esta consolidación.

### 33.4. Límites definitivos y trabajos futuros

1. **Cotejo FI07:** falta evidencia local del lock/registro de ejecución única. El snapshot guarda experimento e informe agregado, pero `execution_lock` es `null`; conservar el pendiente hasta que aparezca una fuente primaria verificable y autorizada.
2. **Independencia/etiquetas:** OE2 documenta captura dominante, genealogías no resueltas y etiquetas heredadas; D02 registra cero revisión semántica independiente acreditada. La factibilidad triclase exige nueva evidencia de custodio, unidad, clase, linaje, permisos y reserva independiente antes de cualquier confirmación.
3. **Observabilidad/fidelidad:** el colector actual no captura bodies y su allowlist no representa los flujos Livewire principales. La minimización es una decisión de seguridad, pero reduce cobertura; no se puede inferir la distribución o exactitud de tráfico no elegible.
4. **Consistencia duradera:** SQLite y Redis no son transaccionales en conjunto. BLPOP puede retirar un evento antes del claim; admisión y contadores también abarcan operaciones separadas. La corrección local de transiciones terminales evita doble inferencia/conteo en los casos probados, no garantiza exactly-once ni recuperación de queued huérfanos.
5. **E5 y degradación:** indisponibilidad de motor, saturación, persistencia y continuidad empresarial se cubrieron con dobles, no mediante una campaña de integración bajo fallos. E5 no puede darse por ejecutado.
6. **E3/E4:** campaña terminada y documentada; la aceptación estadística del coste de latencia es inconclusa por supuestos no justificados. No extrapolar a E5, producción, redes distribuidas, TLS o capacidad máxima.
7. **Uso operacional:** Compose local reúne producto académico y fixture QA. Requiere secretos locales, loopback y configuración del operador; la presencia de un gateway no equivale a despliegue productivo ni a autorización automática de una integración.

Trabajos futuros, sujetos a decisiones y autorizaciones separadas: localizar/cotejar el lock FI07 desde fuente primaria; inventario agregado con custodios para reserva externa; ratificación de pregunta y métricas externas; decidir si el alcance aprobado admite E5 pendiente; diseñar una prueba integrada segura de degradación/conciliación y resolver cómo reportar ventanas interalmacenes; delimitar/autorizar cualquier política de observación fiel compatible con privacidad; completar revisión semántica independiente si la pregunta exige concordancia con verdad de referencia.

### 33.5. Dictamen de cierre de rama

**Cierre técnico-documental del prototipo OE6 en esta rama:** alcanzable y recomendado en el alcance implementado, preservando explícitamente OE6.02 parcial/abierto. Están documentados la arquitectura local, administración/segregación nominal, portabilidad funcional acotada, evaluación descriptiva de bancos benignos, viabilidad/campaña E3/E4 y robustez determinista de componentes. No se cierran E5 ni la validación externa triclase; la aceptación estadística E3/E4 queda inconclusa. El registro FI07 permanece pendiente de cotejo. El modelo y datasets permanecen congelados.

**Dictamen científico:** el prototipo demuestra factibilidad técnica y ciertos recorridos locales autorizados; no demuestra un monitor transparente integral, robustez asíncrona extremo a extremo bajo fallos reales ni generalización predictiva externa. La evidencia interna FI07, los bancos benignos y las métricas operativas se mantienen separados por denominador y alcance. No se modifica unilateralmente el objetivo de la tesis: el tesista decide su suficiencia y el asesor valida alineación metodológica.

**Propuesta de rama:** considerar `feature/oe6-gateway` lista para revisión académica y eventual integración documental/código a `main`, sujeto a decisión expresa del tesista, validación metodológica del asesor y proceso de revisión del repositorio. Este dictamen **no autoriza ni ejecuta la fusión**.

## 34. OE6 · Visualización local de resultados observacionales

**Alcance:** vista de detalle accesible desde cada tarjeta de Aplicaciones, protegida por el mismo middleware/sesión administrativa y el mismo token local hacia el colector. Consume el endpoint administrativo interno de detalle; el colector filtra por `integration_id` antes de agregar o paginar. El filtro temporal es una lista cerrada: últimas 24 h, 7/30/90 días o todo el historial. La tabla presenta hasta 50 filas por página.

| Vista | Campos usados | Interpretación |
|---|---|---|
| Resumen temporal | Número de filas persistidas, clasificaciones `succeeded` con prediction, errores según estado persistido | Conteos del periodo e integración seleccionados; no tasa de calidad ni total de solicitudes SaaS |
| Distribución | `prediction` entre `benign`, `sqli`, `xss` de clasificaciones exitosas | Predicciones de F03, no ataques/incidentes confirmados; no calcula recall o FAR |
| Estados y errores | Conteos por `queued`, `processing`, `succeeded`, `inference_failed`, `invalid_response`, `discarded`, y error codes persistidos | Incluye pendientes; `errors` suma fallos de inferencia, respuestas inválidas y descartes, no inferencias de fallos no persistidas |
| Latencias | Número de valores, media, mínimo y máximo de `inference_ms`, `queue_ms`, `processing_ms`, `worker_ms`, `observation_ms` | Solo campos no nulos almacenados. No se inventan percentiles ni se interpola historial ausente |
| Historial | Hora, estado, prediction, modelo/versión, latencias disponibles y código de error; 50 filas/página | Sin event_id, URI, method, query, body, cabeceras, cookies, clave de integración ni datos personales |

No se agrega migración ni cambio de esquema, retención, modelo, contrato o endpoint de recepción. La consulta usa las tablas `integration_applications`/`observation_results` existentes y parámetros SQL; la respuesta de Laravel aplica una lista explícita de campos permitidos. La autorización se aplica también al GET de detalle, no solo al listado. El id de integración delimita toda agregación e historial y las pruebas incluyen otra integración para detectar contaminación cruzada.

**Validación de esta actividad:** pruebas focalizadas Laravel verifican autenticación, filtro y query administrativa, salida minimizada, enlace desde tarjeta y 404 de aplicación inexistente; pruebas de colector usan SQLite temporal para agregados, periodo, códigos/estados, segregación, campos expuestos y paginación. El build web no cambia dependencias. Estas pruebas de vista/API no acreditan nueva campaña integrada, resultados visibles de la campaña histórica ni observación productiva; los volúmenes/datos existentes no se consultaron ni se migraron para esta tarea.

**Dictamen:** presentación local funcional de métricas que el esquema ya conserva, con detalle por aplicación y periodo. El historial representa eventos admitidos/persistidos, no captura íntegra de tráfico; exclusiones anteriores a admisión y fallos que no alcanzan SQLite no aparecen como observaciones individuales. La interfaz no corrige la ventana Redis/SQLite ni convierte predicciones en referencias. Se mantienen el cierre y limitaciones de la sección 33: **OE6.02 parcial/abierto, E5 no ejecutado y validación externa triclase no acreditada**.

## 35. OE6 · Verificación de la visualización de resultados

### Segregación, autorización y presentación

La ruta de detalle vive dentro del grupo protegido `EnsureOe6Admin` y llama al API administrativo existente con el token local ya configurado. La nueva ruta del colector autoriza primero y después filtra todos los agregados e historial por un único `integration_id`; no acepta IDs de aplicación desde filas o filtros del cliente, ni incorpora datos de otra integración. Laravel verifica que el identificador de la respuesta coincida con el solicitado y aplica una lista permitida antes de renderizar.

La pantalla muestra:

- Totales de filas observacionales persistidas, clasificaciones satisfactorias y estados de error/descarte para el periodo elegido.
- Conteos benign/SQLi/XSS solo entre salidas `succeeded` con prediction; el texto indica expresamente **predicciones**, no ataques confirmados.
- Estados queued/processing/terminales y códigos de error permitidos.
- Muestras, promedio, mínimo y máximo de las latencias existentes (`inference_ms`, `queue_ms`, `processing_ms`, `worker_ms`, `observation_ms`). Si un campo es nulo, se reporta el conteo disponible y no se imputa. No se calculan percentiles nuevos.
- Tabla de actividad de 50 filas por página, filtrable por 24 horas, 7, 30 o 90 días y todo el historial.

El historial solo expone timestamps, status, prediction, identidad/versiones del modelo, latencias y error_code. Se omiten event_id, URI, Method, Query, Body, headers, cookies, integración secreta y PII. Las expresiones SQL de campos de latencia usan una lista de columnas fija; el periodo, ID, limit y offset son parámetros. Sin DB/colector disponible, se muestra indisponibilidad y no ceros sintéticos. 404 se conserva para integración inexistente. Las respuestas del API con campos extra son reducidas en Laravel al esquema mínimo permitido.

### Pruebas y alcance

Las pruebas focalizadas web verifican la sesión administrativa, link desde la tarjeta, filtro enviado al servicio, renderizado de agregados, exclusión de campos extra sensibles, validación del periodo, 404 y rechazo de respuesta con identidad distinta. Las pruebas del colector comprueban filtros temporales, campos minimizados, agregados, error codes, aislamiento A/B y paginación de 50 elementos.

**Verificación:** once pruebas PHPUnit focalizadas y 68 aserciones aprobadas; suite Python del colector/robustez, **26 pruebas aprobadas**; Laravel Pint aprobado; `npm run build` aprobado. El build conserva el aviso existente de Fontaine opcional; no se añadió dependencia. No se consultaron volúmenes persistentes ni se inició Compose; no se ejecutaron nuevas campañas. La presentación se validó con fixtures ficticias, agregados históricos OE6.03 autorizados y respuestas simuladas. Esto no constituye una repetición de OE6.03 integrada ni una demostración con producción. La capa implementada consulta el esquema vigente, pero en esta actividad la muestra histórica no se visualizó mediante lectura de su volumen.

### Limitaciones de interpretación

“Observaciones” son filas persistidas, no todas las solicitudes que pasaron por el proxy. Exclusiones antes de elegibilidad, llamadas no recibidas y eventos perdidos antes de persistencia no aparecen en el historial. “Clasificaciones” son resultados de estado succeeded, no exactitud. “Errores” suma fallos de inferencia, respuestas inválidas y descartes que sí tienen fila. La persistencia interalmacenes y las ventanas de pérdida de OE6.02 continúan; la vista no las repara ni infiere sus conteos. Los promedios/valores extremos describen solo los valores existentes y no son SLO, p95 ni cobertura predictiva.

**Dictamen:** visualización local protegida, por integración y periodo, de resultados operativos ya disponibles, con historial minimizado. No añade datos al colector ni altera modelo/contrato. Mantiene todas las limitaciones previas: **OE6.02 parcial y abierto, E5 no ejecutado, validación externa triclase no acreditada y sin generalización predictiva**.

## 37. OE6.02 · Perfil de operaciones empresariales Fermenta QA

El [protocolo Fermenta QA, sección 16](OE6_Fermenta_QA_Protocolo.md) define el adaptador, el contrato y los scopes. La extensión se restringe al integration ID dedicado, usa el collector existente y mantiene intactos F03/M02 1.2, preprocesamiento y `oe4.http.v1`.

- GET/HEAD exactos de catálogo, clientes, pedidos, ventas, inventario y consultas usan campos de método/path/query permitidos; query solo se conserva cuando todas sus claves/valores pasan el mapa por ruta y el body está ausente.
- POST `/livewire/update` se interpreta localmente como `components[].snapshot/updates/calls`; snapshot/memo/CSRF no se transmiten. Solo se exportan alias permitidos, nombres de acción y escalares de campos autorizados. El Body resultante es una proyección de solicitud real marcada `partial`, no un replay ni una captura íntegra.
- Cada solicitud excluida genera un registro central minimalizado con reason code, integration ID y scope `non_classifiable`, sin method/path ni contenido original. La clasificación admitida guarda scope `complete` o `partial`; filas anteriores conservan `unknown`.
- El API y Dashboard separan solicitudes observadas, clasificaciones, excluidas, fallidas, pendientes, distribución de scope y latencias; errores de envío con collector caído permanecen locales, ya que no se puede registrar centralmente en su indisponibilidad.

### Evidencia técnica y estado manual

Suite del collector: **21 pruebas**; Fermenta: **9 pruebas específicas**; Dashboard web: **11 pruebas feature**. Se cubren GET completo, Livewire parcial, creación/actualización/ajuste/cancelación bajo acciones actuales, filtros, privacidad, exclusión, persistencia, scope y los agregados de UI. Migración SQLite aditiva: 118 resultados anteriores preservados y scope desconocido. Servicios actualizados: collector/worker, PHP Fermenta y web; inference, MySQL y Redis no fueron reconstruidos ni reiniciados.

Inventario de rutas confirma que los módulos revisados usan Livewire POST para modificaciones; no hay APIs de negocio PUT/PATCH/DELETE para esos flujos. La acción `toggleStatus` es desactivación lógica y la anulación es cancelación, no borrado físico. El perfil no inventa ni habilita esas operaciones.

Al despliegue local, el integration detail tenía **19 filas terminales existentes**, todas `succeeded` benign y con representación `unknown`. Un snapshot posterior muestra **34** en total: 19 legacy, cuatro nuevas `complete` clasificadas y once exclusiones `non_classifiable`; no existen filas nuevas `partial`. Las cuatro rutas GET/HEAD clasificadas no conservan Path y no pueden atribuirse a un módulo concreto. Los contadores Fermenta permanecieron sin reset (268/236/78/78/5 en observed/excluded/submitted/collector_accepted/failed); sus deltas frente al corte inmediatamente anterior (253/225/63/63/5) reconcilian las 15 filas nuevas. Los once registros de exclusión usan reason code genérico del despliegue previo; se afina categorización para observaciones siguientes, sin reclasificar filas. El collector, worker y Dashboard responden desde sus servicios actualizados; no se ejecutaron escrituras empresariales de producto ni se atribuyen las cuatro clasificaciones a una acción determinada. La creación/edición desde navegador requiere la demostración autenticada del tesista; no se emiten eventos por comandos.

**Dictamen:** integración de código lista para demostración manual con exclusiones/scopes visibles, datos históricos preservados y contrato/modelo intactos. Hay nuevas clasificaciones GET completas, pero no se acredita todavía la creación/modificación Livewire solicitada: no hay filas partial nuevas y las filas minimizadas no permiten atribución de path. Búsquedas libres/datos personales, componentes/métodos no mapeados, batches mixtos, PUT/PATCH/DELETE inexistentes y borrado físico quedan excluidos/no soportados. **OE6.02 permanece abierto hasta que la tesista compruebe operaciones reales desde UI; no se declara cobertura completa ni E5.**
