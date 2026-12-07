# OE6.04 · Preparación de Fermenta QA y protocolo propuesto

**Versión:** 1.0 · 7 de diciembre de 2026. **Estado:** preparación funcional aislada; E3–E5 no ejecutados. **Referencia ML Security Center:** `dfd0796`, rama `feature/oe6-gateway`. [Plan Maestro](Plan_Maestro_OE6.md), sección 23. [Resumen de preparación](../reports/oe6/oe604_fermenta_preparacion.json).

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
- **Canal explícito de evaluación futura:** un ejecutor separado podrá pasar exclusivamente estos sobres declarados a la inferencia nativa congelada. Deberá asociar campaña e integración en metadatos externos al sobre, segregados por aplicación; no añadir campos al contrato ni transmitir cookies/snapshots. No se ha ejecutado esa inferencia ni se ha implementado aquí una ingesta nueva para bodies.

El validador usa solo `parse_http_json` y los límites vigentes; no carga el bundle. **12/12 sobres válidos, 0 inferencias**. La inspección estática con `inspect_observation` del colector dio **0/12 elegibles**: seis exclusiones por path y seis por body no capturado. No se enviaron estos casos al receptor. No se cambia la allowlist ni se intenta hacerlos elegibles artificialmente.

## 5. Identidad exclusiva preparada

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

## 7. Pendientes y dictamen

- **OE6.02 sigue abierto:** faltan evidencias integradas de indisponibilidad, saturación, continuidad y latencia comparativa, además de fidelidad de representación. Esta preparación no cierra esos criterios.
- El perfil actual no cubre las rutas ni cuerpos de Fermenta: 0/12 fixtures elegibles. Antes de E5 se debe resolver metodológicamente qué se observará y autorizar por separado cualquier cambio necesario; aquí se mantiene la captura intacta.
- Falta preparar y acreditar la topología QA empresarial equivalente, acceso interactivo si se requiere, fixtures completos por campaña y controles de red. La modalidad entre hosts requeriría transporte seguro; esta actividad no habilita recepción remota.
- El ejecutor de evaluación explícita con asociación persistente por aplicación/campaña aún debe acordarse; el colector actual no ingiere bodies y los resultados del Laboratorio no sustituyen la segregación observacional.
- La muestra de 12 proyecciones es preparatoria, no evidencia de rendimiento ni de exactitud sobre transacciones Livewire reales. No hay tráfico real ni experimento E3–E5.

**Dictamen:** versión y autorización fijadas; QA headless aislado con baseline ficticia/restauración acreditada, flujos seleccionados verificados, entradas declaradas y una identidad exclusiva inactiva preparados. **Preparación parcial y reproducible; no listo para el experimento definitivo E3–E5** hasta resolver los pendientes técnicos y metodológicos anteriores. No se incorporó Inmobiliaria ni se modificó la lógica empresarial de Fermenta.
