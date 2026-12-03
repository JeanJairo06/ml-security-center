# MVP.08 · Informe consolidado del módulo Modelo

**Dictamen: MVP.08 completada.** La aplicación ahora tiene una ficha técnica/predictiva de solo lectura para F03 v1.2, separada del Dashboard, integrada en la navegación existente y basada en la misma fuente versionada. La integración fue validada con Docker y una solicitud sintética ordinaria al motor real. [Regresión y cierre](mvp08-04.md) · [Plan maestro](mvp08-01.md)

## Fases y commits

| Fase | Resultado | Commit |
| --- | --- | --- |
| [08.01 · Diseño y planificación](mvp08-01.md) | Arquitectura conceptual, catálogo, simplificación de Inicio y plan de fases. | `92a3f03` |
| [08.02 · Ficha del modelo](mvp08-02.md) | GET `/modelo` (`model.index`), datos compartidos, detalle técnico/predictivo de solo lectura. | `5b491f9` |
| [08.03 · Navegación e Inicio](mvp08-03.md) | Modelo en el sidebar, enlace contextual y cuatro tarjetas FI07 sin tablas predictivas detalladas en Inicio. | `c464978` |
| 08.04 · Regresión y cierre | Pruebas integrales, una ficha técnica en Modelo, verificación Docker/F03 y evidencias finales. | Commit de cierre que contiene este informe |

## Arquitectura y evidencia

- **Datos históricos:** `DashboardData::load()` lee y valida solo `web/resources/data/dashboard-v1.json`. Inicio y Modelo comparten servicio y bloques; no duplican archivos ni consultan fuentes externas.
- **Inicio:** resumen FI07 en cuatro tarjetas, disponibilidad actual, accesos y resultados computacionales históricos FI06/MVP.05.04.
- **Modelo:** metadatos permitidos de F03, arquitectura conceptual, entrenamiento DS04, métricas por clase, IC95, matriz 3 × 5, procedencia y límites. Independiente del motor.
- **Laboratorio:** solicitud capturada mediante el contrato vigente hacia `InferenceService`; disponibilidad consulta `/ready` a través de la ruta web existente. El motor sigue fuera de la ruta de datos del Dashboard.
- **Integridad:** F03 v1.2 y su manifiesto, el snapshot y el paquete MVP.05.04 mantienen las huellas registradas en [08.04](mvp08-04.md). No cambiaron FastAPI, datasets, modelo, contratos ni benchmarks.
- **Operación local:** servicios Compose web/inference sanos; `/up`, `/ready`, páginas Modelo y Laboratorio disponibles. Una solicitud `GET /productos` fue clasificada como Benigno por F03 v1.2 y los tiempos presentados coincidieron con la respuesta real. Fue prueba funcional puntual, no benchmark.

## Matriz de cumplimiento

| Área | Dictamen | Evidencia de cierre |
| --- | --- | --- |
| Sistema de diseño MVP.06 | Aprobado | Layout, sidebar, tokens y primitivas Blade reutilizados; sin dependencias nuevas. |
| Datos/ciencia | Aprobado | Comparación DOM–snapshot de 15 celdas, marginales, métricas por clase e IC95 y 12 métricas globales e IC95. FI07 identificado como validación interna; pendiente de cotejo visible. |
| Navegación | Aprobado | Inicio → Modelo → Laboratorio, estado activo/ARIA, enlace desde Inicio, teclado y drawer. |
| Simplificación | Aprobado | Inicio mantiene cuatro tarjetas y benchmark FI06/MVP.05.04; detalle predictivo en una única ficha Modelo. |
| Integración | Aprobado | Docker saludable y clasificación sintética real HTTP 200 mediante el Laboratorio. Modelo no requiere disponibilidad para mostrar la ficha. |
| Responsive/accesibilidad | Aprobado | Cinco anchos, reflujo equivalente al 200 %, Escape, foco restaurado, enlace por Enter y consola sin errores. |
| Pruebas/compilación | Aprobado | 21 pruebas / 456 aserciones, Pint y Vite. Aviso opcional de `fontaine` documentado. |
| Cuidado del alcance | Aprobado | Sin experimentos ni benchmarks repetidos; sin cambios en inferencia, datos, contratos o resultados oficiales. Fermenta en lectura. |

## Reconciliación de pruebas y decisiones

El informe de la fase 08.03 se corrigió: **452** era el conteo de una ejecución anterior, y **455** el resultado final comunicado tras agregar tres aserciones sobre las tarjetas FI07. MVP.08.04 añadió una aserción que detecta la ficha técnica duplicada. La suite completa actual reporta **21 pruebas y 456 aserciones**. La pasada visual encontró el segundo panel, lo eliminó y verificó un único encabezado de ficha en Modelo.

La reproducción, rollback, capturas, SHA-256, estado Docker, tiempos observados y límites se detallan en [MVP.08.04](mvp08-04.md). Las evidencias son reutilizables para redactar OE6 como trazabilidad de implementación e integración local, no como nueva evidencia de rendimiento o generalización predictiva.
