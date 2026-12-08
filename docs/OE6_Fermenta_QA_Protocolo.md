# OE6.04 · Preparación de Fermenta QA y protocolo propuesto

**Versión:** 1.2 · mediciones del 7 de diciembre y cierre del 8 de diciembre de 2026. **Estado vigente:** validación HTTP, evaluación nativa y comparación operativa preliminar por sondas explícitas realizadas; E3–E5 no ejecutados. **Referencias ML Security Center:** preparación `dfd0796`–`3821e11`, validación `d051323`, rama `feature/oe6-gateway`. [Plan Maestro](Plan_Maestro_OE6.md), secciones 23–25. [Preparación histórica](../reports/oe6/oe604_fermenta_preparacion.json) · [Validación HTTP y nativa](../reports/oe6/oe604_fermenta_validacion_20261207.json). Las secciones 1–7 conservan el corte preparatorio; las secciones 8–9 actualizan resultados y pendientes.

## 1. Autorización, versión y aislamiento

El tesista autorizó expresamente en esta sesión preparar y ejecutar operaciones funcionales legítimas en una copia QA de `~/projects/Fermenta`, fijada en **`fb7e385b4451a2ef5887d2fb9f2941d3ab2c6789`**. Se excluyeron los cambios locales preexistentes. No se seleccionó `Fermenta-Laboratorio-Seguridad`, cuya rama y versión son distintas.

- Árbol Git seleccionado: `da84ac899c8436ce38e14fa959940ccbd756c752`; mensaje de referencia `docs(release): preparar v1.3.0`, sin inferir de ello una versión productiva desplegada.
- Dependencias instaladas desde el lock seleccionado: Laravel 12.64.0, Livewire 3.6.4 y PHPUnit 11.5.56. Runtime funcional: PHP 8.3.37 en la imagen local `sha256:dae31eb1302666447097e6e217b24d9f962e0572407136b036902375d45071ef`. No se actualizaron dependencias.
- Copia independiente: `/tmp/opencode/fermenta-qa-fb7e385`, directorio 0700. No se copiaron configuraciones del entorno activo; los ejemplos `.env*` del archivo Git se retiraron de la copia, sin cargar su contenido. No se abrió `.env` de Fermenta.
- Runtime ejecutado con `--network none`, sin publicación de puertos, Gateway, workers empresariales ni servicios externos. Base SQLite QA nueva y snapshot restaurable, ambos 0600. No se utilizó `DatabaseSeeder`, que no es una fuente autorizada para este ensayo.
- Autenticación, policies, permisos y tenancy permanecen en el código original. Las pruebas de componentes usan cuentas ficticias con `actingAs` y los permisos que sus propias fixtures otorgan; no equivalen a un login HTTP de navegador ni desactivan los controles del despliegue original.

## 2. Datos ficticios y restauración

El inicializador externo [seed.php](../benchmarks/fermenta_qa/seed.php) reutiliza `Tests\Feature\DomainTestHelpers` de la versión fijada, en una transacción. Comprueba entorno `testing`, conexión SQLite y ruta exclusiva `/app/oe604-qa.sqlite`; rechaza una base con empresas existentes. No modifica archivos empresariales.

| Dato inicial | Cantidad/condición |
|---|---|
| Empresa y sede técnica MAIN | 1 y 1; tenant explícito |
| Cuenta técnica ficticia | 1; contraseña aleatoria no conservada en claro, sin credenciales reales |
| Clientes | 1, alias ficticio; documento sintético solo dentro de QA |
| Productos de compra/venta | 2, SKU `QA-ART-001/002`, stocks 100 y 50, precio de venta 10 |
| Pedidos y ventas iniciales | 0 y 0 |
| Catálogos auxiliares | Categoría, unidad, dos turnos, métodos de pago y comprobante creados por los helpers |

La baseline persistente sirve como punto de partida, no como reproducción de todos los estados de las pruebas. Los casos de pedidos crean sus propios productos de panadería y los de ventas abren caja con sus fixtures; se regeneran por prueba mediante `RefreshDatabase` en SQLite `:memory:`. Los valores aleatorios de las factories no son IDs ni muestras poblacionales independientes.

Se acreditó la restauración modificando únicamente el nombre ficticio de la empresa en la base QA y recuperándolo desde el snapshot verificado; se comprobaron también los stocks iniciales. No se copiaron bases operativas. La cuenta de la baseline no proporciona un acceso interactivo listo para navegador: el aprovisionamiento de una cuenta QA con credenciales temporales y permisos concretos queda pendiente si se requiere esa modalidad.

### Reproducción de la preparación

Ejecutar desde ML Security Center con Docker disponible y la imagen runtime indicada; usar una carpeta QA nueva. La instalación de dependencias puede requerir acceso al registro de paquetes; la ejecución funcional posterior permanece sin red.

