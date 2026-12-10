# OE6.04 · Preparación de Fermenta QA y protocolo propuesto

**Versión:** 1.6 · 8 de diciembre de 2026; campaña definitiva E3–E4. **Estado vigente:** diseño ratificado y doce bloques completados: 120 suites medidas y 24 de calentamiento, sin errores ni pendientes. Sobrecarga p95 media emparejada +1,8856 ms (+1,9606 %), descriptiva; aceptación formal de latencia inconclusa por supuestos no acreditados. Guardas de recursos satisfactorias para el muestreo; E5 no ejecutado y OE6.02 abierto. **Referencias ML Security Center:** preparación `dfd0796`–`3821e11`, validación `d051323`, operación `a619db0`, banco `ab32de4`, base de campaña `ee1e168`, rama `feature/oe6-gateway`. [Plan Maestro](Plan_Maestro_OE6.md), sección 31. Las secciones 1–12 conservan sus cortes históricos; la sección 13 documenta ratificación, ejecución y dictamen nuevos.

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

## 10. Preparación y congelación de la colección predictiva benigna

**Base:** ML Security Center `a619db0`, Fermenta `fb7e385b4451a2ef5887d2fb9f2941d3ab2c6789`. **Colección:** `oe604.fermenta.benign.bank.v1`. [Entradas y referencia declarada](../benchmarks/fermenta_qa/benign_v1/collection.json) · [Manifiesto de congelación/auditoría](../benchmarks/fermenta_qa/benign_v1/freeze.json) · [Constructor y verificador](../benchmarks/fermenta_qa/benign_collection.py).

**SHA-256 de la colección:** `85c125533c46a42cf74d5a15d0b7523d4b20a4b2097dfdfd3a646143d2b65ce8`.

### 10.1. Población, unidad y selección

La población accesible de esta versión es un **banco finito e intencional de predictores declarados para operaciones ordinarias de seis flujos QA** de una aplicación/versión. No es una muestra aleatoria de tráfico productivo ni de SaaS en general. La unidad es un escenario con intención, precondiciones, resultado funcional esperado y **un único sobre de predictores**; no una sesión, usuario, acción completa o transacción capturada.

Se incluyeron intenciones reconocibles en el código fijado, contexto QA ficticio del mismo tenant, permisos/precondiciones declarados, referencia benigna previa a cualquier predicción, contrato válido y ausencia de información prohibida. Se excluyeron ataques, evasión, credenciales/sesión, datos personales, referencias ambiguas sin contexto, otros módulos/versiones, duplicados y entradas ya evaluadas en las doce fixtures anteriores. No se consultaron resultados de F03 para seleccionar casos ni se cargó su vectorizador/estimador.

El catálogo contiene **36 candidatos escritos explícitamente**, sin producto cartesiano ni bucles que multipliquen IDs, textos, fechas o cantidades. Se retuvieron **34 sobres distintos**. El presupuesto de hasta 300 no es una cuota: completar el número con variaciones escalares de estas intenciones aumentaría filas, no soporte independiente. Este es el tamaño defendido por el catálogo revisado, **no una afirmación de que Fermenta solo permita 34 escenarios**. Otra ampliación necesita justificar nuevas intenciones/contextos y referencias, preservando esta versión.

| Familia | Incluidos | Diversidad funcional declarada |
|---|---:|---|
| Productos | 6 | Búsqueda, categoría/proveedor, inactivos, precio, unidad/conversión y umbral de stock |
| Clientes | 5 | Búsqueda por alias empresarial ficticio, tipo documental de catálogo, archivados, orden y restablecimiento |
| Pedidos | 6 | Apertura de creación, avance validado, retorno de paso, descuento, guardado con recogida y descarte de borrador |
| Ventas/POS | 7 | Incremento, reducción, retirada de línea, descuento, redondeo, vaciado y confirmación al contado |
| Inventario | 5 | Auditoría por tipo/producto, periodo, conteo físico, disminución confirmada y saldo inicial |
| Consultas | 5 | Sin abonos, antigüedad, intervalo de saldo, orden financiero y refresco de saldos |
| **Total** | **34** | Una entrada por escenario incluido |

Formatos: **11 GET con query, 1 GET sin query y 22 POST con proyección JSON de negocio**. Query está presente en 11 entradas y ausente en 23; Body presente en 22 y ausente en 12. Todos incluyen Method, Path, Query y Body con `state/raw` y contrato `oe4.http.v1`. No se generan formatos sin respaldo en estos flujos solo para ampliar cobertura.

Los IDs son referencias ficticias dentro del contexto definido, no empresas/usuarios reales ni un tenant por defecto del sistema. El marco temporal declarado es QA al **2026-12-08**; las precondiciones incluyen fecha válida, precios, stock, catálogos y estados de borrador/caja pertinentes. Es un contexto diseñado, no una base o sesión que se haya ejecutado en esta actividad. Los escenarios **no forman una secuencia ejecutable**: una futura comprobación funcional debe restaurar las precondiciones de cada caso, sin arrastrar cambios de precio, stock o borrador del anterior. Esa restauración no crea independencia estadística.

### 10.2. Duplicados y dependencias

La auditoría distingue tres planos:

1. **Duplicado de predictores:** compara solo los campos enviados a F03, no IDs del escenario ni metadatos. También detecta equivalencia tras ordenar parámetros query y claves JSON o eliminar diferencias de espaciado. Esto se usa exclusivamente para auditoría: **no modifica el preprocesamiento ni los bytes congelados que se evaluarán**.
2. **Intención funcional:** el autor revisó las operaciones y sus precondiciones; el verificador solo comprueba las claves de intención declaradas, no certifica automáticamente equivalencia semántica.
3. **Dependencia estructural:** agrupa componentes y plantillas, sin confundir agrupación con independencia estadística ni con tamaño efectivo.

Los candidatos `FQB-I06` y `FQB-Q06` (`resetFilters` de inventario y saldos) se excluyeron como observaciones nuevas: su proyección coincide exactamente con `FQB-C05` de clientes. El manifiesto conserva el mapeo. Son intenciones legítimas de componentes diferentes que **la proyección no permite distinguir**; no se añadieron campos ficticios al Body para separarlas. Los 34 incluidos no colisionan, exacta ni canónicamente, con las doce fixtures previamente inferidas. Esto no los convierte en una reserva externa independiente: comparten aplicación y familias ya conocidas.

Grupos conservados:

| Grupo por componente/contexto | N |
|---|---:|
| `products.catalogue` | 3 |
| `products.form` | 3 |
| `clients.index` | 5 |
| `orders.form` | 6 |
| `sales.cart` | 7 |
| `inventory.history` | 2 |
| `inventory.form` | 3 |
| `queries.receivables` | 5 |

Hay **6 familias, 8 grupos de componente/contexto, 33 plantillas de transporte y 1 grupo de aplicación/versión**. La plantilla común de ordenamiento reúne `FQB-C04` y `FQB-Q04`, aunque sus argumentos de negocio sean distintos. Los 22 POST comparten la ruta y la estructura general Livewire. Ninguna de esas cifras representa un número de ensayos independientes. La independencia está **no establecida** y `effective_sample_size` queda **null**, no 34 ni 8. No se calcularon colisiones de representación vectorizada ni correlaciones de errores: ello requeriría cargar el modelo, lo que no se hizo.

### 10.3. Referencia benigna y límites de representación

Cada entrada contiene referencia `benign`, intención, precondiciones y oráculo funcional esperado, además de archivo/anclaje/línea del código fijado. El manifiesto conserva SHA-256 de diez blobs de Fermenta leídos con `git show` del commit aprobado; no se usa el árbol con cambios locales como fuente de verdad. La referencia se basa en operaciones, campos/valores ordinarios y controles declarados, **nunca en una salida del clasificador ni en HTTP 200**.

El nivel de evidencia de los escenarios nuevos es **diseño y revisión estática del autor**. Los seis flujos cuentan con acreditación histórica, pero eso no demuestra que estos 34 casos nuevos se hayan ejecutado. Los metadatos lo registran como `individual_scenario_executed: false` y revisión del tesista pendiente. Antes de inferir, el tesista debe ratificar las referencias sin conocer predicciones de candidatos y el asesor validar su alineación metodológica. Si se exige comprobación funcional individual adicional, debe autorizarse expresamente; aquí no se repitieron pilotos.

Los 22 Body JSON son **proyecciones updates/calls**, sin snapshots, memo, checksum, CSRF, sesiones, credenciales ni datos personales. No son mensajes Livewire completos, ni replayables, ni representaciones fieles acreditadas de transacciones completas. Clientes cubre solo controles de listado, no altas/ediciones con datos de identidad. El tipo documental es un ID de catálogo, nunca un número de documento. La disminución de stock declara saldo suficiente y confirmación obligatoria; el saldo inicial declara producto sin actividad y modo legítimo establecido por el servidor, no alterado desde la proyección.

La incidencia conocida del producto sin proveedor no se declara resuelta ni se reetiqueta como maliciosa. Esta versión delimita contextos con formulario completo/proveedor válido; no cubre todas las variantes del producto. Si una operación legítima falla funcionalmente, ese fallo se registrará separado de su referencia benigna. No debe ocultarse ni excluirse por una futura alarma de F03. Cuando un contexto/referencia no pueda sostenerse, se documentará antes de inferir y cualquier revisión emitirá una versión nueva.

### 10.4. Justificación estadística y decisión previa a inferencia

La colección permite una **evaluación descriptiva exhaustiva de este banco**, si se autoriza posteriormente: N planificadas, intentadas, clasificadas, errores, pendientes, falsas alarmas y FAR entre clasificadas con referencia conocida; acompañar siempre cobertura sobre 34. Publicar también estratos por familia y formato. Si se presentan promedios por familia, declarar los pesos; los conteos desiguales no representan frecuencias de producción.

No procede aplicar una cota binomial poblacional a estas filas seleccionadas intencionalmente y dependientes. El resultado hipotético `0/34` no demostraría FAR <1 %. Como contraste de planificación, cero alarmas en **299 observaciones IID** permitirían una cota unilateral del 95 % por debajo de 1 %, usando `1 - 0.05^(1/n)`; esas condiciones no se cumplen en este banco. No se estiman potencia, correlación o tamaño efectivo a partir de nombres de grupos. Ni repetir escenarios, ni cambiar IDs, ni sumar las sondas operativas o el calentamiento solucionan esa falta de independencia.

