# Fase 3E — Cierre del diagnóstico y verificación operativa

**Dictamen operativo: no concluyente en el estado actual del entorno.** Se integran las evidencias disponibles de Fase 3A y 3B, los registros de integración y rendimiento MVP.05 y las comprobaciones locales realizadas el 2 de diciembre de 2026. No se encontraron informes independientes de las fases 3C y 3D en `docs/`; por ello no se atribuyen a esas fases resultados no presentes en el repositorio. La indisponibilidad de Docker impidió cerrar la verificación actual del prototipo.

## Consolidación de hipótesis, evidencia y decisiones

| Tema | Hipótesis o cuestión | Evidencia disponible | Límite y decisión |
|---|---|---|---|
| Tratamiento del desbalanceo | La ponderación podría reducir omisiones sin incumplir guardas. | En DS03, T2/T3 no alcanzaron el criterio principal preespecificado. T1 se conserva como comparador interno. | Evidencia limitada al desarrollo agrupado P4; no sustenta generalización externa ni cambio de modelo. F03 v1.2 sigue siendo la referencia operativa. |
| Trazabilidad del etiquetado | Los criterios de las fuentes pueden rastrearse documentalmente, aunque no haya verificación semántica independiente. | Fase 3B identifica reglas por registro/transacción y por escenario, coberturas agregadas y conflictos ya registrados. | La revisión semántica independiente acreditada es 0 %. Quedan pendientes los dictámenes académicos del instrumento de nueve fichas y el desglose acreditado de conflictos. |
| Integración histórica | El prototipo y el servicio han completado recorridos de integración y carga en una ejecución previa. | `docs/mvp05-04.md` informa PASS en C01: 40/40 ventanas, 326.960 solicitudes y cero errores. Registra además métricas E1/E2 y condiciones del entorno. | Es evidencia histórica de esa configuración y sesión; no prueba disponibilidad actual ni sustituye validación predictiva externa. No se repitió el benchmark. |
| Fases 3C y 3D | Deben existir resultados previos para consolidar. | No se localizaron informes separados con esos nombres en el directorio `docs/`. Hay evidencia operativa MVP.05 y un informe histórico de integración/rendimiento. | La asignación de esos artefactos a 3C o 3D no está acreditada. Registrar como brecha documental; no inferir resultados. |

## Verificaciones operativas de esta revisión

| Control | Resultado | Evidencia/observación |
|---|---|---|
| Integridad del bundle F03 | **PASS** | SHA-256 del manifiesto `cb5cec214286628ea0323acba2f8cda0d34c93a77a52f968af12120e1b0afa20`; SHA-256 del modelo `9cd217efc969c059f326d03634ab52432f7fe7ce81aff419115e018983ff243f`. Coinciden con `inference/app/config.py`, el manifiesto y el registro histórico C02. |
| Configuración Compose | **PASS** | `docker compose config --quiet` finalizó correctamente. |
| Disponibilidad actual de Docker | **BLOCKED** | `docker compose ps` no pudo conectarse a `dockerDesktopLinuxEngine` (pipe npipe ausente). |
| Salud actual de servicios | **NO VERIFICABLE** | Las consultas GET locales a `/up`, `/ready` y `/laboratorio/estado` agotaron tiempo o fueron rechazadas porque los servicios no estaban disponibles. No se envió POST de clasificación al no haber un servicio operativo que pudiera recibirlo. |
| Pruebas unitarias/integración | **NO EJECUTADAS** | `wsl.exe` respondió `Wsl/E_ACCESSDENIED`; PHP y Composer no están disponibles en PowerShell. Python 3.13 de Windows no pudo importar el paquete `app` desde el proyecto en ruta UNC. La suite de inferencia además requiere que el servicio HTTP esté activo. No se instalaron dependencias ni se alteró la configuración. |
| Contrato HTTP y solicitud sintética benigna | **NO VERIFICADOS en vivo** | El contrato `oe4.http.v1`, rutas, validaciones y caso benigno están cubiertos por pruebas y código existentes; no se pudo confirmar el comportamiento de los procesos actuales por indisponibilidad de Docker. No se generó tráfico de clasificación adicional. |
| Rendimiento | **REUTILIZADO** | Se conserva el resultado histórico MVP.05; no se repitieron benchmarks. |

## Dictamen y límites

F03 v1.2 permanece congelado y es la única referencia operativa. T1 permanece como comparador experimental interno de DS03; no es una versión promovida. Los resultados de 3A conciernen al desarrollo P4 y los de 3B a calidad documental. Ninguno demuestra desempeño en aplicaciones, fuentes o capturas externas. El PASS histórico de rendimiento caracteriza una sesión y entorno previos, no la disponibilidad presente.

La verificación operativa actual queda **pendiente**, no aprobada ni fallida: integridad de artefactos y sintaxis Compose pasaron, pero la ejecución de pruebas, salud de servicios, contrato en vivo y solicitud sintética benigna fueron bloqueados por Docker/WSL y la falta de intérprete PHP/Composer accesible. Para cerrar esta parte basta reponer un entorno de ejecución autorizado y correr las comprobaciones unitarias, GET de salud, prueba de contrato y una solicitud sintética ordinaria benigna; no repetir el benchmark.

No se modificaron el modelo, datasets, etiquetas, particiones ni configuración predictiva. DS05 y DS06 no fueron accedidos. No se generaron solicitudes de ataque.

## Evidencias de referencia

- [Resultados internos de desbalanceo, Fase 3A](OE2_Fase_3A_Resultados_Desbalanceo_DS03.md)
- [Calidad documental del etiquetado, Fase 3B](OE2_Fase_3B_Calidad_Documental.md)
- [Evidencia previa de integración y rendimiento MVP.05](mvp05-04.md)
- Bundle verificado: `inference/models/F03/manifest.json` y `inference/models/F03/model.joblib`.