```bash
QA=/tmp/opencode/fermenta-qa-fb7e385
test ! -e "$QA" || exit 1
mkdir -m 700 "$QA"
git -C "$HOME/projects/Fermenta" archive fb7e385b4451a2ef5887d2fb9f2941d3ab2c6789 | tar --exclude='.env*' -x -C "$QA"
composer --working-dir="$QA" install --no-interaction --prefer-dist
python3 benchmarks/fermenta_qa/prepare.py seed "$QA" --runtime-image sha256:dae31eb1302666447097e6e217b24d9f962e0572407136b036902375d45071ef
python3 benchmarks/fermenta_qa/prepare.py restore "$QA"
python3 benchmarks/fermenta_qa/validate_fixtures.py
```

`prepare.py` limita las rutas a `/tmp/opencode`, verifica la huella del lock y rechaza `.env`, `.env.testing` o configuración cacheada. La restauración requiere la huella local del snapshot; no debe ejecutarse mientras otro proceso usa la base. El código de negocio debe provenir del archivo Git fijado, no del árbol de trabajo con cambios locales.

## 3. Flujos disponibles y evidencia funcional

| Área | Entradas/rutas identificadas | Verificación efectuada en código original |
|---|---|---|
| Productos | `/products/purchase-sales`, `ProductForm::save` | Creación con unidades de compra, `ProductAndStockTest::test_product_creation_saves_purchase_units`. La edición declarada en la fixture predictiva no se acreditó de extremo a extremo. |
| Clientes | `/clients`, `Clients\ClientForm` | Búsqueda de persona ficticia local y reutilización/actualización para crear cliente; `test_persona_local_encontrada` y `test_persona_existente_sin_cliente_se_actualiza_y_se_reutiliza`. Proveedor documental doble, sin consulta externa. |
| Pedidos | `/orders`, `Orders\OrderForm` | Cálculo del carrito y creación con DTOs por Livewire; `test_order_form_calculates_totals_using_service` y `test_order_creation_with_dtos`. |
| Ventas/POS | `/sales-point`, `Sales\SalesPoint`, `CreateSaleAction` | Renderizado y agregado al carrito; creación de venta con caja abierta y descuento de stock. |
| Inventario | `/production/stock-movements`, `StockAdjustmentForm` | Saldo inicial y ajuste autorizado desde componente; `test_saldo_inicial_aumenta_stock_y_crea_opening_balance` y `test_ui_con_permiso_registra_ajuste`. |
| Consultas | `/sales/accounts-receivable`, `AccountsReceivable::render` | Consulta de saldos separada por empresa, `test_accounts_receivable_component_does_not_mix_sales_between_tenants`. Sin validación HTTP completa de esa ruta. |

Resultado: **12 pruebas, 44 aserciones, 0 fallos y 0 errores**. Se ejecutó un bloque de 11 pruebas/42 aserciones y un caso adicional de ajuste UI/2 aserciones. PHPUnit informó **33 deprecaciones** en el primer bloque, relacionadas con la suite original; no se alteró Fermenta para silenciarlas. No son métricas del modelo ni latencias empresariales.

Archivos: `tests/Feature/ProductAndStockTest.php`, `Livewire/Clients/ClientFormTest.php`, `Orders/OrderRefactoringTest.php`, `Sale/CreateSaleTest.php`, `Livewire/SalesPointTest.php`, `Products/OpeningAndAdjustmentStockTest.php`, `Reports/ReportTenantIsolationTest.php` (todos bajo `tests/Feature/`). Para reproducir la selección, ejecutar el siguiente filtro sobre esos siete archivos en un contenedor con montaje de la copia en `/app`, `--network none`, `--entrypoint php`, `APP_ENV=testing` y una `APP_KEY` aleatoria efímera:

```bash
docker run --rm --network none --user "$(id -u):$(id -g)" --entrypoint php \
  --mount "type=bind,src=$QA,dst=/app" \
  --env APP_ENV=testing \
  --env APP_KEY="$(php -r 'print("base64:".base64_encode(random_bytes(32)));')" \
  --env DOCUMENT_LOOKUP_ENABLED=false \
  sha256:dae31eb1302666447097e6e217b24d9f962e0572407136b036902375d45071ef \
  vendor/bin/phpunit --configuration phpunit.xml \
  --filter '::(test_product_creation_saves_purchase_units|test_persona_local_encontrada|test_persona_existente_sin_cliente_se_actualiza_y_se_reutiliza|test_order_form_calculates_totals_using_service|test_order_creation_with_dtos|puede_crear_venta_con_caja_abierta|decrementa_stock_al_crear_venta_confirmada|puede_renderizar_componente|puede_agregar_producto_al_carrito|test_saldo_inicial_aumenta_stock_y_crea_opening_balance|test_accounts_receivable_component_does_not_mix_sales_between_tenants|test_ui_con_permiso_registra_ajuste)$' \
  tests/Feature/ProductAndStockTest.php \
  tests/Feature/Livewire/Clients/ClientFormTest.php \
  tests/Feature/Orders/OrderRefactoringTest.php \
  tests/Feature/Sale/CreateSaleTest.php \
  tests/Feature/Livewire/SalesPointTest.php \
  tests/Feature/Products/OpeningAndAdjustmentStockTest.php \
  tests/Feature/Reports/ReportTenantIsolationTest.php
```