**Suficiencia:** 34 son unidades únicas preparadas para cobertura descriptiva del catálogo, no una muestra confirmatoria suficiente para FAR poblacional del 1 %, triclase o generalización. Un estudio con ese objetivo debe definir otra selección/muestreo, diversidad y estructura de dependencia, con autorización y revisión metodológica. No se modifican los objetivos aprobados para presentar este banco como si ya los alcanzara.

### 10.5. Congelación, verificaciones y estado

`collection.json` y `freeze.json` quedaron congelados antes de cargar F03. El manifiesto fija huellas de colección, constructor, fixtures históricas y fuentes. El constructor rehúsa sobrescribir el directorio. Cambios de datos, referencia o representación exigirán una nueva versión, sin adaptar entradas después de ver predicciones. Una ratificación puede quedar documentada contra esta huella sin reescribir los metadatos históricos de la congelación.

Verificación reproducible, sin modelo ni aplicaciones QA:

```bash
python3 benchmarks/fermenta_qa/benign_collection.py check --source-repository "$HOME/projects/Fermenta"
python3 -m unittest discover -s benchmarks/fermenta_qa -p test_benign_collection.py -v
```

Se aprobaron **seis pruebas metodológicas**: metadatos no crean inputs nuevos, equivalencias query/JSON se deduplican, orden de llamadas se conserva, entradas previas se excluyen, campos personales se rechazan y plantillas compartidas no se presentan como independencia. Las 34 entradas pasaron el parser congelado y se cotejaron las huellas de fuente. El verificador rechaza importar módulos de artefactos/inferencia o dependencias ML. No se cargó F03, no se calculó FAR, no hubo solicitudes a aplicaciones ni clasificación de candidatos.

**Dictamen:** banco `frozen_for_review_before_inference`, preparado para ratificación de referencia y alcance descriptivo. No hay autorización de inferencia implícita en esta preparación ni suficiencia/independencia poblacional acreditadas. Las doce fixtures y las evidencias anteriores permanecen intactas. **OE6.02 continúa abierto; E3–E5 e Inmobiliaria no se ejecutan ni incorporan en esta actividad.**

## 11. Evaluación predictiva descriptiva del banco benigno v1

**Base:** `ab32de4`, Fermenta `fb7e385`. **Autorización:** solicitud expresa posterior a la congelación para una pasada descriptiva de las 34 entradas existentes, sin selección, modificación ni repetición. [Revisión previa](../reports/oe6/benign_v1_evaluation/preflight.json) · [Resultados agregados](../reports/oe6/benign_v1_evaluation/results.json) · [Ejecutor](../benchmarks/fermenta_qa/evaluate_benign_bank.py).

### 11.1. Integridad y fundamento funcional previo

Antes de inferir se verificaron la colección (`85c12553…d2b65ce8`), su manifiesto (`f0ca85e8…1e762680`), el constructor congelado y los diez blobs de fuente del commit de Fermenta. Se revisaron las referencias de las 34 intenciones, precondiciones y resultados esperados, sin disponer de predicciones de candidatos. La revisión incluyó estados/permisos QA declarados, importes nominales, filtros reconocidos, fechas del marco ficticio, stock suficiente y confirmación obligatoria para una disminución.

El fundamento se mantiene **estático y por diseño**, no como ejecución HTTP individual de los escenarios. El precedente de seis flujos no se convirtió en 34 pruebas empresariales aprobadas. Tampoco se atribuye ratificación humana individual ni firma del asesor: el resultado es concordancia con **referencias declaradas**, bajo el alcance descriptivo autorizado ahora. Siguen vigentes los límites de ordenamiento de clientes y otras variantes no ejecutadas, producto sin proveedor y fidelidad de proyecciones.

La colección y el manifiesto congelados no se modificaron. Sus banderas de no inferencia/revisión pendiente describen el corte de preparación; la evidencia actual se registra en archivos nuevos, no reescribiendo esas banderas históricas.

### 11.2. Ejecución única e indicadores

Se ejecutó F03/M02/bundle 1.2/`oe4.http.v1` mediante `load_bundle` e `infer_http_json`, usando la imagen local fijada `sha256:24425761aa1baa0e08ec92ed235a358bb76e367af5d20a5b677d23a0d823dbb4`. Contenedor **sin red**, raíz, modelo y colección/código en solo lectura; únicamente el directorio de evidencia fue escribible. No se montó Fermenta ni se iniciaron aplicaciones, colector o Gateway.

La ventana de la pasada registrada fue el **2026-12-08, 16:13:20 UTC**. Se conservó el orden congelado y se llamó una vez a la inferencia nativa por entrada: **sin calentamiento, reintentos, descarte de alarmas o ajuste de umbrales**. La salida exclusiva `results.json` impide sobrescribir esa evidencia y reserva un marcador antes de cargar el bundle. Los resultados se publican solo agregados, sin predicciones por caso.

| Indicador | Resultado |
|---|---:|
| Planificadas / intentadas / clasificadas | 34 / 34 / 34 |
| Concordancias con la referencia benigna declarada | 34 |
| Concordancia entre clasificadas | 34/34 = 100 % |
| Falsas alarmas observadas (`sqli` o `xss` frente a referencia `benign`) | 0 |
| Proporción descriptiva de falsas alarmas | 0/34 = 0 % |
| Errores de procesamiento / pendientes | 0 / 0 |
| Cobertura de clasificación del banco | 34/34 = 100 % |

Se preservaron todos los resultados de la pasada. Cada entrada contribuyó a una clasificación o error; ninguna se filtró por su predicción. Los denominadores de concordancia/FAR son las clasificadas con referencia conocida; la cobertura y los errores se informan por separado para no presentar errores como benignos. En esta ejecución no hubo resultados indeterminados.

| Cobertura por familia | Planificadas / clasificadas | Errores |
|---|---:|---:|
| Productos | 6 / 6 | 0 |
| Clientes | 5 / 5 | 0 |
| Pedidos | 6 / 6 | 0 |
| Ventas/POS | 7 / 7 | 0 |
| Inventario | 5 / 5 | 0 |
| Consultas | 5 / 5 | 0 |

Formatos: **11/11 GET con query, 1/1 GET sin query y 22/22 POST con proyección JSON** procesados. Esta cobertura se refiere a las entradas del banco, no a elegibilidad del Gateway, transacciones completas o porcentaje de tráfico real de Fermenta. Las 22 proyecciones siguen sin ser mensajes Livewire completos ni replayables.

| Tiempo nativo, N=34 | ms |
|---|---:|
| Media | 1,7789 |
| Mediana | 1,2090 |
| p95 de rango más próximo | 2,3251 |
| Mínimo | 1,0215 |
| Máximo | 16,1431 |

Se midieron parser, transformación, `predict_with_scores` y extracción de etiqueta. Serialización y carga del bundle quedaron fuera; la primera inferencia quedó incluida. Mediana: valor central o promedio de los dos centrales. p95: elemento `ceil(0.95*N)` de la serie ordenada (posición 33 para N=34). Se registraron tiempos de **todos los intentos** y, separadamente, de las clasificadas; aquí coinciden al no haber errores. No se descartó el máximo ni se calculó un SLO o latencia empresarial a partir de estos valores.

### 11.3. Verificación, límites y dictamen científico

Las huellas de modelo (`9cd217ef…3ff243f`), manifiesto F03 (`cb5cec21…0afa20`), colección y congelación coincidieron antes/después. La evidencia fija también SHA-256 del ejecutor y de la revisión previa. Se aprobaron cuatro pruebas del agregador **con un doble, sin F03**, comprobando conservación de salidas benignas/no benignas/errores, tasas no estimables cuando no hay clasificación, tratamiento de etiquetas inválidas y p95. No se repitieron las evaluaciones de las doce fixtures, los pilotos HTTP ni las comparaciones operativas.

**Limitaciones obligatorias:** selección intencional de una aplicación/versión; referencias condicionadas al diseño y revisión estática; ocho grupos de dependencia y 33 plantillas sin independencia demostrada; contexto de escenario omitido de las proyecciones; ausencia de validación empresarial individual, muestreo productivo y clases de ataque. No se estimó tamaño efectivo, intervalo binomial poblacional, recall de ataques o macro-F1 triclase. Las nuevas cifras no se suman a las doce fixtures ni a las sondas repetidas para aumentar artificialmente soporte independiente.

**Dictamen:** F03 v1.2 procesó las 34 entradas congeladas sin errores y produjo salidas benignas concordantes con todas las referencias declaradas. Se observó **FAR descriptiva 0/34 para este banco**, sin demostrar FAR poblacional cero o inferior a 1 %, capacidad triclase externa, fidelidad transaccional ni monitorización transparente. No se investigaron condiciones de evasión ni debilidades explotables. **OE6.02 sigue abierto, E3–E5 no se ejecutaron y permanecen las decisiones metodológicas del tesista y validación del asesor.**

## 12. Coste arquitectónico del Gateway: viabilidad E3–E4 y propuesta emparejada

### 12.1. Alcance autorizado y topología

**Base:** ML Security Center `9a02efb`, Plan Maestro v1.11 y Fermenta `fb7e385b4451a2ef5887d2fb9f2941d3ab2c6789`. El tesista autorizó preparar E3/E4, acreditar su viabilidad funcional y preespecificar una campaña acotada **para ratificación posterior**, sin E5 ni repetición de las evaluaciones benignas. Este corte sustituye el pendiente de viabilidad funcional E3/E4; no aprueba la campaña definitiva ni cierra OE6.02.

[Evidencia](../reports/oe6/oe604_e3_e4_viabilidad.json) · [Override de topología](../benchmarks/fermenta_qa/compose.proxy-cost.yaml) · [Perfil proxy-only](../benchmarks/fermenta_qa/proxy_only.conf) · [Cliente](../benchmarks/fermenta_qa/proxy_cost_client.py) · [Ejecutor de viabilidad](../benchmarks/fermenta_qa/proxy_cost_feasibility.py) · [Diseño propuesto](../benchmarks/fermenta_qa/proxy_cost_plan.json) · [Análisis emparejado](../benchmarks/fermenta_qa/proxy_cost_analysis.py).

Se reutiliza `compose.http.yaml`, el cliente funcional, `TimedClient`, `Resources`, el fixture `seed_http.php` y las ocho postcondiciones `verify_http.php`, bajo un proyecto nuevo **`oe604-fermenta-proxy-cost`**, con MySQL/Redis propios. La configuración nueva solo adapta despliegue y código de evaluación:

