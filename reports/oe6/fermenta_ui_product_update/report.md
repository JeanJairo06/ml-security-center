# OE6.02 — Actualización instrumentada de precio en Fermenta QA

Se guardó una sola vez el precio de venta de Azúcar Rubia 1kg (PSP-0018), de S/ 5,00 a S/ 5,10. Fermenta cerró el formulario y mostró el valor nuevo en el listado. Una recarga posterior volvió a mostrar S/ 5,10. El precio de compra observado permaneció en S/ 3,50. Durante la ventana se registraron seis Fetch/XHR y seis observaciones centrales. El monitor registró una predicción benigna con representación parcial y cinco exclusiones.

## Procedimiento ejecutado

1. Se abrieron Fermenta QA y ML Security Center en el navegador integrado. El investigador se autenticó en Fermenta. Se usó el panel específico de Fermenta QA Interactiva con F03 v1.2 y el periodo «Últimos 7 días».
2. Se navegó al listado de compra y venta. La navegación preparatoria incluyó el listado de panadería y terminó antes de la línea base. Se observaron 89 solicitudes en lecturas consecutivas, con cero pendientes.
3. Se inició la medición antes de abrir las opciones de la fila. Se abrió «Editar», se cambió solo «Precio de venta» y se pulsó «Guardar cambios» una vez. Se cerró la ventana de medición cuando el listado mostró el valor nuevo.
4. El panel central avanzó por refresco automático, de 04:14:02 a 04:14:44 UTC, y mostró el estado final con cero pendientes. Luego se recargó el listado de Fermenta para verificar persistencia. Esta recarga quedó fuera de la ventana y del corte central informado.

| Hito | UTC, 15 dic 2026 | Lima, 14 dic 2026 |
|---|---|---|
| Inicio, antes de abrir las opciones | 04:14:03.878 | 23:14:03.878 |
| Clic en Guardar cambios | 04:14:29.092 | 23:14:29.092 |
| Fin, precio nuevo visible | 04:14:33.391 | 23:14:33.391 |
| Persistencia tras recarga | 04:15:09.762 | 23:15:09.762 |

La ventana duró 29,513 s e incluye las interacciones y la captura del formulario. Desde el clic de guardado hasta la comprobación visual transcurrieron 4,299 s, incluidos los tiempos de observación.

## Actividad agregada del navegador

| Indicador | Valor |
|---|---:|
| Fetch/XHR | 6 |
| Método POST | 6 |
| HTTP 200 | 6 |
| Errores HTTP | 0 |
| Fallos de transporte | 0 |
| Latencia mínima | 100,272 ms |
| Latencia media | 158,783 ms |
| Latencia mediana | 136,975 ms |
| Latencia máxima | 240,463 ms |

La medición usa los tiempos de inicio y fin de carga de DevTools Protocol. Se conservaron únicamente agregados. No se inspeccionaron cuerpos, cabeceras ni credenciales, ni se exportó un HAR.

## Monitorización central

| Contador | Antes | Después | Delta |
|---|---:|---:|---:|
| Observadas | 89 | 95 | +6 |
| Clasificaciones satisfactorias | 34 | 35 | +1 |
| Predicciones benign | 34 | 35 | +1 |
| Predicciones SQLi | 0 | 0 | 0 |
| Predicciones XSS | 0 | 0 | 0 |
| Representación complete | 12 | 12 | 0 |
| Representación partial | 3 | 4 | +1 |
| Representación non_classifiable | 55 | 60 | +5 |
| Representación unknown | 19 | 19 | 0 |
| Exclusiones | 55 | 60 | +5 |
| `unsupported_livewire_component` | 17 | 22 | +5 |
| `query_key_excluded` | 1 | 1 | 0 |
| `unsupported_path` | 26 | 26 | 0 |
| `unsupported_route_or_method` | 11 | 11 | 0 |
| Fallidas | 0 | 0 | 0 |
| Pendientes | 0 | 0 | 0 |

| Métrica en ms | Muestras antes → después | Media antes → después | Delta de la media | Mín. / máx. en ambos cortes | Muestra nueva |
|---|---:|---:|---:|---:|---:|
| Inferencia F03 | 34 → 35 | 9,6161 → 9,4988 | −0,1173 | 1,5114 / 32,8484 | 5,5102 |
| Espera en cola | 34 → 35 | 22,9337 → 22,8097 | −0,1240 | 15,5870 / 40,4800 | 18,5950 |
| Procesamiento informado por F03 | 34 → 35 | 10,1274 → 10,0009 | −0,1265 | 1,5775 / 34,9042 | No visible por registro |
| Tiempo del worker | 34 → 35 | 59,2960 → 58,8494 | −0,4466 | 25,8276 / 105,1820 | 43,6668 |
| Demora de observación | 34 → 35 | 81,7950 → 81,2344 | −0,5606 | 49,6550 / 144,2650 | ≈62,1740, estimada |

Las medias y los extremos corresponden al periodo de siete días. Las tres latencias directas de la muestra nueva provienen de la fila completada a las 04:14:29.811553 UTC. La demora estimada usa la diferencia de sumas aproximadas, 35 × 81,2344 − 34 × 81,7950. Depende del redondeo y de que la muestra nueva sea el único cambio en el conjunto de latencias.

## Conciliación e incidencias

- Diferencia navegador–monitor igual a cero en el agregado. El 16,67 % de las seis observaciones se clasificó y el 83,33 % se excluyó. La suma de ambos incrementos coincide con las seis observaciones nuevas. El historial contiene seis registros en la ventana, con la misma distribución.
- La prueba manual de referencia reportó los mismos incrementos de observación, clasificación, exclusión y representación parcial, además de seis HTTP 200. Los valores absolutos son de cortes distintos.
- Los contadores independientes del adaptador local no se obtuvieron. La conciliación abarca el navegador y la persistencia central. La coincidencia temporal y cuantitativa no permite atribuir una predicción a una solicitud concreta.
- No se observó un mensaje de éxito antes de que desapareciera el formulario. La confirmación funcional procede del valor actualizado y de su persistencia tras recarga.
- La captura previa conserva motivos de exclusión, predicciones y estados. Los totales iniciales completos quedaron registrados en la lectura del panel que acompaña a `results.json`. El resumen del navegador es una visualización derivada de agregados, sin captura de la lista de solicitudes.
- Los commits indicados por el investigador, Fermenta `e5f6f41` y ML Security Center `c66637e`, coinciden con los HEAD verificados en los repositorios WSL. El commit del despliegue observado queda sin verificar.

## Evidencia

1. [Panel antes](evidence/01-dashboard-antes.jpg)
2. [Precio en el formulario](evidence/02-formulario-precio.jpg)
3. [Confirmación por valor en el listado](evidence/03-confirmacion-en-listado.jpg)
4. [Resumen visual de actividad Fetch/XHR](evidence/04-actividad-agregada.svg)
5. [Panel después](evidence/05-dashboard-despues.jpg)
6. [Seis registros nuevos en el historial minimizado](evidence/06-historial-nuevo.jpg)
7. [Persistencia después de recargar](evidence/07-persistencia-tras-recarga.jpg)