No se repitieron las validaciones de ML Security Center OE6.03 ni se ejecutó la suite completa de Fermenta. El smoke funcional no acredita un despliegue Nginx/PHP-FPM/MySQL/Redis equivalente a empresa, concurrencia ni comportamiento completo de navegador.

## 4. Entradas explícitas y dos canales separados

[fixtures.json](../benchmarks/fermenta_qa/fixtures.json), versión `oe604.fermenta.explicit.v1`: **12 entradas**, dos por cada área, 6 GET y 6 POST. Hay 1 query presente (`page=1`), 11 ausentes, 6 bodies JSON presentes y 6 ausentes. Cada sobre contiene Method, Path, Query y Body con estado/raw y versión `oe4.http.v1`. La referencia funcional prefijada es `benign`; no depende de una predicción.

Las seis entradas JSON son **proyecciones sintéticas de updates/calls de negocio representativas de Livewire**, no payloads capturados. Omiten snapshot/checksum/memo, tokens CSRF, credenciales y estado de sesión. Son válidas para el contrato de entrada F03, pero **no mensajes Livewire completos ni replayables**, y sus IDs son ficticios. Tampoco son una representación fiel acreditada de cada transacción empresarial; esa limitación debe acompañar cualquier resultado futuro.

- **Canal funcional:** la aplicación original ejecuta sus pruebas autorizadas con sus propios datos, autenticación de prueba y reglas. No se interceptan ni duplican sus solicitudes.
- **Canal explícito previsto en la preparación:** un ejecutor separado podrá pasar exclusivamente estos sobres declarados a la inferencia nativa congelada. Deberá asociar campaña e integración en metadatos externos al sobre, segregados por aplicación; no añadir campos al contrato ni transmitir cookies/snapshots. En el corte v1.0 no se había ejecutado esa inferencia; su resultado posterior figura en la sección 8.2. No se implementó una ingesta nueva para bodies.

El validador usa solo `parse_http_json` y los límites vigentes; no carga el bundle. **Corte preparatorio: 12/12 sobres válidos, 0 inferencias**. La inspección estática con `inspect_observation` del colector dio **0/12 elegibles**: seis exclusiones por path y seis por body no capturado. No se enviaron estos casos al receptor. No se cambia la allowlist ni se intenta hacerlos elegibles artificialmente.

## 5. Identidad exclusiva preparada

**Actualización v1.1:** la identidad descrita en este corte preparatorio fue revocada y su archivo de clave eliminado durante la validación posterior; ver sección 8.3. No existe una identidad activa lista para campaña.

Se registró `Fermenta QA fb7e385`, ID **`int_81505426fff04eb79888f7a46a528af9`**, mediante el API administrativo existente autenticado, y se dejó en estado **`inactive`**, con 0 observaciones, clasificaciones y errores. Se inició únicamente colector/Redis para el aprovisionamiento, sin Gateway ni inferencia; luego se retiraron los contenedores conservando los volúmenes.

La clave de integración queda exclusivamente en `/tmp/opencode/oe604-fermenta-qa-identity.json`, permisos 0600; no se versiona ni se muestra en la evidencia. Es custodia local temporal, no un almacén empresarial permanente: antes de una campaña el tesista debe trasladarla a su gestor de secretos o revocar y emitir una nueva identidad si se pierde. El registro conserva solo su hash. Los secretos efímeros de aprovisionamiento se eliminaron. No se configuró esta identidad en ningún Gateway ni se conectó Fermenta a ML Security Center.

## 6. Protocolo experimental a ratificar antes de ejecutar

1. Congelar commit, locks, imagen runtime, versión/hash de fixtures, snapshot inicial y campaña. Registrar ID de integración sin publicar la clave. Mantener el mismo estado inicial por flujo; fijar fecha/hora de negocio y condiciones de caja, precios y stock cuando proceda.
2. Separar resultados funcionales de clasificación explícita y de rendimiento E3–E5. Cada fixture predictiva tendrá una sola evaluación por campaña prefijada; repeticiones de carga no aumentan el tamaño de muestra predictiva independiente. No ajustar contenidos tras ver predicciones ni comparar variantes para buscar evasión.
3. Registrar por sobre estados mutuamente excluyentes: no ejecutado, rechazo de contrato, fallo de procesamiento, pendiente al corte o clasificación exitosa. Referencia benigna derivada de fixture/flujo conocido; no inferida de HTTP 200 ni de F03. Contabilizar fallos funcionales por separado.
4. Reportar **N planificadas, intentadas, válidas, clasificadas, benignas correctas, falsas alarmas, errores y pendientes**. FAR = predicciones `sqli`/`xss` sobre benignas con clasificación exitosa. Cobertura efectiva = clasificadas/planificadas y cobertura por flujo/formato/campo; declarar cualquier denominador cero como no estimable. No reportar recall de ataques, macro-F1 triclase ni generalización desde esta muestra benigna.
5. Medir separadamente parsing+vectorización+predicción nativa, inferencia informada por servicio, espera de cola, demora total observacional y latencia empresarial desde cliente. Para muestras ordenadas usar cuantiles de rango más próximo `x[ceil(p*n)-1]`, reportando N y limitación de colas pequeñas; no deducir p99 estable de 12 casos.
6. Para E3/E4/E5 conservar versión, datos, operaciones, recursos, calentamiento, concurrencia y orden comparables; restaurar estado entre corridas. E3 sin proxy, E4 proxy sin observación, E5 observación asíncrona. Contrastar diferencias de p95 y cambios relativos solo con base positiva y mismas unidades. El canal explícito de fixtures no sustituye el coste de captura/admisión de E5.
7. Publicar agregados por aplicación/campaña/flujo y formato. Mantener IDs de caso solo para conciliación local, sin contenido empresarial ni credenciales en evidencias. Registrar errores con códigos fijos y retención aprobada. Conservar F03/modelo/manifiesto/preprocesamiento intactos.