| Modalidad | Ruta efectiva | Servicios persistentes |
|---|---|---|
| E3 | Cliente en red `qa` → Nginx empresarial → PHP-FPM | MySQL, Redis, PHP, queue, Reverb y Nginx; Gateway ausente/detenido |
| E4 | Cliente en red `proxy-front` → Gateway → mismo Nginx/PHP-FPM | Los seis anteriores más Gateway |

Las dos redes son internas y no publican puertos. El origen lógico permanece **`http://app.fermenta.test`**: su alias pertenece al Nginx empresarial en `qa` y al Gateway en `proxy-front`. El cliente E4 solo se conecta a `proxy-front`; se verificó que la dirección resuelta corresponde al Gateway. El proxy conserva `Host`, cookies y cabeceras de negocio mediante el reenvío convencional; no altera la lógica de tenancy ni el cliente funcional. La aplicación conserva autenticación, sesión Redis, CSRF, snapshots firmados, permisos y middleware originales. La acreditación funcional corresponde al operador/tenant ficticio; no es una nueva auditoría adversarial de aislamiento entre tenants.

Se reutilizó la **imagen del Gateway** `sha256:f5e54acfa8b696525ef4637f4c014e5a1fab1bf72cb2bc57a5cc4fb0da320bb3`, iniciando Nginx con un archivo de configuración exclusivo, sin cargar el entrypoint/template observacional. `nginx -T` confirmó **`mirror off`**, un solo upstream hacia Nginx empresarial y ningún destino observacional. No se configuraron claves de integración, emisores, colector, Redis observacional, worker ML ni inferencia. Esto acredita ausencia de observación por configuración efectiva y topología; no es una medición de contadores de un colector activo.

El Gateway tiene acceso y error logs deshabilitados, request/response buffering desactivados y cache/store off. El Nginx empresarial también deshabilita logs de solicitudes y buffering FastCGI hacia disco en ambos modos, mediante configuración externa. No se guardan cuerpos, cabeceras, cookies, snapshots ni URLs; su uso transitorio en memoria corresponde al proxy/cliente convencional. La persistencia de **efectos empresariales ficticios** en MySQL y sesiones en Redis es parte del funcionamiento autorizado, no un archivo de mensajes HTTP.

### 12.2. Preparación y evidencia funcional mínima

La copia QA previa ya no existía bajo `/tmp`; se recreó con `git archive` del commit, excluyendo `.env*` y respetando los `export-ignore` originales. Se verificaron **1.298 archivos exportados contra sus blobs Git antes y después**. El mapa de blobs mantuvo SHA-256 `5f0be3cf07a54c69f7a341f19cd9611226617150ff7f1e67ff32d68a73cd3517`; los cambios locales y archivos no versionados del repositorio original conservaron sus huellas.

Se cotejaron los 162 paquetes PHP del vendor local contra el lock. La caché Node original tenía axios/follow-redirects distintos del lock y faltaban tarballs/metadatos para una instalación offline completa. Se resolvió con **`npm ci` de versiones exactas y build en un contenedor de construcción separado**, con acceso al registro antes de crear secretos o datos QA, scripts de instalación y auditoría deshabilitados. Los 93 paquetes Node instalados coincidieron con el lock; este no cambió. El runtime empresarial funcionó después exclusivamente en redes internas. La primera guarda de fuente se ajustó a los `export-ignore` del commit antes de iniciar servicios o tráfico; no hubo una corrida empresarial descartada por ello.

Se reutilizó el fixture HTTP con proveedor/empleado/caja y producto de panadería. Se creó un dump MySQL ficticio y se restauró **el mismo dump antes de E3 y de E4**, deteniendo el worker y vaciando solo Redis QA. Las nueve guardas iniciales comprobaron empresa/usuario únicos, tres productos —incluido el de panadería—, nombre/stock iniciales y ausencia de pedidos, ventas, movimientos y jobs fallidos. La igualdad se acredita respecto de esta baseline, no entre fixtures aleatorias de sesiones históricas distintas.

La comprobación autorizada, **2026-12-08 20:26:12–20:30:07 UTC**, tuvo orden **E3→E4**, una suite completa por modalidad, concurrencia 1, pausas de 0,5 s y **cero calentamientos**. No es una campaña preliminar extensa ni la campaña emparejada propuesta.

| Indicador funcional | E3 | E4 |
|---|---:|---:|
| Flujos previstos/completados | 6/6 | 6/6 |
| Llamadas empresariales medidas `get/update` | 19 | 19 |
| Fallos HTTP/de negocio | 0/0 | 0/0 |
| Postcondiciones originales satisfactorias | 8/8 | 8/8 |
| Guardas de restauración inicial | 9/9 | 9/9 |
| Respuestas terminales, incluido login | 8 GET + 14 POST, todas 200 | 8 GET + 14 POST, todas 200 |
| Servicios con lecturas de recursos | 6/6 | 7/7 |
| Filas de recursos por servicio en ventana | 9 | 8 |
| Errores de decodificación de recursos | 0 | 0 |

Los seis flujos son productos, clientes, pedidos, inventario, venta pagada y cuentas por cobrar. En ambos casos persistieron las ediciones, un pedido de 20, una venta pagada de 10 y stock **101 = 100 + 2 − 1**, con dos movimientos y cero jobs fallidos. Login protege previamente el área privada y su tiempo queda excluido. Los 19 métodos no se equiparan al número de intercambios de red: pueden seguir redirecciones.

Se conservaron las latencias diagnósticas agregadas en el JSON: p95 E3 **125,1774 ms**, E4 **112,3608 ms**, ambos máximos con N=19. **No se calcula sobrecarga ni se afirma mejora del Gateway** a partir de estas dos suites: E3 fue primero, sin calentamiento equilibrado, y E4 pudo beneficiarse de caches de código/OS/InnoDB. Los recursos confirman funcionamiento de la instrumentación; sus filas CLI pueden repetir actualizaciones y no son observaciones independientes ni una estimación de picos instantáneos. No se usan estos tiempos/lecturas para recalcular el presupuesto o aprobar los límites siguientes.

La topología, sus nuevos volúmenes, dump y secretos temporales se retiraron; el directorio privado terminó vacío. F03/manifiesto, ambos bancos congelados y ambos informes predictivos mantuvieron sus huellas. Los volúmenes históricos no pertenecieron al proyecto y no se eliminaron. No se repitió inferencia ni se ejecutó E5.

### 12.3. Diseño definitivo propuesto: unidades, orden y restauración

**Propuesta v1**, SHA-256 **`cab150e3e905eb77cad805223d6fd54e747921584b7eb079536b9d38bc7bec77`**, fijada antes de los recorridos de viabilidad y pendiente de ratificación del tesista/validación metodológica del asesor. No está autorizada su ejecución definitiva por esta actividad.

- **12 bloques emparejados**, dos celdas por bloque: una E3 y una E4 contiguas temporalmente. Concurrencia empresarial **1**, mismo cliente/origen, seis flujos en orden fijo y pausa de 0,5 s después de cada flujo. Sin carga abierta, niveles crecientes ni estrés.
- **Cinco suites medidas por celda**, más **una suite de calentamiento por celda** excluida. Cada suite abre sesión nueva y restaura la misma baseline MySQL/Redis previamente verificada. No se reutiliza un estado empresarial ya mutado.
- Backend, versiones, cuotas y herramientas constantes durante la sesión. E3 mantiene Gateway detenido; E4 lo arranca y lo calienta antes de medir. No se reinicia PHP/MySQL para favorecer un modo. El calentamiento calienta código/OS/InnoDB; la restauración deja sesión/cache Redis en su estado inicial, por lo que no se promete un cache global idéntico bit a bit.
- **Orden equilibrado:** seis bloques E3–E4 y seis E4–E3, barajados con semilla `20261208`; secuencia literal del plan: **43, 34, 43, 34, 34, 43, 43, 34, 43, 34, 34, 43**, donde 34=E3→E4 y 43=E4→E3. No se decide el orden a partir de resultados.
- Restaurar antes de **cada suite**, incluido calentamiento: detener queue, comprobar huella del dump, importar, `FLUSHALL` solo Redis QA exclusivo, verificar nueve guardas, arrancar queue. Postcondiciones después de cada suite, sin sustituir validación empresarial por HTTP 200.
- Registrar por celda/bloque/modalidad latencias, conteos, errores, postcondiciones, integridad, recursos y orden. Mantener calentamiento/login/restauración identificados y excluidos de latencia empresarial. Conservar todos los parciales y valores extremos, sin reintentos, reemplazo de bloques o selección por rendimiento.

**Unidad de análisis:** bloque emparejado; las cinco suites anidadas, seis flujos, 95 llamadas por celda y lecturas Docker no son unidades independientes adicionales. El único host/versionado y la posible dependencia temporal limitan cualquier generalización.

### 12.4. Presupuesto y precisión alcanzable

| Presupuesto máximo propuesto | Cantidad |
|---|---:|
| Bloques / celdas medidas | 12 / 24 |
| Suites medidas / calentamiento / total | 120 / 24 / 144 |
| Llamadas medidas / calentamiento, excluido login | 2.280 / 456 |
| Métodos de login excluidos | 432 |
| Total de métodos cliente incluido login | 3.168 |
| Flujos medidos / calentamiento | 720 / 144 |
| Restauraciones de baseline | 144 |
| Concurrencia / duración máxima, incluida preparación | 1 / 90 minutos |

Las 3.168 invocaciones son métodos del cliente, no una cuota de requests de red ni muestras predictivas. El límite temporal es una guarda, no una duración ya medida ni promesa de completar el presupuesto. Si se alcanza, se conservan los bloques completos/parciales y pendientes sin ampliar automáticamente.

**Estimando principal:** para cada bloque, `d_b = p95(E4,b) − p95(E3,b)` en ms; reportar la **media de los doce `d_b`**, su dispersión y la secuencia. Cada p95 de celda utiliza **95 llamadas** de cinco suites con la misma mezcla de operaciones. Por rango más próximo, p95 ocupa la posición 91 y p99 la 95; p99 coincide con el máximo y es exploratorio. Los p95 por flujo con cinco duraciones también son máximos exploratorios. Como indicador adicional se reportará `p95(E4 agrupado) − p95(E3 agrupado)`, sobre 1.140 llamadas por modalidad, **distinto de la media de diferencias emparejadas** y sin utilizar 1.140 como N independiente.

