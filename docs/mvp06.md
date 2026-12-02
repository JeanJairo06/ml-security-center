# MVP.06 · Informe consolidado del sistema visual

**Cierre aprobado el 2 de diciembre de 2026.** Inicio y Laboratorio integran el sistema visual inspirado en Fermenta. La prueba operativa local acreditó el recorrido Laravel–FastAPI con F03 v1.2 real. [Regresión integral y procedimiento](mvp06-06.md)

## Trazabilidad de las fases

| Fase | Resultado y decisión | Commit |
| --- | --- | --- |
| [06.01 · Auditoría](mvp06-01.md) | Inventario, mapa de dependencias y estrategia de adaptación a Laravel 13, Livewire 4, Tailwind 4 y Vite 8. | `19b45e8` |
| [06.02 · Tema](mvp06-02.md) | Paleta petróleo y cian, DaisyUI 5.7.16, Instrument Sans, sprite Lucide licenciado y guías Boost. | `3c214fa`, `290e1e9` |
| [06.03 · Navegación](mvp06-03.md) | Layout Blade, sidebar 5/16 rem, persistencia del anclaje y drawer móvil accesible. | `f90da72` |
| [06.04 · Componentes](mvp06-04.md) | Nueve primitivas Blade verificadas con una muestra temporal. | `cf55ef5` |
| [06.05 · Integración](mvp06-05.md) | Inicio y Laboratorio con tema y primitivas. Consolidación de la consulta de disponibilidad. | `7a49c93` |
| [06.06 · Cierre](mvp06-06.md) | Regresión integral, prueba real, capturas definitivas y procedimiento de reversión. | Commit de cierre que contiene este informe |

## Matriz consolidada de cumplimiento

| Criterio | Dictamen | Evidencia |
| --- | --- | --- |
| Suite, Pint y build | Aprobado | Regresión final: 12 pruebas, 35 aserciones, Pint y Vite 8.4.0. |
| Fidelidad visual y consistencia | Aprobado | Auditoría y capturas de layout, primitivas y pantallas finales. Se conservan la geometría del rail, la navegación y la densidad de los patrones aplicados. |
| Responsive y reflujo | Aprobado | 320, 375, 767, 768 y 1440 px. Reflujo equivalente al 200 % verificado en 06.05 por emulación de ancho CSS. Cinco anchos revalidados en el Laboratorio con resultado real. |
| Teclado, foco, contraste y movimiento reducido | Aprobado | Matrices Chromium de 06.03–06.05 y verificación móvil de Escape y retorno de foco en 06.06. Los contrastes comprobados se registran en los cierres de fase. |
| Disponibilidad sin redundancia | Aprobado | En 06.05 se midió la corrección. En 06.06 se confirmó con Docker: una consulta inicial, cero al editar y una manual. |
| Doble envío, envío obsoleto y error | Aprobado con respuestas controladas | Las pruebas de 06.05 cubren bloqueo durante carga, descarte al editar o reiniciar y error de servicio; se reutilizan porque las vistas desplegadas coinciden con esa revisión. |
| Coherencia resultado y tiempos | Aprobado con motor real | HTTP 200; JSON y DOM concordantes para `benign`, F03 v1.2 y los tres tiempos de servicio. El cuarto tiempo se leyó de la medición local del navegador. |
| Integridad de F03 y evidencias anteriores | Aprobado | SHA-256 local y montado de F03 y checksum del paquete consolidado MVP.05.04. Ninguna modificación del protocolo ni de los resultados oficiales de OE5. |
| Operación local y capturas definitivas | Aprobado | Compose mostró web e inferencia sanos. Las capturas 06.06 corresponden al entorno real; los casos negativos de 06.05 llevan un rótulo de prueba controlada. |

## Límites del cierre

La prueba real acredita un recorrido sintético ordinario en el entorno local. Los escenarios de fallo y latencia usan respuestas controladas. La revisión de accesibilidad cubre los estados y navegadores documentados. Se mantiene el aviso previo sobre la optimización opcional de fallbacks de Instrument Sans. Los resultados históricos de concurrencia siguen en [MVP.05.04](mvp05-04.md).