**Decisiones metodológicas pendientes del tesista y validación del asesor:** tamaño de muestra y precisión deseada; sesiones/agrupaciones independientes; repeticiones y concurrencia; calentamiento/orden/semilla; ventana de drenaje y criterio de cierre; presupuesto p95/p99/recursos; umbrales FAR, cobertura y pérdidas; retención y criterio de interrupción. No se asignaron números aprobados ni se calculó un PASS experimental a posteriori.

## 7. Pendientes y dictamen del corte preparatorio v1.0

- **OE6.02 sigue abierto:** faltan evidencias integradas de indisponibilidad, saturación, continuidad y latencia comparativa, además de fidelidad de representación. Esta preparación no cierra esos criterios.
- El perfil actual no cubre las rutas ni cuerpos de Fermenta: 0/12 fixtures elegibles. Antes de E5 se debe resolver metodológicamente qué se observará y autorizar por separado cualquier cambio necesario; aquí se mantiene la captura intacta.
- Falta preparar y acreditar la topología QA empresarial equivalente, acceso interactivo si se requiere, fixtures completos por campaña y controles de red. La modalidad entre hosts requeriría transporte seguro; esta actividad no habilita recepción remota.
- El ejecutor de evaluación explícita con asociación persistente por aplicación/campaña aún debe acordarse; el colector actual no ingiere bodies y los resultados del Laboratorio no sustituyen la segregación observacional.
- La muestra de 12 proyecciones es preparatoria, no evidencia de rendimiento ni de exactitud sobre transacciones Livewire reales. No hay tráfico real ni experimento E3–E5.

**Dictamen:** versión y autorización fijadas; QA headless aislado con baseline ficticia/restauración acreditada, flujos seleccionados verificados, entradas declaradas y una identidad exclusiva inactiva preparados. **Preparación parcial y reproducible; no listo para el experimento definitivo E3–E5** hasta resolver los pendientes técnicos y metodológicos anteriores. No se incorporó Inmobiliaria ni se modificó la lógica empresarial de Fermenta.

## 8. Validación HTTP empresarial y evaluación nativa independiente

### 8.1. Topología y ejecución funcional

Se reutilizó la copia autorizada `fb7e385`, sus dependencias lock y la receta ficticia de preparación. La baseline SQLite acreditada se conservó; no se repitieron las pruebas previas de componentes ni restauración. Para este canal se creó una base **MySQL nueva** mediante las migraciones originales y una extensión explícita de la receta ficticia: proveedor, empleado asociado al operador, producto de panadería y caja abierta. No se convirtió la SQLite en una base empresarial ni se copiaron datos operativos.

La topología [compose.http.yaml](../benchmarks/fermenta_qa/compose.http.yaml) incluye **Nginx → PHP-FPM, MySQL 8, Redis 7, worker y Reverb**, en una red `internal: true`, sin puertos publicados. Un cliente efímero accede por el alias interno `app.fermenta.test`. PHP ejecuta `APP_ENV=qa`, no `testing`; no se usó `actingAs` ni se desactivaron middleware, autorización, tenancy, CSRF o firma de snapshots. Se verificaron los requisitos de plataforma del lock y se compilaron assets con Node 20/Vite 7, sin actualizar dependencias.

Versiones observadas: PHP 8.2.33, MySQL 8.0.46, Redis 7.4.11 y Nginx 1.31.4. Laravel 12.64.0 y Livewire 3.6.4 permanecieron fijados. Las identidades de imagen constan en el resumen. Es una topología local **representativa para los flujos HTTP probados**, no acreditación exhaustiva de equivalencia con producción, alta disponibilidad, entrega push ni experiencia visual. Worker y Reverb estuvieron activos; no se evaluó un cliente WebSocket.

El [cliente HTTP](../benchmarks/fermenta_qa/http_client.py) construye operaciones de prueba legítimas y utiliza cookies, CSRF y snapshots **emitidos por el servidor**, únicamente en memoria. No intercepta solicitudes ajenas ni almacena cuerpos/snapshots, y no remite ese material al motor ML. Las proyecciones congeladas para F03 permanecen separadas.