Con un supuesto externo defendible de bloques aproximadamente independientes y estables, el intervalo t bilateral aproximado del 95 % para la media emparejada tiene semiancho **`2,201 × s_d / √12`** (11 grados de libertad). Sensibilidad de planificación:

| Desviación emparejada hipotética `s_d` | Semiancho aproximado |
|---|---:|
| 10 ms | 6,35 ms |
| 20 ms | 12,71 ms |
| 50 ms | 31,77 ms |

El objetivo de semiancho **10 ms** solo sería alcanzable con `s_d ≲ 15,74 ms`; **no se estima esa desviación a partir de las dos suites de viabilidad ni se garantiza precisión/potencia**. Deben examinarse secuencia, diferencias por orden y plausibilidad de independencia/estabilidad. Con solo doce bloques, la aproximación t requiere además diferencias razonablemente compatibles con su supuesto de distribución normal; colas marcadas o dependencia temporal pueden invalidarla y no se resuelven aumentando el número de requests anidados. Si no se sostiene, se publican descriptivos y la aceptación estadística queda no concluyente; el analizador deja los intervalos en `null` por defecto y exige justificación externa explícita para calcularlos. Una precisión insuficiente no habilita añadir corridas a conveniencia. No se calculan tasas poblacionales de seguridad ni se suman resultados predictivos a estos bloques.

### 12.5. Indicadores, recursos y aceptación propuestos

Los siguientes son **presupuestos de ingeniería pendientes de ratificación**, elegidos antes de la comprobación funcional; no son SLO aprobados ni límites derivados de sus latencias.

| Dimensión | Indicador / criterio propuesto |
|---|---|
| Integridad y aislamiento | Fuente/locks/configuración/dump fijados; puertos publicados cero, redes internas, Gateway E4 proxy-only y ausencia de servicios/claves ML |
| Funcionalidad | Todos los flujos, guardas iniciales y postcondiciones correctos, cero errores HTTP/de negocio en todas las suites |
| Sobrecarga p95 principal | Extremo superior del intervalo condicional de la media `d_b` **≤20 ms** |
| Cambio relativo | Media de `r_b=100×d_b/p95(E3,b)` con bases positivas; extremo superior del intervalo condicional **≤10 %**, además del límite absoluto |
| CPU Gateway / incremento de pila | Media temporal Gateway **≤0,10 core**; incremento medio E4−E3 de backend+Gateway **≤0,10 core** |
| Memoria Gateway / incremento de pila | Máximo **muestreado** Gateway **≤64 MiB**; incremento de RAM media de pila **≤128 MiB** |
| Instrumentación | Cada servicio backend por celda: ≥5 filas temporales en ventanas medidas y sin hueco >5 s; Gateway igual en E4, detenido/N-A en E3. Errores/huecos explícitos, sin imputar muestras como independientes |
| Continuidad de sesión | Sin OOM/reinicios ni otras cargas Docker; detener ante primer fallo funcional, aislamiento/integridad, timeout o límite temporal; conservar fallos/pendientes sin reemplazar bloques |

Para la decisión de latencia se requieren **ambos** límites y los prerrequisitos funcionales/de validez. Los intervalos son marginales aproximados; no se atribuye cobertura conjunta del 95 % ni aprobación productiva. Si no se sostiene el supuesto o falta precisión, el resultado es **no concluyente**, no un PASS por comparación puntual. Recursos incompletos hacen ese indicador no evaluable; no eliminan latencias ya obtenidas. Los indicadores de CPU/RAM son descriptivos del muestreo/ciclo de trabajo, no cotas de picos instantáneos, energía ni capacidad máxima.

Cuotas verificadas en la viabilidad y fijadas en Compose:

| Servicio | CPU máxima | Memoria máxima |
|---|---:|---:|
| MySQL | 2 | 1.024 MiB |
| PHP-FPM | 2 | 768 MiB |
| Redis | 0,5 | 128 MiB |
| queue / Reverb, cada uno | 0,5 | 256 MiB |
| Nginx empresarial / Gateway, cada uno | 0,5 | 128 MiB |
| Cliente | 1 | 256 MiB |

Motor observado: **12 vCPU, 10.427.703.296 bytes de memoria, Linux**. La suma de techos E4 más cliente es 7,5 CPU y 2.944 MiB; no son reservas ni consumo medido. Sin afinidad de CPU ni host físico dedicado acreditado; antes de la campaña se exige disponibilidad del host y registrar cargas ajenas al motor/virtualización. Si cambia el entorno, declararlo y ratificarlo antes de medir.

Se reutilizará el muestreador `Resources/docker stats`, con seis servicios backend y Gateway identificado como detenido en E3. La ventana primaria de recursos abarca suites medidas **incluidas pausas fijas**, excluyendo preparación, restauración, login y calentamiento; las ventanas de flujo sin pausas son exploratorias si tienen lecturas. Reportar cobertura temporal, repeticiones CLI, errores y agregados por servicio; ponderar por tiempo cuando los intervalos lo permitan, no sumar máximos no simultáneos. CPU Docker/100 se expresa en cores equivalentes. Generador y herramientas se describen aparte de los servicios, con sus límites y consumo si se instrumenta; el diagnóstico actual excluye sus lecturas. La tasa de operaciones sobre tiempo activo se publica como tasa de esta carga cerrada secuencial, no throughput máximo.

### 12.6. Reproducción, limitaciones y dictamen

La evidencia fija imágenes por ID, overrides, perfil efectivo, fuente, locks, assets, cuotas y huellas de ejecutores. Para otra comprobación expresamente autorizada se requiere nueva copia QA/volumen vacío, dependencias de los locks, assets compilados y directorio privado vacío; el ejecutor recibe un **nombre nuevo de informe** y rechaza sobrescribir. No volver a lanzar para reemplazar esta evidencia. Comprobaciones sin campaña:

```bash
python3 -m unittest discover -s benchmarks/fermenta_qa -p test_proxy_cost.py -v
php -l benchmarks/fermenta_qa/verify_proxy_initial.php
git diff --check
```

Pasaron cinco pruebas con tiempos sintéticos: presupuesto/orden, intervalos deshabilitados sin justificación, intervalo por bloque, distinción entre cuantiles agrupados y diferencias emparejadas, y rechazo de bloques/celdas incompletos. Nginx validó la sintaxis del perfil antes de iniciar negocio. No se ejecutó el analizador sobre una campaña definitiva inexistente.

**Limitaciones:** una aplicación/versión, operador/tenant, host virtualizado y carga relacionada a concurrencia 1. HTTP interno, sin TLS, navegador visual, descarga/ejecución de assets ni cliente WebSocket acreditados en estos recorridos. El coste futuro será del salto local/configuración convencional aquí fijados, incluidos conexión y red de contenedores; no un coste universal de Nginx ni extrapolación a red distribuida. La instrumentación del cliente incluye lectura/decodificación y procesamiento local, igual que en el antecedente operativo. Restaurar datos/Redis no reinicia caches de OS/InnoDB; balanceo y calentamiento atenúan, sin garantizar eliminar, ese efecto.

La fidelidad/elegibilidad de mensajes para observación de E5 **no es prerrequisito del contraste proxy-only E3/E4**, porque no hay captura ni ML en sus modalidades; esos pendientes siguen vigentes para E5 y OE6.02. Ningún resultado de esta actividad acredita degradación, saturación, coste observacional o generalización predictiva.

**Dictamen:** viabilidad funcional local **E3/E4 acreditada** para los seis flujos, con postcondiciones equivalentes, restauración y ruta E4 efectivas y observación/inferencia ausentes. **Diseño comparativo, presupuesto y criterios listos para ratificación**, con precisión condicionada explícita; coste arquitectónico definitivo aún no estimado. El tesista conserva la decisión de investigación y el asesor su validación metodológica. **E5 no ejecutado, OE6.02 abierto y sin fusión de ramas.**

## 13. Campaña definitiva E3–E4 ratificada

### 13.1. Ratificación y conservación del diseño

**Base:** ML Security Center `ee1e168`, Fermenta `fb7e385`, Plan Maestro v1.12 y protocolo v1.5. El tesista **ratificó expresamente los doce bloques, presupuesto, secuencia, criterios y reglas de interrupción**, aceptando precisión insuficiente y un dictamen inconcluso. La [ratificación](../reports/oe6/e3_e4_campaign/ratification.json) se registra por separado y enlaza SHA-256 **`cab150e3e905eb77cad805223d6fd54e747921584b7eb079536b9d38bc7bec77`**. El archivo original del diseño conserva sus banderas históricas de propuesta/no autorización; no se reescribe para reflejar una decisión posterior. No se atribuye una firma independiente del asesor no aportada.

[Resultado/checkpoints de campaña](../reports/oe6/e3_e4_campaign/results.json) · [Ejecutor definitivo](../benchmarks/fermenta_qa/proxy_campaign.py) · [Entrada del cliente](../benchmarks/fermenta_qa/proxy_campaign_client.py) · [Agregación operativa y criterios](../benchmarks/fermenta_qa/proxy_campaign_metrics.py).

### 13.2. Implementación del procedimiento ratificado

Se reutilizan la copia QA/locks/assets cotejados, topología e imágenes fijadas, fixture, postcondiciones, cliente funcional, reloj `TimedClient`, muestreador `Resources` y analizador emparejado originales. No se repite la comprobación preliminar de viabilidad. El proyecto nuevo **`oe604-fermenta-proxy-campaign`** y su directorio privado son exclusivos de la campaña; no se reutilizan volúmenes de otra actividad.

El ejecutor rechaza un resultado preexistente, reserva el informe en modo exclusivo y publica checkpoints atómicos por slot y suite. Respeta la secuencia literal de doce bloques, una suite de calentamiento y cinco medidas por celda, restaurando el mismo dump y Redis QA antes de cada suite. El primer modo congelado es E4: se prepara su Gateway/red junto con el backend antes del primer calentamiento, sin ejecutar flujos empresariales adicionales. El cliente recibe solo modalidad y contraseña ficticia por stdin; el timeout HTTP sigue siendo 20 s y el plazo global usa reloj monotónico desde la preparación.

