# ML Security Center — prototipo académico

Clasificador defensivo de solicitudes HTTP con **F03 v1.2** y una plataforma local de laboratorio/observación. El repositorio incluye Docker Compose, Laravel para la interfaz, FastAPI para inferencia y un colector/cola/worker experimentales. Es un prototipo de investigación; el Compose documentado es de **desarrollo/QA local**, no una receta de producción.

## Estado de investigación

- Modelo operativo: F03 / M02 / bundle 1.2, contrato `oe4.http.v1`, montado de solo lectura.
- OE5 FI07/DS05: resultados históricos de **validación interna P4**, frente a etiquetas históricas. No equivale a confirmación externa ni verificación semántica independiente; el lock de ejecución única sigue pendiente de cotejo.
- OE6.03: administración multiaplicación e integración local nominal acreditadas en los informes enlazados.
- Inmobiliaria: portabilidad funcional acotada y pasada benigna descriptiva; proyecciones incompletas, no generalización predictiva.
- E3/E4: campaña local completada; sobrecarga p95 emparejada descriptiva +1,8856 ms (+1,9606 %). La aceptación estadística de latencia es inconclusa.
- Aplicaciones: detalle local por integración con periodos, estados, predicciones, latencias e historial minimizado calculado a partir de SQLite.
- E5: no ejecutado. OE6.02: parcial y abierto. No está acreditada captura transparente integral, robustez de degradación extremo a extremo ni validación externa triclase.

La matriz y dictamen vigentes están en [Plan Maestro OE6](docs/Plan_Maestro_OE6.md), secciones 31–33. El [protocolo QA de Fermenta](docs/OE6_Fermenta_QA_Protocolo.md) conserva procedimientos, evidencia y limitaciones. El [diagnóstico operativo](Diagnostico_Operativo_ML_Security_Center.md) resume el estado técnico y científico del prototipo.

## Arquitectura implementada

```text
Laboratorio web (Laravel, loopback :8080) ──red interna──> FastAPI ──> F03 v1.2 (solo lectura)

Cliente QA (loopback :8081) ──> Nginx Gateway ──> fixture Nginx QA
                                  │
                                  └─ mirror de metadatos permitidos ─> Colector
                                                                        ├─ Redis acotado
                                                                        ├─ Worker ──> FastAPI
                                                                        └─ SQLite observacional
```

- `web`: interfaz académica, Dashboard histórico y Laboratorio explícito. El historial del Laboratorio es distinto de FI07 y de los resultados OE6.
- `inference`: FastAPI con artefacto F03 montado `:ro`; el puerto no se publica directamente en el host.
- `observation-gateway`, `qa-app`, `observation-collector`, `observation-worker`, `observation-redis`: fixture experimental local separada. El Gateway publica solo en loopback. Redis, colector y worker no publican puertos al host.
- El Gateway está en el camino crítico del fixture QA: su caída puede interrumpir el acceso a esa ruta. El worker e inferencia desacoplan el procesamiento de observación, pero esto no demuestra continuidad completa ante todos los fallos.
- La allowlist actual es estrecha: `GET`/`HEAD`, `/` y `/products` con parámetros enumerados. Body y WebSocket no se capturan. No representa de forma integral Livewire, POS, pedidos u otras aplicaciones.
- Los datos duraderos viven en volúmenes Docker separados: `classification-history`, `observation-history` y `observation-queue`. No usar `docker compose down -v` salvo que se haya decidido explícitamente borrar esos datos.

## Instalación y arranque local

### Requisitos

- Docker Engine/Desktop con Docker Compose plugin y recursos para construir los servicios.
- Acceso al registro de imágenes/paquetes durante la primera construcción, salvo que estén disponibles imágenes locales compatibles.
- Configuración local de Laravel en `web/.env`.
- Secretos locales no versionados requeridos por Compose: `OE6_ADMIN_API_TOKEN`, `OE6_ADMIN_PASSWORD_HASH` y `OE6_REDIS_PASSWORD`. Para activar una integración observacional se requieren además `OE6_INTEGRATION_ID` y `OE6_INTEGRATION_TOKEN` de una identidad autorizada. No pegar, registrar ni versionar sus valores.

No se incluye un `.env.example` raíz con credenciales. Preparar y custodiar los secretos según las instrucciones institucionales/locales; Compose valida que los valores obligatorios existan.

Desde la raíz del repositorio, con la configuración local preparada:

```bash
docker compose config --quiet
docker compose up -d --build
docker compose ps
```

Rutas locales:

- `http://127.0.0.1:8080`: interfaz Laravel; autenticación según la configuración local existente.
- `http://127.0.0.1:8081`: Gateway y fixture QA académica. El Gateway es un proxy con observación de metadatos habilitada por su configuración. Sin una identidad activa y configurada, los eventos se rechazan/no se admiten; levantar contenedores no equivale a autorizar captura.
- FastAPI, colector y Redis son internos de Docker; no se ofrecen como endpoints públicos del host.

Los pasos de arranque dependen de secretos y configuración local deliberadamente no incluidos; un `docker compose config --quiet` correcto verifica resolución, no validez académica de la autorización ni disponibilidad/seguridad de producción.

### Operación y cierre

Consultar salud y estado con `docker compose ps` y los healthchecks de Compose. Para detener los servicios sin borrar los volúmenes históricos:

```bash
docker compose down
```

Los volúmenes nombrados persisten. La política de retención, respaldo y recuperación operativa de dichos volúmenes debe administrarse localmente; no asumir que eliminar contenedores elimina o respalda sus datos.

### Pruebas de componentes del colector

La evidencia OE6.02 más reciente ejecutó 22 pruebas en un contenedor sin red, con código de observación montado en solo lectura y SQLite temporal. Para repetir únicamente esa suite de componentes, con la imagen local indicada en el informe:

```bash
docker run --rm --network none --read-only --tmpfs /tmp --entrypoint python \
  --mount "type=bind,src=$PWD/observation,dst=/evaluation,readonly" \
  ml-security-center-observation:dev \
  -m unittest discover -s /evaluation/tests -v
```

Estas pruebas incluyen dobles deterministas y no inician Redis ni F03. **No** son una campaña integrada de degradación ni repiten FI07, bancos benignos o E3/E4.

## Documentación y evidencia

- [Plan Maestro OE6 v1.17](docs/Plan_Maestro_OE6.md): matriz definitiva, resultados por separado, visualización y límites científicos.
- [Protocolo QA Fermenta v1.6](docs/OE6_Fermenta_QA_Protocolo.md): preparación, E3/E4, campaña y requisitos pendientes de E5.
- [OE6.02 robustez de componentes](reports/oe6/oe602_robustez_componentes.json): resultados deterministas, defectos corregidos y limitaciones.
- [Diagnóstico operativo consolidado](Diagnostico_Operativo_ML_Security_Center.md): FI07, recorrido local y límites operativos.

Los informes de `reports/` son evidencia histórica agregada. No editarlos para actualizar código, no reconstruir datasets y no presentar sus cifras fuera de sus denominadores y alcances declarados.