| Flujo HTTP | Resultado normal comprobado |
|---|---|
| Productos | Listado, modal y edición del nombre; persistencia comprobada en MySQL. Requirió proveedor ficticio válido: ver incidencia siguiente. |
| Clientes | Listado, modal y actualización del alias ficticio; persistencia comprobada. |
| Pedidos | Wizard original, cliente, producto y cantidad, avance de pasos y guardado; un pedido con total 20. |
| Inventario | Consulta de movimientos y ajuste autorizado `+2` desde modal. |
| Ventas/POS | Agregado al carrito y confirmación; una venta pagada de 10 y descuento de una unidad. |
| Consultas | Consulta HTTP de cuentas por cobrar y búsqueda por alias ficticio vía Livewire. |

La [conciliación de postcondiciones](../benchmarks/fermenta_qa/verify_http.php) confirmó cambios de producto/cliente, pedido, venta y stock `100 + 2 − 1 = 101`, dos movimientos de stock y cero jobs fallidos. Los tramos exitosos contabilizaron 25 respuestas terminales HTTP 200 (10 GET y 15 POST), incluidos prerrequisitos de ingreso; no incluyen redirecciones intermedias ni intentos preparatorios fallidos. No se interpreta HTTP 200 como éxito empresarial sin verificar efectos/estado.

**Incidencias y límites conservados:**

- La primera página autenticada devolvió 500 por la configuración ausente de Firebase/VAPID. Se deshabilitó FCM mediante su configuración existente y se declaró VAPID vacío; no se añadieron credenciales externas ni se modificó código. Los scripts Firebase referenciados en HTML no fueron descargados por el cliente de prueba.
- La edición de un producto sin proveedor devolvió HTTP 200 pero un error empresarial: MySQL estricto rechazó proveedor vacío (1366). Se completó la fixture con un proveedor ficticio válido. **La ruta con proveedor vacío sigue siendo una limitación de Fermenta y no se declaró corregida.** No se relajó MySQL ni se alteró lógica para conseguir el resultado.
- El adaptador del cliente corrigió el alias real `livewire-ui-modal` y el tratamiento de parámetros de eventos que son listas. La edición de producto ya se había persistido antes del fallo del decodificador; se verificó en MySQL y no se repitió una vez exitosa. Los otros cinco flujos completaron el tramo final sin errores de cliente.
- `npm ci` notificó seis avisos automáticos de dependencias (cuatro altos y dos críticos). Se conservaron los locks; no se hizo investigación de vulnerabilidades ni actualización de dependencias. El build terminó y el runtime QA permaneció sin salida externa.

### 8.2. Evaluación nativa de las doce entradas congeladas

Se ejecutó **una sola pasada**, sin calentamiento ni selección por resultado, de [evaluate_native.py](../benchmarks/fermenta_qa/evaluate_native.py) sobre el hash de fixtures ya fijado `cd4e3c43…ceac9c25`. Se reutilizaron `load_bundle` e `infer_http_json`, sin cambios del parser, vectorizador ni estimador. Modelo montado en solo lectura, contenedor sin red; integridad del bundle comprobada antes/después.

| Métrica agregada | Resultado |
|---|---:|
| Entradas planificadas/evaluadas/clasificadas | 12 / 12 / 12 |
| Coincidencias con referencia `benign` | 12 |
| Falsas alarmas observadas | 0/12 (0 % en esta muestra) |
| Errores de procesamiento | 0 |
| Tiempo nativo medio / mediano | 1,7446 / 1,0568 ms |
| Mínimo / máximo | 0,8973 / 9,0465 ms |
| p95 de rango más próximo | 9,0465 ms, N=12 |

El tiempo incluye parser + vectorización + predicción, excluye carga del bundle e incluye la primera inferencia. Son cifras descriptivas de una corrida pequeña; p95 coincide con el máximo y no acredita un SLO ni es latencia empresarial. Las entradas son las **mismas proyecciones sintéticas**, no mensajes Livewire completos, ni solicitudes capturadas, ni una muestra independiente de tráfico. No se publicaron predicciones por caso ni se compararon variantes. La validación HTTP no convierte estas proyecciones en representaciones fieles de transacciones completas.

Reproducción nativa, solo si se autoriza una nueva corrida identificada (no sobrescribir esta evidencia):

```bash
docker run --rm --network none --read-only --tmpfs /tmp \
  --mount "type=bind,src=$PWD/inference/models/F03,dst=/models/F03,readonly" \
  --mount "type=bind,src=$PWD/benchmarks/fermenta_qa,dst=/evaluation,readonly" \
  ml-security-center-inference:dev python /evaluation/evaluate_native.py
```

### 8.3. Reproducción y cierre de la topología HTTP

[http_session.py](../benchmarks/fermenta_qa/http_session.py) genera secretos aleatorios en un directorio externo 0700, archivos 0600; nunca imprime las claves. Requiere la copia QA previamente fijada, assets construidos y las imágenes/dependencias declaradas. Para una corrida nueva, el proyecto y su volumen MySQL deben estar vacíos; no reutilizar una base anterior con secretos recién generados.