La entrada definitiva habilita **interrupción al primer fallo de login/flujo**, conservando sus métricas parciales y sin continuar con otros flujos de negocio. Se comprueban ruta, controles/postcondiciones, identidad de contenedores, reinicios/OOM, cuotas y ausencia de cargas Docker ajenas después de las suites. Queue y Gateway tienen únicamente los arranques/paradas previstos por restauración/modalidad; una recreación del backend o reinicio no previsto interrumpe la campaña. La configuración efectiva E4 sigue siendo proxy-only. Una interrupción no habilita reintento ni reemplazo de bloques.

La instrumentación conserva solo tiempos/conteos y agregados de flujo/suite/celda/bloque; los cuerpos, URLs, cabeceras, cookies, credenciales y snapshots no se publican ni se archivan. Las duraciones individuales necesarias para cuantiles agrupados permanecen transitoriamente en memoria del ejecutor, separadas del contenido HTTP. El dump y secretos quedan fuera de Git y se retiran al cerrar.

`Resources` se mantiene continuo durante cada celda. Se añadió una guarda de decodificación para que una fila CLI sin unidades, posible cuando queue está detenida durante restauración, cuente como error de muestreo y no termine el hilo. Las ventanas de preparación, calentamiento, login y restauración quedan excluidas del indicador primario de recursos; las pausas fijas dentro de suites medidas se incluyen, conforme al diseño. Se integra por retención izquierda entre lecturas consecutivas dentro de cada ventana, sin imputar sus bordes ni conectar ventanas separadas por restauraciones. Se publican duración efectivamente cubierta, huecos, filas, errores y salud del flujo de métricas. Los máximos de pila solo suman batches CLI completos próximos temporalmente, nunca máximos de servicios de instantes distintos; esa proximidad no convierte al CLI en una lectura atómica del motor.

El generador informa por separado CPU de su proceso después del login y máximo RSS de vida del proceso en unidades de la plataforma; no se mezcla con el consumo de backend/Gateway. El ejecutor informa su uso propio, excluyendo hijos CLI, y verifica ausencia de otras cargas Docker. La dedicación del host físico/virtualización no queda acreditada por esa comprobación: se evalúa como limitación, sin inventar una garantía de exclusividad.

Antes de iniciar negocio pasaron **14 pruebas sin QA ni F03**, con dobles/tiempos sintéticos: preservación del intento exclusivo, plazo, primer fallo, ventanas y huecos, ausencia de recursos como indefinida —no cero—, máximo de pila sin sumar máximos asincrónicos, decodificación de servicios detenidos, criterios de latencia condicionados y las cinco guardas metodológicas originales. El código/configuración y diseño usados quedan anclados por huellas en el informe; no se ajustan a las latencias observadas.

### 13.3. Ejecución, denominadores y diferencias por bloque

Se completaron **los doce bloques y 24 celdas**, en el orden literal ratificado, sin repetir viabilidad, reemplazar bloques, ampliar el presupuesto ni eliminar extremos. Marcas civiles registradas: **2026-12-08 21:05:30,642321–22:30:54,330875 UTC**. El tiempo monotónico de presupuesto, incluida limpieza, fue **5.027,7404 s (83,80 min)**; la resta de marcas civiles es **5.123,6886 s (85,39 min)**. Se conservan ambas mediciones, ambas inferiores a 90 minutos, sin atribuir una causa no verificada a su discrepancia. El límite de ejecución y las latencias del cliente usan reloj monotónico; los recursos emplean las marcas civiles de sus ventanas y sus guardas de huecos. Esta diferencia de relojes limita la corroboración temporal y no se corrige repitiendo corridas.

| Denominador | Previsto | Completado |
|---|---:|---:|
| Bloques / celdas | 12 / 24 | 12 / 24 |
| Suites medidas / calentamiento | 120 / 24 | 120 / 24 |
| Restauraciones verificadas | 144 | 144 |
| Flujos medidos / calentamiento | 720 / 144 | 720 / 144 |
| Llamadas medidas / calentamiento | 2.280 / 456 | 2.280 / 456 |
| Métodos de login excluidos | 432 | 432 |
| Métodos terminales exitosos, incluido login | 3.168 | 3.168 |
| Errores HTTP medidos / de negocio | 0 / 0 exigidos | 0 / 0 |
| Suites pendientes, medidas / calentamiento | 0 / 0 al cierre completo | 0 / 0 |

Cada suite satisfizo sus nueve guardas iniciales y ocho postcondiciones empresariales. Se conservaron login, sesión, CSRF, permisos, tenancy y snapshots originales. Los efectos persistidos fueron los prefijados: producto/cliente editados, pedido de 20, venta pagada de 10, stock 101, dos movimientos y cero jobs fallidos. Estos conteos no equivalen a muestras independientes ni a requests de red: el cliente sigue redirecciones normales.

Cada celda aporta **95 llamadas medidas**; `Δ` siempre es **E4−E3**. CPU/RAM de pila suman backend más Gateway cuando está activo; sus diferencias se calculan con las medias temporales de cada celda.

| Bloque | Orden | p95 E3 (ms) | p95 E4 (ms) | Δp95 (ms) | Δ relativo (%) | ΔCPU (cores) | ΔRAM media (MiB) |
|---:|---|---:|---:|---:|---:|---:|---:|
| 1 | E4→E3 | 99,9034 | 110,4722 | +10,5688 | +10,5790 | −0,000658 | −35,3365 |
| 2 | E3→E4 | 106,6490 | 114,1533 | +7,5043 | +7,0364 | +0,063624 | +3,4672 |
| 3 | E4→E3 | 120,8347 | 113,0963 | −7,7384 | −6,4041 | −0,011787 | +2,5648 |
| 4 | E3→E4 | 115,2343 | 110,4031 | −4,8312 | −4,1925 | −0,008408 | +2,5145 |
| 5 | E3→E4 | 113,5580 | 109,5936 | −3,9644 | −3,4911 | −0,020048 | +3,2834 |
| 6 | E4→E3 | 122,2193 | 121,5525 | −0,6668 | −0,5456 | +0,018560 | +2,6491 |
| 7 | E4→E3 | 119,4933 | 116,4824 | −3,0109 | −2,5197 | +0,019672 | +2,3977 |
| 8 | E3→E4 | 116,5604 | 118,4278 | +1,8674 | +1,6021 | +0,018902 | +2,7752 |
| 9 | E4→E3 | 110,7508 | 124,9674 | +14,2166 | +12,8366 | +0,060122 | +2,5699 |
| 10 | E3→E4 | 102,9355 | 109,7109 | +6,7754 | +6,5822 | −0,015787 | +2,7998 |
| 11 | E3→E4 | 108,8192 | 106,0835 | −2,7357 | −2,5140 | +0,019036 | +1,2810 |
| 12 | E4→E3 | 101,8507 | 106,4930 | +4,6423 | +4,5579 | −0,003044 | +2,0938 |

**Estimando principal observado:** media de diferencias p95 **+1,8856 ms**, desviación entre bloques **6,8380 ms**; media de cambios relativos **+1,9606 %**. Las diferencias abarcan **−7,7384 a +14,2166 ms**. No se descartan las negativas ni los bloques con cambio relativo puntual >10 %: el criterio ratificado se aplica al intervalo de la media, no a cada bloque aislado. Los cambios negativos no demuestran una mejora causal del proxy.

### 13.4. Latencias agrupadas, flujos y recursos

| Latencia empresarial agrupada (ms) | E3 · N=1.140 | E4 · N=1.140 |
|---|---:|---:|
| Media | 63,6449 | 65,6889 |
| Mediana | 60,2833 | 62,0939 |
| p95 | 107,1061 | 110,8411 |
| p99 | 128,3599 | 131,9972 |
| Mínimo | 35,0590 | 36,9064 |
| Máximo conservado | 167,3339 | 167,4724 |

La diferencia de p95 **agrupados** es **+3,7350 ms**, estimador secundario distinto de la media emparejada +1,8856 ms; los cuantiles no son lineales. Las 1.140 llamadas por modo no sustituyen los doce bloques como unidad de incertidumbre. Se mantuvo rango más próximo, sin calentamiento/login ni recorte de latencias.

Cada flujo tiene **60 duraciones medidas por modo**; incluyen las operaciones y procesamiento local del cliente, excluyendo pausas/login/restauración:

| Flujo | Media E3 (ms) | Media E4 (ms) | p95 E3 (ms) | p95 E4 (ms) |
|---|---:|---:|---:|---:|
| Productos | 205,6383 | 215,6849 | 251,9150 | 254,4918 |
| Clientes | 181,9821 | 189,9943 | 211,6000 | 226,9024 |
| Pedidos | 307,5536 | 315,7049 | 388,7461 | 355,0234 |
| Inventario | 172,7278 | 177,4172 | 201,3192 | 202,7346 |
| Venta/POS | 241,3263 | 247,4487 | 285,3219 | 284,0715 |
| Consultas | 100,3340 | 102,1561 | 116,6180 | 116,6798 |

La tasa sobre tiempo activo fue **4,8762 flujos/s E3** y **4,7768 E4**, correspondiente a esta carga cerrada secuencial; no representa capacidad máxima ni una prueba de estrés.

Se obtuvieron **6.639 filas en ventanas medidas**, distribuidas en **156 series servicio×celda** (72 E3 y 84 E4), con cobertura válida en todas: mínimo **40 filas por serie**, hueco máximo **1,1624 s**, cero errores de decodificación y streams saludables. El tiempo integrado entre lecturas cubrió **82,07–92,42 %** de las ventanas según serie; se preservaron los bordes sin imputación. Cumple las guardas ratificadas de ≥5 filas y huecos ≤5 s, pero no transforma filas CLI repetidas en observaciones independientes.

Las siguientes medias son promedios con igual peso de las doce medias temporales de celda por modo; no ponderan bloques por número de filas:

| Servicio | CPU media E3 (cores) | CPU media E4 (cores) | RAM media E3 (MiB) | RAM media E4 (MiB) |
|---|---:|---:|---:|---:|
| MySQL | 0,065970 | 0,068879 | 604,4809 | 601,3703 |
| Nginx empresarial | 0,003096 | 0,003121 | 13,5160 | 13,4133 |
| PHP-FPM | 0,263162 | 0,267642 | 133,8473 | 133,7746 |
| queue | 0,007907 | 0,009332 | 38,5959 | 38,5332 |
| Redis | 0,007779 | 0,008050 | 8,3677 | 8,2524 |
| Reverb | 0,000700 | 0,000759 | 42,0763 | 42,0117 |
| Gateway | Detenido/N-A | 0,002511 | Detenido/N-A | 2,9503 |
| **Pila total** | **0,348613** | **0,360295** | **840,8841** | **840,3058** |