```bash
python3 benchmarks/fermenta_qa/http_session.py prepare
python3 benchmarks/fermenta_qa/http_session.py compose up -d mysql redis php reverb queue nginx
python3 benchmarks/fermenta_qa/http_session.py compose exec -T --user 1000:1000 --env HOME=/tmp php php artisan migrate --force --no-interaction
python3 benchmarks/fermenta_qa/http_session.py compose exec -T --user 1000:1000 --env HOME=/tmp php php artisan tinker --execute 'try { require "/qa/seed_http.php"; } catch (\Throwable $error) { fwrite(STDERR, "Fixture QA no completada\n"); exit(1); }'
python3 benchmarks/fermenta_qa/http_session.py client
python3 benchmarks/fermenta_qa/http_session.py compose exec -T --user 1000:1000 --env HOME=/tmp php php artisan tinker --execute 'try { require "/qa/verify_http.php"; } catch (\Throwable $error) { fwrite(STDERR, "Conciliación QA no completada\n"); exit(1); }'
python3 benchmarks/fermenta_qa/http_session.py compose down -v
```

El `down -v` anterior se limita al proyecto nuevo `oe604-fermenta-http`; no debe aplicarse al Compose de ML Security Center ni al despliegue original. Tras conciliar resultados se retiró esta topología temporal y sus datos MySQL ficticios; la baseline SQLite previa y los volúmenes históricos de ML Security Center se conservaron. Se eliminaron los archivos de secretos de esta sesión.

La identidad `int_81505426fff04eb79888f7a46a528af9` se **revocó mediante el API administrativo existente** por no haber un gestor autorizado configurado ni uso observacional inmediato. Se verificó estado `revoked` y cero observaciones/clasificaciones/errores, y se eliminó su archivo temporal de clave. No se afirma haber incorporado un gestor de secretos. Una futura campaña requerirá nueva identidad y custodia aprobada, sin reactivar la revocada.

### 8.4. Viabilidad de E3–E5 y dictamen actualizado

Quedan acreditadas la topología representativa para HTTP, las seis postcondiciones funcionales y la inferencia explícita acotada. Permanecen pendientes: fidelidad de representación y perfil de elegibilidad (la exclusión histórica 0/12 no cambió), criterios operativos abiertos de OE6.02, presupuestos y diseño muestral ratificados, cuentas/custodia de campaña, segregación persistente de resultados explícitos y configuración comparable de E3/E4/E5. No se verificaron rendimiento, degradación, entrega WebSocket ni navegador visual completo.

**Dictamen vigente:** progreso funcional y predictivo descriptivo acreditado, con incidencias preparatorias registradas; **no listo para el experimento definitivo E3–E5**. No se amplió captura, no se modificó la lógica empresarial ni se conectó Fermenta al Gateway ML. F03 y las doce fixtures mantienen su integridad. OE6.02 continúa abierto e Inmobiliaria permanece fuera del alcance.

## 9. Evaluación operativa preliminar: ejecución simultánea A/B

**Objeto y preespecificación.** Se midió el cliente empresarial ya acreditado con Fermenta QA y ML Security Center encendidos simultáneamente. [Plan congelado antes de medir](../benchmarks/fermenta_qa/operational_plan.json), hash `13958f03…0f42e09`. No es una auditoría nueva de funcionalidad, una prueba de estrés ni ejecución definitiva E3–E5.

### 9.1. Alcance de eventos y modalidades

El colector no admite las doce proyecciones JSON de negocio. Para evaluar su recorrido real sin cambiar exclusiones se reutilizó la sonda benigna de OE6.03: **`GET /products?category=fictional`, longitud observada 0**, enviada directamente al receptor autenticado. Su contenido está fijado en el plan y no se obtiene del request, respuesta, sesión, snapshot ni resultado funcional de Fermenta. La representación la produce el colector vigente, incluido Body `not_captured`. No se enviaron las doce proyecciones al colector ni se cambió su elegibilidad histórica 0/12.

| Condición | Modalidad A | Modalidad B |
|---|---|---|
| Fermenta y ML Security Center | Once servicios persistentes encendidos | Los mismos once servicios encendidos |
| Negocio | Seis flujos originales, un cliente serial | Los mismos flujos, orden y cliente serial |
| Eventos explícitos | Ninguno | Dos repeticiones de la sonda por flujo, emisor serial independiente |
| Captura empresarial | Ninguna | Ninguna |
| Reset antes de corrida | Mismo snapshot MySQL QA y vaciado del Redis exclusivo de Fermenta | Igual |

Por ejecución: un calentamiento B excluido, seguido de **A–B–B–A**, dos corridas medidas por modalidad, pausa fija de 0,5 s tras cada flujo y drenaje máximo de 20 s. Concurrencia empresarial 1, emisor de sondas 1 y worker existente serial; sin saturación ni fallos inducidos. Cada corrida medida produjo 19 medidas de `get/update`: 6 GET y 13 POST Livewire, excluyendo login. Los flujos completos se midieron aparte, sin login, pausas ni coste de encolar previamente las sondas en el cliente. Los eventos se emitieron de forma asíncrona durante esos flujos.