Incrementos medios emparejados: **+0,011682 core y −0,5783 MiB**. El máximo muestreado del Gateway fue **4,508 MiB**. Máximos de pila por batches CLI completos: **847,222 MiB E3 y 850,609 MiB E4**, no suma de máximos de servicios de diferentes instantes. La RAM negativa agregada conserva el bloque 1, **−35,3365 MiB**, mientras los otros bloques fueron positivos; **no demuestra ahorro de memoria por introducir el Gateway ni se atribuye una causa no verificada**. No se eliminó ese valor para cambiar el dictamen.

El generador consumió, en suites medidas excluido login, **3,407911 s CPU de proceso en E3** y **3,512468 s en E4**; su máximo RSS de vida del proceso, incluido login, queda en unidades nativas de plataforma en el JSON. El orquestador informó **6,519473 s de usuario y 2,235582 s de sistema**, excluyendo sus hijos Docker CLI. No son consumo total del host ni se suman a los indicadores de la pila. Las cuotas originales se mantuvieron y no hubo OOM/reinicio inesperado.

### 13.5. Supuestos y evaluación de criterios ratificados

Los descriptivos y diferencias se aplicaron a **todos** los bloques, sin modificar el análisis preespecificado. El analizador conservó sus intervalos en **`null`**: no se acreditó suficientemente la independencia/estabilidad de bloques de una única sesión en host virtualizado compartido, ni dedicación del host físico. Restauraciones no reinician caches de OS/InnoDB y la exclusividad Docker no controla toda la instrumentación, servicios del host o virtualización. Los diagnósticos de orden/secuencia no sustituyen esa justificación, ni demostrarían por sí solos que los supuestos son imposibles.

Media de diferencias cuando E3 fue primero: **+0,7693 ms**; con E4 primero: **+3,0019 ms**. Primeros seis bloques: **+0,1454 ms**; últimos seis: **+3,6258 ms**. Se publican como diagnósticos descriptivos, sin prueba alternativa, eliminación de bloques o atribución causal al orden. La desviación observada pequeña no autoriza por sí sola el intervalo t ni una precisión formal de 10 ms; esta queda **no evaluable**, no demostrada como insuficiente o suficiente.

| Criterio ratificado | Evidencia observada | Estado |
|---|---|---|
| Funcionalidad y postcondiciones completas | 144 suites correctas, cero errores/pendientes | **Satisfactorio** |
| Aislamiento / ausencia de observación e inferencia | Redes internas, cero puertos, perfil proxy-only, sin claves/servicios ML | **Satisfactorio** |
| Presupuesto y orden | 12 bloques, 120+24 suites, sin reemplazos/reintentos, <90 min por ambos relojes | **Satisfactorio** |
| Sobrecarga absoluta p95, extremo superior ≤20 ms | Punto +1,8856 ms; intervalo válido no habilitado | **Inconcluso** |
| Sobrecarga relativa, extremo superior ≤10 % | Punto +1,9606 %; intervalo válido no habilitado | **Inconcluso** |
| Cobertura de recursos | 156/156 series válidas, hueco máximo 1,1624 s | **Satisfactorio** |
| Gateway CPU media ≤0,10 core | 0,002511 core | **Satisfactorio descriptivo** |
| Gateway máximo RAM muestreado ≤64 MiB | 4,508 MiB | **Satisfactorio descriptivo** |
| Incremento CPU media de pila ≤0,10 core | +0,011682 core | **Satisfactorio descriptivo** |
| Incremento RAM media de pila ≤128 MiB | −0,5783 MiB | **Satisfactorio descriptivo** |
| Precisión, semiancho 10 ms | Sin intervalo estadístico válido habilitado | **No evaluable** |
| Condición completa del host | Sin otras cargas Docker verificadas; exclusividad física no acreditada | **No evaluable** |

No se observó un criterio clasificado como **incompatible** en esta ejecución. Eso no transforma los criterios inconclusos/no evaluables en satisfactorios ni acredita un PASS global: la regla de latencia exigía extremos superiores válidos, no puntos por debajo de los umbrales. Los límites de recursos se cumplen como guardas descriptivas de ingeniería del muestreo, no como cotas poblacionales o de picos instantáneos.

### 13.6. Integridad, cierre y dictamen científico

La [auditoría agregada](../reports/oe6/e3_e4_campaign/audit.json), producida por [verify_proxy_campaign.py](../benchmarks/fermenta_qa/verify_proxy_campaign.py) sin HTTP/Docker/ML, pasó **20 comprobaciones**: diseño, orden, slots y denominadores, cuotas, perfil Gateway, postcondiciones, recomputación de estimadores/criterios e integridad. Las 1.298 fuentes exportadas mantuvieron el mapa de blobs **`5f0be3cf07a54c69f7a341f19cd9611226617150ff7f1e67ff32d68a73cd3517`**. Se preservaron cambios locales originales de Fermenta, F03/manifiesto, contrato y bancos e informes predictivos; no hubo entrenamiento ni nuevas clasificaciones.

| Evidencia | SHA-256 |
|---|---|
| Ratificación | `0f29bc1e9b1baa581a260fdb23c036030452cee90e46f8c762d4e19d0f3c59fc` |
| Resultado definitivo | `ba00a7e6dda7e504649650ff5f416d34929c9a59f4a96abd6493b8c44699bd51` |
| Auditoría agregada | `73ff185a8ff10497cfe2a24a6527b6b5a1ac079816824fc71c69458919e50af0` |

Se retiraron contenedores, redes y volumen MySQL del proyecto exclusivo; se borraron dump y archivos privados, sin errores de cierre. Los volúmenes históricos no se eliminaron. El informe no se sobrescribe ni la campaña se repite para mejorar un resultado. Las comprobaciones sintéticas pueden ejecutarse sin negocio mediante `python3 -m unittest discover -s benchmarks/fermenta_qa -p 'test_proxy*.py' -v`; el verificador de la evidencia cerrada rechaza sobrescribir su auditoría existente.

**Dictamen científico:** E3/E4 completaron el contraste funcional autorizado, mostrando **una sobrecarga p95 media emparejada descriptiva de +1,8856 ms (+1,9606 %)** y recursos dentro de las guardas muestreadas, con todos los resultados/extremos conservados. Es evidencia local condicionada a esta versión, host, configuración HTTP sin TLS, carga secuencial y cliente programático; no acredita navegador/WebSocket completo, capacidad máxima, degradación, coste distribuido ni una sobrecarga universal del Gateway. **La aceptación estadística de latencia es inconclusa**, no un incumplimiento probado ni una aprobación de SLO. La independencia/precisión no se obtiene aumentando artificialmente el N con requests o filas de recursos. El tesista conserva las decisiones de investigación y el asesor su validación metodológica. **E5 no ejecutado y OE6.02 permanece abierto; sin fusión de ramas.**

## 14. OE6.02 · Adaptador observacional Fermenta QA

> **Nota de vigencia:** los cortes originales de esta sección describen la fase estática previa. La ampliación empresarial y su estado actual se documentan en la sección 16; no usar las tablas de baseline de esta sección como baseline operativo después de la migración.

**Actualización OE6.02:** el runtime PHP está en `APP_ENV=qa` con identidad exclusiva `Fermenta QA Interactiva` (`int_5307c8b8b7ea45fba53f692d1fb4db04`), y el perfil del colector está ligado a esa identidad. La clave permanece en `/home/jsena/projects/Fermenta/.env.docker.local`, modo 0600 e ignorada por Git. Se amplió la proyección GET/HEAD y se añadió selección Livewire por componente/campo; exclusiones y ámbitos de representación se persisten minimizados por integración. La ampliación de SQLite es aditiva; las 118 filas previas se preservaron con scope `unknown`. No se alteró MySQL empresarial ni sus datos sintéticos. Las suites focalizadas ejecutadas constan en la sección 16.

### Adaptador y fronteras de datos

Fermenta registra `ObserveQaHttpOperations` como middleware global, apagado por defecto y auto-restringido a `APP_ENV=qa`. Se ejecuta tras la respuesta empresarial y la entrega al colector es best-effort. En cada request solo envía un sobre explícito de predictores permitidos o un motivo de exclusión sin Method/Path. GET/HEAD usa rutas/query exactas y acotadas. Livewire se reconoce por `/livewire/update`; snapshot se decodifica localmente solo para identificar un componente permitido y derivar un modo categórico sin exportar el snapshot. Updates/calls se filtran mediante perfiles cerrados; la proyección se serializa como `partial`. Cookies, Authorization, sesión, CSRF, snapshot, memo, campos no permitidos, archivos y body bruto no se exportan ni registran.

El perfil QA solo lo habilita el `integration_id` dedicado. GET/HEAD se limita a `/`, `/products` y rutas exactas permitidas de productos, clientes, pedidos, ventas, consultas e inventario. Los GET/HEAD con query capturan la query completa solo si todas sus keys y valores pasan la allowlist. Body ausente se representa como `absent`; el contrato se considera completo para esas lecturas. POST se admite únicamente en `/livewire/update`, con todos los componentes del batch dentro del catálogo permitido; el Body transportado es una proyección JSON de campos/calls seleccionados y se marca `partial`. Snapshot/memo se usa localmente para identificar el componente/modo, nunca se transmite. Se omiten ids/nombres personales, direcciones, notas, motivos, imágenes, campos de documento, sesión y valores libres no admitidos. Operaciones sin representación se persisten como `non_classifiable` con código fijo y sin method/path/raw. PUT/PATCH/DELETE no aparecen como rutas de negocio en Fermenta para los flujos revisados; los cambios CRUD actuales se transportan por Livewire POST. La anulación/desactivación se observa cuando está mapeada, pero **no se simula eliminación física**.

Los contadores locales siguen disponibles (`observed`, `excluded`, `submitted`, `collector_accepted`, `failed`). El colector persiste una fila minimizada por representación admitida y una fila de exclusión por solicitud no clasificable, ambas asociadas al integration ID. El Dashboard expone observadas, clasificadas, excluidas, fallidas y pendientes, más distribución complete/partial/non_classifiable/unknown y motivos categóricos. HTTP 202 confirma recepción contable; solo estado terminal `succeeded` significa clasificación. Fallos de envío cuando el colector está indisponible siguen siendo locales y no se reconcilian automáticamente en el Dashboard.