Se conservaron imágenes/versiones del despliegue anterior y las protecciones originales. Solo el cliente de prueba se conectó a ambas redes privadas; los servicios de Fermenta no se conectaron al observador. ML Security Center conservó su publicación web en loopback; no se inició el Gateway de investigación. La restauración no borró ni reinició los resultados, contadores o modelo de ML Security Center. El snapshot fue común dentro de cada ejecución; sus hashes se registran sin publicar sus datos ficticios ni hashes de contraseñas.

### 9.2. Primera comparación: latencias y continuidad

[Evidencia primaria](../reports/oe6/oe604_operacion_preliminar_20261207.json). Las cuatro corridas completaron los seis flujos y las postcondiciones de negocio: producto y cliente actualizados, pedido y venta válidos, stock 101, dos movimientos y cero jobs fallidos. **Cero errores empresariales**; son 12 ejecuciones de flujo por modalidad, repeticiones del mismo conjunto y no muestras empresariales independientes.

| Tiempo cliente de `get/update`, ms | A, sin sondas | B, con sondas |
|---|---:|---:|
| N de medidas | 38 | 38 |
| Media | 62,0878 | 63,1037 |
| Mediana | 57,5542 | 60,3860 |
| p95, rango más próximo | 102,6469 | 113,1250 |
| Máximo | 153,8384 | 122,0563 |

La diferencia descriptiva B−A fue **+1,0159 ms en media (+1,636 %) y +10,4781 ms en p95**. Se conservan las corridas individuales en el JSON: la variación entre corridas supera la pequeña diferencia de medias. No se atribuye causalmente esa diferencia a F03 ni se contrasta con un presupuesto/SLO aprobado. Las medidas incluyen lectura y procesamiento local del cliente HTTP; no son tiempo puro de servidor ni telemetría de navegador.

### 9.3. Demora de sondas y conciliación

Primera comparación, B: **24 respuestas 202, 24 elegibles, 24 admitidas, 24 procesadas y 24 filas `succeeded`**, todas `benign`, sin rechazo, fallo o pendiente al cierre. A tuvo delta cero de eventos. El calentamiento quedó separado: 12 filas exitosas adicionales, no incluidas en los indicadores medidos. La identidad de esta ejecución contiene 36 resultados segregados.

| Métrica existente del worker/servicio, ms, N=24 | Media | Mediana | p95 |
|---|---:|---:|---:|
| `observation_ms` | 109,9017 | 92,1560 | 206,4260 |
| `queue_ms` | 52,9972 | 31,7960 | 159,1690 |
| `inference_ms` informado por FastAPI | 1,6158 | 1,5030 | 2,5510 |

`observation_ms` va desde `accepted_at` hasta el cálculo del resultado en el worker **antes de su escritura final**; no incluye disponibilidad del Dashboard ni es demora desde la solicitud empresarial. `queue_ms` incluye el tiempo desde esa aceptación hasta empezar a procesar el evento. `inference_ms` de FastAPI comprende transformación/predicción, con parsing fuera de ese tramo; no es exactamente la misma medida que la pasada nativa de la sección 8. Los intervalos registrados `occurred_at`–`completed_at` de 22/24 sondas se solaparon con ventanas de flujo empresarial, sin demostrar por sí solos coincidencia exacta de CPU.

Esta conciliación acredita el circuito de **sondas de prueba** por colector → Redis → worker → F03 → SQLite. No acredita detección sobre las operaciones empresariales, cobertura de Livewire, monitorización transparente ni una nueva estimación predictiva de la población de Fermenta.

### 9.4. Captura de recursos y repetición instrumentada

La primera ejecución produjo `resources: {}`: el lector descartaba el JSON de `docker stats` por los códigos ANSI que Docker añadió al flujo. Eso significa **recurso no acreditado**, no CPU/RAM cero. Se mantuvo íntegro ese archivo. Se corrigió únicamente el lector de telemetría y se verificó la decodificación en un contenedor auxiliar aislado, retirado al terminar.

Para completar el requisito afectado se hizo una [repetición instrumentada separada](../reports/oe6/oe604_operacion_recursos_20261207.json), con el **mismo plan/hash A–B–B–A**, calentamiento, flujos y carga acotada, y otra identidad temporal. No se seleccionó la repetición por sus latencias ni se combinaron ambos conjuntos como una muestra única. La repetición obtuvo 3.850 lecturas globales de CLI durante la sesión, sin errores de decodificación; tras filtrar ventanas medidas hubo **22 lecturas por servicio en A y 17 en B**, para los once servicios (429 lecturas seleccionadas). Los refrescos del CLI pueden repetir datos de un intervalo: no son observaciones estadísticas independientes.

Motor Docker observado: 12 CPU lógicas y 10.427.711.488 bytes de memoria disponible al motor. No hubo reservas exclusivas de CPU/RAM ni control de otras cargas del host. CPU es el porcentaje informado por Docker; memoria es uso informado por el CLI con caché descontada en Linux, **no RSS ni máximo absoluto del proceso**. El generador y las herramientas de medición no se incluyeron entre los once servicios.