### Activación y reversión local

Configurar **solo** en el entorno QA local, sin guardar secretos en Git:

```dotenv
APP_ENV=qa
FERMENTA_QA_OBSERVATION_ENABLED=true
FERMENTA_QA_OBSERVATION_COLLECTOR_URL=http://<host-o-alias-interno>:8090
FERMENTA_QA_OBSERVATION_INTEGRATION_ID=<identidad-Fermenta-QA-activa>
FERMENTA_QA_OBSERVATION_INTEGRATION_KEY=<clave-en-gestor-local>
```

La identidad previamente acreditada en el histórico fue revocada (sección 8.3); usar una identidad vigente custodiada localmente, no reactivar ni reutilizar secretos revocados. El endpoint debe ser alcanzable desde el proceso PHP dentro de la topología privada QA. Tras ajustar configuración, limpiar solo la configuración de Fermenta y reiniciar PHP para cargar variables; después navegar normalmente por la UI. Desactivar estableciendo `FERMENTA_QA_OBSERVATION_ENABLED=false` o quitando el bloque/credenciales y reiniciando PHP. También puede marcarse la identidad `inactive` mediante la administración existente; no borrar volúmenes de historial. Nunca publicar 8090 ni usar este adaptador en producción.

### Cobertura y limitaciones vigentes

Cobertura de código: lecturas GET/HEAD de rutas allowlisted; proyecciones parciales Livewire de `products.product-form`, listados de productos, `StockAdjustmentForm`, `clients.client-form`/listado, `orders.order-form`/listado, `sales.sales-point`, anulación de venta, cuentas por cobrar e inventario. Campos personales/libres, componentes no permitidos, batches mixtos y métodos/rutas desconocidos quedan excluidos. El Dashboard separa denominadores y scopes. La política no implica cobertura de todos los campos, componentes ni operaciones del SaaS.

Pruebas específicas tras la ampliación: 21 pruebas del collector, 9 pruebas PHP de proyección/middleware y 11 pruebas feature del Dashboard. Cubren envelopes complete/partial/excluded, identidad dedicada, persistencia SQLite y actualización aditiva, campos Livewire seleccionados, ausencia de snapshot/CSRF/PII en mensajes, scopes y denominadores. No se repitieron campañas históricas ni pruebas de infraestructura.

### Demostración manual preparada y línea base

Ya está activa la identidad dedicada. El override local y el archivo de entorno no se versionan. El PHP solo se conectó a la red interna existente del colector; no se publicó el puerto 8090 ni se alteraron Nginx, rutas, middleware empresariales, autenticación, permisos, tenancy o base de datos.

Línea base reiniciada para la demostración manual. Durante la preparación apareció una clasificación `benign` adicional con F03 1.2 para esta identidad, timestamp `2026-12-09T16:37:17.893276Z`; por minimización no se persiste Path, así que no se atribuye a una ruta o navegación específica. Se conserva y se toma como offset inicial del Dashboard. Los contadores locales se reiniciaron después para iniciar el embudo manual en cero.

| Agregado inicial | Valor |
|---|---:|
| Integración `int_5307c8b8b7ea45fba53f692d1fb4db04` | active |
| Observaciones persistidas antes de navegación manual | 1 |
| Clasificaciones (`benign / sqli / xss`) | 1 / 0 / 0 |
| Errores del colector | 0 |
| Cache Fermenta `observed / excluded / submitted / collector_accepted / failed` | 0 / 0 / 0 / 0 / 0 |
| Health del colector desde PHP | HTTP 204 |

Comprobación manual breve: abrir `http://app.fermenta.test:8083`, autenticarse normalmente y visitar Productos → Panadería, Productos → Compras y ventas, y Productos → Materias primas. Los GET exactos sin query producen resultados automáticamente; no realizar escrituras con el fin de clasificarlas. En Fermenta, comparar incrementos de `observed`, `excluded`, `submitted`, `collector_accepted`, `failed`. En ML Security Center abrir `http://localhost:8080` → Aplicaciones → `Fermenta QA Interactiva`, y recargar el detalle si ya estaba abierto antes de completar la cola; la página no actualiza en vivo. En el corte de conciliación, se observaron siete nuevas clasificaciones y un offset previo. `collector_accepted` solo es confirmación HTTP 202, no reemplaza el estado terminal del Dashboard.

Para detener el adaptador, mover temporalmente `docker-compose.override.yml` fuera de ese nombre y ejecutar `docker compose up -d --no-deps php`; PHP vuelve a `APP_ENV=local` y deja de estar en la red del colector. Restaurar el override reactiva la configuración sin modificar la base. La clave permanece en el archivo local 0600 mientras el tesista decida conservarla; revocar la integración en Administración invalida inmediatamente el envío.

**Dictamen actualizado:** perfil QA limitado y específico por identidad implementado, pruebas aprobadas y servicios afectados actualizados. A la conciliación de la sección 15 hay siete nuevas clasificaciones satisfactorias además del offset previo. Path no se conserva, de modo que las filas no se asignan a una ruta individual. La cobertura sigue limitada a la allowlist; no se declara cobertura completa. **OE6.02 continúa abierto; no se declara E5.**

## 15. OE6.02 · Conciliación de la primera tanda de observaciones

**Conciliación al diagnóstico:** la identidad cargada por `fermenta-php` es la misma integración dedicada consultada (`int_5307c8b8b7ea45fba53f692d1fb4db04`, activa); no se leyó ni divulgó su credencial. Frente al corte del tesista (`76/69/7`), una primera lectura fue `77/70/7`; al cierre de la revisión se observó `79/72/7/7/0` para `observed/excluded/submitted/collector_accepted/failed`. Así, las tres observaciones adicionales entre cortes fueron excluidas y no crearon nuevos envíos. En ambos cortes se cumple `observed = excluded + submitted`; no hubo fallo del adaptador.

El colector conserva **8 observaciones** para la identidad: 1 resultado previo que constituye el offset y **7 nuevos**, exactamente los 7 envíos posteriores. Las 8 filas están en estado `succeeded`, sin pendientes, descartes ni errores; las 8 predicciones son `benign`, candidate F03, modelo M02, bundle 1.2 y contrato `oe4.http.v1`. Las siete nuevas tienen medias descriptivas `inference_ms=10,1794 ms`, `queue_ms=20,8441 ms` y `observation_ms=83,4443 ms`; no se persiste Path, por lo que no se atribuye individualmente una ruta a una fila.

El worker está en ejecución y la persistencia SQLite concilia los estados terminales. Desde el propio contenedor web, el API administrativo devolvió HTTP 200 para la identidad exacta: listado agregado con 8 observaciones/8 clasificaciones/0 errores; consulta de detalle para **24h, 7d y all** devolvió 8/8 en los tres periodos. Los siete resultados no faltan en el Dashboard backend ni están fuera de la ventana temporal.

**Causa de la discrepancia visible:** la página de detalle se renderiza mediante una consulta al cargar/aplicar periodo y no hace polling ni actualización en vivo. Una pestaña abierta antes de finalizar la cola conserva su snapshot visual anterior aunque el backend ya tenga los resultados. Recargar el detalle de `Fermenta QA Interactiva` (periodo 24h o 7d) muestra las 8 clasificaciones, incluido el offset previo. No se acreditó defecto de identidad, cola, worker, persistencia, consulta API ni filtro temporal; no se hizo cambio de código para simular actualización ni se alteraron contadores o registros históricos.

**Dictamen:** los siete envíos con 202 terminaron clasificados y son visibles por el API que alimenta el Dashboard. La causa raíz observada es la expectativa de actualización automática de una vista estática; basta recargar la página. No se modificó F03, contrato, política, historial ni datos HTTP. La cobertura y el alcance siguen limitados a las tres rutas GET/HEAD aprobadas.

## 16. OE6.02 · Perfil empresarial minimizado y denominadores por integración

**Cambios vigentes:** el runtime PHP está en `APP_ENV=qa` con la misma identidad exclusiva Fermenta QA Interactiva (`int_5307c8b8b7ea45fba53f692d1fb4db04`). No se regeneraron ni rotaron secretos. El perfil del collector solo admite el integration ID dedicado. F03/M02 1.2, contrato `oe4.http.v1`, parser/vectorizador y reglas de autenticación/tenancy de Fermenta permanecen intactos.

### Representaciones y campos permitidos

| Solicitud real | Selección | Scope persistido |
|---|---|---|
| GET/HEAD en `/`, `/products`, `/products/bakery`, `/products/purchase-sales`, `/products/raw-materials`, `/clients`, `/orders`, `/orders/create`, `/orders/packaging`, `/orders/accounts-receivable`, `/orders/recurring`, `/sales-point`, `/sales/history`, `/sales/accounts-receivable`, `/production/stock-movements` | Method, Path y Query completa únicamente cuando todas las keys/valores pasan la allowlist por ruta; Body `absent` solo si el framing observado indica que no existe | `complete` relativo a los cuatro predictores de `oe4.http.v1` |
| POST `/livewire/update` | Alias de componente, modo categórico derivado localmente y subset de `updates`/`calls` establecido por perfiles exactos | `partial`; el Body es una proyección JSON, no el body original |
| Resto de rutas/métodos, queries fuera de perfil, componentes/calls no aprobados, entrada con archivos o campos libres/sensibles | El colector recibe solamente un código fijo de exclusión, sin Method, Path ni valores empresariales | `non_classifiable` |

Perfiles Livewire incluidos: ProductForm create/update; listados/toggleStatus de productos; StockAdjustmentForm de saldo inicial/ajuste; ClientForm (solo ID de tipo documental de catálogo) y listado; OrderForm create/update/cancel; SalesPoint carrito/confirmSale y cancelación de venta; listados de pedidos/cuentas por cobrar y stock movements. Los campos allowlisted son escalares/enum/números definidos en ambos lados (Fermenta y collector). Se omiten siempre `snapshot`, checksum, memo completo, CSRF, cookie/sesión, Authorization, datos de persona/documento, email, teléfono, dirección, notas/motivos libres, imágenes y propiedades no aprobadas. Snapshot/memo solo se inspecciona localmente para identificar componente y un modo categórico; nunca forma parte del envelope transmitido ni se persiste.

La consulta no tiene endpoint empresarial PUT/PATCH/DELETE en las rutas QA revisadas; las escrituras de los seis módulos usan POST Livewire. El perfil no habilita verbos/rutas no existentes. La UI ofrece desactivación lógica de producto/cliente y cancelación/anulación; no se incorporó borrado físico ni se ejecutó una eliminación. Si el batch Livewire mezcla un componente no allowlisted, se excluye el request completo para evitar ambigüedad.

### Persistencia y denominadores

El collector conserva filas `observation_results` para representaciones clasificables y usa la tabla nueva `observation_exclusions` para requests no clasificables. Cada exclusión guarda solo UUID, integration ID, timestamp, reason code enumerado y scope. `observation_results` añadió `representation_scope` aditivamente, con legacy `unknown`; no se reconstruyen ámbitos de filas históricas. No se elimina ni reescribe historial. El worker envía a inference solo `{contract_version,predictors}`; scope y metadatos quedan fuera del input F03.

El Dashboard por integración ahora muestra observadas, clasificadas (`succeeded`), excluidas, fallidas, pendientes (`queued/processing`), distribución de scopes, motivos y latencias existentes. El total observado central es resultados admitidos más exclusiones recibidas. Las fallas de envío mientras el collector está inaccesible permanecen en el cache local Fermenta `failed`; no pueden aparecer centralmente hasta que exista recepción, y no se afirma una reconciliación automática de esa ventana.

**Estado local al preparar la demostración (sin reset):** el upgrade aditivo preservó **118 resultados globales** en SQLite. Para la identidad Fermenta había 19 resultados existentes, 19 `succeeded`, todos scope `unknown`, cero exclusiones del esquema nuevo y ningún pendiente; no se ejecutaron operaciones empresariales de la demostración. Los contadores cache locales permanecían acumulados de la versión anterior (`observed=253`, `excluded=225`, `submitted=63`, `collector_accepted=63`, `failed=5`). No son conciliables fila a fila con los 19 resultados porque el collector anterior respondía 202 a algunas exclusiones sin persistirlas. Se conservaron tal cual y servirán solo como offset; no se les atribuye retroactivamente scope ni operación.

### Pruebas y preparación manual

Pruebas específicas: **21** pruebas del collector en contenedor, **9** pruebas PHP de proyección/middleware (83 aserciones) y **11** pruebas feature del Dashboard (83 aserciones), más `py_compile`, Pint PHP y build Vite. Cubren rutas/métodos, perfiles, privacidad, scopes, persistencia de exclusiones, denominadores y vista. Se actualizaron únicamente collector/worker, PHP Fermenta y web; MySQL, Redis e inference no fueron reiniciados ni reconstruidos. El worker tenía cola vacía antes del cambio; el historial persistido quedó intacto.

Para la demostración final, la tesista debe iniciar sesión normalmente en `http://app.fermenta.test:8083` y crear/editar un producto sintético, además de recorrer clientes, pedidos, POS, inventario y consultas. El detalle individual está en `http://localhost:8080` → Aplicaciones → Fermenta QA Interactiva, con actualización cada dos segundos. Comparar los deltas desde los offsets preservados; no ejecutar comandos de emisión ni escrituras fuera de la UI ordinaria. No se ejecutaron aquí operaciones empresariales autenticadas ni se atribuyen los cuatro GET nuevos a una acción concreta.

**Dictamen:** integración implementada y servicios actualizados; F03/contrato intactos, scopes y exclusiones segregados por identidad, UI con denominadores. La representación Livewire es parcial y las operaciones PUT/PATCH/DELETE/borrado físico no forman parte de los endpoints actuales. La demostración manual de resultados nuevos por operación real queda pendiente del tesista; **OE6.02 sigue abierto y no se declara cobertura completa ni E5**.

## 16. OE6.02 · Proyección empresarial QA y denominadores por integración

**Cambios vigentes:** perfil Fermenta QA mantenido exclusivamente para `int_5307c8b8b7ea45fba53f692d1fb4db04`. Se añadieron al colector metadatos de `representation_scope`, persistencia separada de exclusiones (`observation_exclusions`) y agregados por integración. `observation_results` recibió únicamente una columna `representation_scope` con default `unknown`; la migración aditiva conservó las 118 filas existentes, que al despliegue mostraron scope `unknown`. No se tocaron datos de Fermenta ni se reiniciaron contadores/historial.

### Alcance representacional

| Fuente real | Admisión/selección | Scope | Resultado esperado |
|---|---|---|---|
| GET/HEAD en rutas empresariales allowlisted (`/products/bakery`, `/products/purchase-sales`, `/products/raw-materials`, `/clients`, `/orders`, `/orders/create`, `/orders/packaging`, `/orders/accounts-receivable`, `/orders/recurring`, `/sales-point`, `/sales/history`, `/sales/accounts-receivable`, `/production/stock-movements`) | Method, Path, Query completa solo con keys/valores enumerados, Body `absent` por framing | `complete` respecto a `oe4.http.v1` | Clasificación F03 cuando los cuatro predictores son válidos |
| POST `/livewire/update` | Solo componentes y campos/calls del allowlist en [ObservationProjector](../../Fermenta/app/Services/SecurityObservation/ObservationProjector.php); el snapshot se consulta localmente solo para alias/modo, no se transmite | `partial` | Clasificación F03 con Body JSON de la proyección seleccionada, no del cuerpo original |
| Otras rutas/métodos, query/body fuera de política, componentes desconocidos/mezclados o valores no permitidos | Solo `reason_code` categórico y scope `non_classifiable`, sin método/path/query/body originales | `non_classifiable` | Fila de exclusión por identidad, sin inferencia |

En todas las clases se omiten cookies, Authorization, CSRF, snapshots, memo, headers originales, archivos, texto de búsqueda libre, nombres/datos personales, direcciones, notas, razones libres e identificadores no incluidos en la lista. Las proyecciones Livewire son parciales aunque la acción empresarial sea exitosa. Las operaciones de creación/actualización de producto (`products.product-form.save`), activación/desactivación por `toggleStatus`, guardado de cliente, guardado/cancelación de pedido, carrito/confirmación/anulación de venta y ajuste/saldo inicial de stock tienen campos permitidos explícitos. En clientes se conserva solo tipo documental de catálogo, nunca número/nombre/email/teléfono. En POS se omite cliente; en stock se omiten reason y operation key.

El inventario actual de rutas revisado no contiene APIs empresariales PUT/PATCH/DELETE para estas áreas: los cambios CRUD UI revisados usan POST Livewire. Esos verbos quedan excluidos en vez de inventar rutas/eventos. Fermenta ofrece desactivación lógica de producto/cliente y cancelación/anulación de pedido/venta, pero no se encontró una acción de borrado físico de producto/cliente que se haya habilitado. No se afirma soporte para borrar entidades de negocio.

### Embudo del Dashboard y línea base tras migración

El Dashboard por integración muestra `observations`, `classifications`, `excluded`, `errors` y `pending`, estados, scopes `complete/partial/non_classifiable/unknown`, motivos categóricos, predicciones y latencias existentes. `observations` del collector es el total de filas admitidas más exclusiones persistidas; classifications es sólo estado `succeeded`; failed incluye `inference_failed`, `invalid_response` y `discarded`; pending es `queued + processing`. Fallos de envío cuando la conexión al collector no existe permanecen en el contador local `failed` de Fermenta, ya que el servidor central no puede persistir un evento si está inaccesible.

Baseline de migración: **19 observaciones / 19 clasificaciones benign / 0 excluidas / 0 fallidas / 0 pendientes**, todas scope `unknown`. En un snapshot posterior se observan **34 observaciones / 23 clasificaciones benign / 11 excluidas / 0 fallidas / 0 pendientes**: 15 filas nuevas, cuatro `complete` clasificadas y once `non_classifiable`. Esos cuatro GET/HEAD no conservan Path, por lo que no pueden atribuirse a una pantalla específica; no hay scope `partial`, así que todavía no se acredita una escritura Livewire clasificada. Las once exclusiones llevan el motivo histórico genérico `unsupported_route_or_method`, previo al refinamiento actual. Los contadores Fermenta en ese corte fueron `observed=268`, `excluded=236`, `submitted=78`, `collector_accepted=78`, `failed=5`, sin reset; sus deltas respecto al baseline cache previo (253/225/63/63/5) son 15/11/15/15/0. El collector anterior respondía 202 también a exclusiones sin persistirlas; no se reconstruyen filas faltantes ni se atribuyen rutas a resultados históricos.

### Pruebas, servicios y demostración

Pruebas específicas ejecutadas: **21** pruebas del colector en contenedor; **9** pruebas PHP de proyección/middleware; **11** pruebas feature web. Cubren campos permitidos y prohibidos, métodos, componentes Livewire, scopes, exclusión sin raw, identidad Fermenta, persistencia/consulta, actualización aditiva de SQLite y presentación del Dashboard. F03 y `oe4.http.v1` permanecen sin cambios.

Se actualizaron solo collector/worker, PHP de Fermenta y web de ML Security Center. MySQL, Redis, inference y datos empresariales no se recrearon. Durante la preparación aparecieron 15 filas nuevas asociadas a la identidad: cuatro clasificaciones completas y once exclusiones; no hay scopes parciales. La ausencia de Path impide asignar esas clasificaciones a una ruta específica, y no se atribuyen a un producto creado/modificado en particular. El tesista debe iniciar sesión normalmente en `http://app.fermenta.test:8083` y navegar por las pantallas empresariales; el Dashboard actualizado está en `http://localhost:8080` → Aplicaciones → `Fermenta QA Interactiva` y refresca cada 2 s. No se ejecutaron aquí escrituras de negocio. PUT/PATCH/DELETE nativos y borrado físico permanecen no soportados por las rutas revisadas.

**Dictamen:** la integración permite inferencia sobre GET/HEAD completos y proyecciones Livewire parciales, contabilizando exclusiones y scopes por identidad sin exportar sesiones/snapshots/requests completos. El snapshot contiene cuatro clasificaciones completas no atribuibles por ruta y once exclusiones; todavía no hay clasificación `partial` Livewire demostrada. Crear/modificar producto está soportado por perfil y pruebas, pero falta vincularlo a una acción manual de navegador. **OE6.02 permanece abierto; no se declara E5 ni cobertura completa.**