| Servicio, repetición instrumentada | CPU media A / B, % Docker | Memoria máxima muestreada A / B, MiB |
|---|---:|---:|
| PHP-FPM Fermenta | 37,1173 / 21,8094 | 82,66 / 83,16 |
| MySQL Fermenta | 17,0200 / 5,1553 | 530,70 / 503,60 |
| Motor F03 | 0,3541 / 4,6418 | 104,60 / 104,90 |
| Colector ML | 13,8009 / 4,1194 | 34,24 / 25,61 |
| Worker ML | 0,0155 / 0,7494 | 24,85 / 25,52 |

El JSON contiene los demás servicios y conteos de lectura. Las ventanas de CPU del CLI son aproximadas y pueden incluir actividad cercana a los límites de corrida; estos valores no identifican el consumo exclusivo de cada operación ni una sobrecarga causal del observador.

La repetición también terminó sin errores ni inconsistencias: B tuvo 24 sondas medidas exitosas más 12 de calentamiento. Su demora media registrada fue 107,6229 ms (p95 167,2070); 21/24 intervalos se solaparon con ventanas de flujo. **Sus latencias no reprodujeron el pequeño cambio de la primera comparación:** A media 121,8907 ms y p95 383,1848; B media 60,3169 ms y p95 106,6931. La última corrida A tuvo media 181,0649 ms y un máximo de 1.281,1124 ms. Se retuvo ese valor sin descartarlo y sin atribuirlo a una causa no verificada; no se afirma una mejora por procesar sondas. Esta variabilidad refuerza el límite de interpretación causal y la necesidad de un diseño definitivo ratificado.

### 9.5. Segregación, cierre y dictamen

| Ejecución | Identidad exclusiva | Medidas / calentamiento / total persistido | Estado final |
|---|---|---|---|
| Comparación inicial | `int_4c70bdb946e34063b6b4f3e5e0b35bfd` | 24 / 12 / 36 `succeeded` | `revoked` |
| Repetición instrumentada | `int_fbd92e7f7c2f437aadd2b097f9c2a72a` | 24 / 12 / 36 `succeeded` | `revoked` |

Las 72 filas de resultado permanecen segregadas en SQLite, sin cuerpos ni solicitudes: las primeras 12 de cada identidad corresponden al calentamiento, según el orden prefijado y los deltas registrados. Los dos conjuntos de rendimiento no se agrupan. Las identidades se revocaron por el API existente; secretos y dumps ficticios temporales se eliminaron, se retiraron contenedores/redes y los volúmenes MySQL nuevos de QA. Los scripts no eliminaron la baseline SQLite previa y se verificó la conservación de todos los volúmenes históricos de ML Security Center. No se alteraron F03, sus doce fixtures, el contrato, datasets, captura ni cambios locales preexistentes de Fermenta.

**Estado temporal al cierre:** una inspección posterior encontró `/tmp/opencode` vacío; no se determinó aquí la causa de esa retirada. Por tanto no se acredita que la copia QA ni su baseline local sigan disponibles. Los informes del repositorio y los volúmenes Docker históricos sí permanecen. Una consulta final, con el volumen montado en solo lectura y sin servicios escritores activos, confirmó **36 filas `succeeded` y estado `revoked` para cada identidad**. Antes de otra corrida debe recrearse la copia autorizada y sus datos conforme a la sección 2; `/tmp` no se considera almacenamiento persistente de evidencias. No se repitieron los experimentos para reponer esos temporales.

Reproducción autorizada, desde el repositorio, tras recrear la copia/baseline de la sección 2 si ya no existen. Se requieren las imágenes declaradas y assets compilados; si faltan, construirlos desde el lock sin copiar un `.env` real. Usar nombres nuevos de salida (nunca sobrescribir evidencia):

```bash
QA=/tmp/opencode/fermenta-qa-fb7e385
test -f "$QA/public/build/manifest.json" || docker run --rm --user "$(id -u):$(id -g)" --mount "type=bind,src=$QA,dst=/app" --workdir /app node:20-alpine sh -c 'npm ci --ignore-scripts && npm run build'
python3 benchmarks/fermenta_qa/operational_run.py reports/oe6/nueva_comparacion.json
# Solo si una incidencia concreta justifica una ejecución suplementaria:
python3 benchmarks/fermenta_qa/operational_run.py reports/oe6/nuevo_suplemento.json nueva_comparacion.json
```

**Dictamen:** se acredita continuidad funcional **nominal** de la carga pequeña y procesamiento simultáneo de sondas explícitas, con admisión/procesamiento conciliados y una captura de recursos acreditada en la repetición. Las condiciones funcionales fueron equivalentes dentro de cada ejecución, pero las pocas corridas y la variabilidad observada impiden estimar una sobrecarga causal, aprobar un SLO o afirmar generalización. Los presupuestos, concurrencia/muestreo definitivos, fidelidad/elegibilidad y escenarios de degradación siguen pendientes. **OE6.02 permanece abierto y E3–E5 no se declaran ejecutados.** Inmobiliaria permanece fuera del alcance.
