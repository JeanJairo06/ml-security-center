# Fase 3A · Resultados internos de desbalanceo en DS03

**Dictamen.** T2 y T3 no alcanzaron el criterio principal. Se conserva T1 como comparador interno. Las dos ponderaciones redujeron las falsas alarmas y mantuvieron las guardas de recall, pero aumentaron ligeramente la omisión estricta en su estimación puntual. F03 v1.2 conserva su huella original. [Protocolo ratificado](OE2_Fase_2A_Protocolo_Desbalanceo_DS03.md)

## Ejecución y matriz agregada

Cinco pliegues agrupados por componente fuerte, 126.969 observaciones fuera de pliegue en cada condición, 100 % de cobertura. La corrida consolidada completó 20 ajustes del estimador y 10 del vectorizador con un solo trabajador y un hilo. T0 es un control de submuestreo con pesos uniformes aplicado dentro del train de cada pliegue. F03 v1.2 es un artefacto histórico distinto. La autorización y la ratificación previa constan en el plan maestro.

| Condición | Omisiones / 85.183 | Omisión % | Falsas alarmas / 41.786 | Falsas alarmas % | Recall SQLi % | Recall XSS % | Macro-F1 % |
|---|---:|---:|---:|---:|---:|---:|---:|
| T0 | 263 | 0,3087 | 80 | 0,1915 | 99,6416 | 99,7914 | 99,7240 |
| T1 | 217 | 0,2547 | 106 | 0,2537 | 99,7199 | 99,7578 | 99,7429 |
| T2 | 223 | 0,2618 | 98 | 0,2345 | 99,7056 | 99,7712 | 99,7423 |
| T3 | 229 | 0,2688 | 96 | 0,2297 | 99,6957 | 99,7779 | 99,7398 |

Filas reales y columnas predichas en orden benign, SQLi, XSS.

| Condición | Matriz de confusión |
|---|---|
| T0 | `[[41706,73,7],[235,70070,17],[28,3,14830]]` |
| T1 | `[[41680,101,5],[188,70125,9],[29,7,14825]]` |
| T2 | `[[41688,93,5],[195,70115,12],[28,6,14827]]` |
| T3 | `[[41690,90,6],[202,70108,12],[27,6,14828]]` |

T1 frente a T0 redujo 46 omisiones (0,0540 pp) y aumentó 26 falsas alarmas (0,0622 pp). El contraste es descriptivo y combina el cambio de filas de ajuste y del vocabulario aprendido.

## Contrastes pareados y regla de decisión

Se consolidaron 20.000 réplicas pareadas por componente fuerte, estratificadas por pliegue, con semilla 20261202. Los límites son unilaterales con Bonferroni de 0,05/8. Para omisión, una reducción positiva favorece la ponderación. Las demás diferencias son tratamiento menos T1.

| Contraste | Reducción de omisión, estimación / límite inferior (pp) | Aumento de falsas alarmas, estimación / límite superior (pp) | Cambio recall SQLi, estimación / límite inferior (pp) | Cambio recall XSS, estimación / límite inferior (pp) | Decisión |
|---|---:|---:|---:|---:|---|
| T2 frente a T1 | -0,0070 / -0,0211 | -0,0191 / -0,0024 | -0,0142 / -0,0321 | 0,0135 / 0,0000 | No alcanza la mejora principal |
| T3 frente a T1 | -0,0141 / -0,0309 | -0,0239 / -0,0024 | -0,0242 / -0,0449 | 0,0202 / 0,0000 | No alcanza la mejora principal |

Ninguna condición alcanza la reducción puntual mínima de 0,25 pp ni un límite inferior superior a cero. Los estratos por procedencia son descriptivos. En la captura dominante de Figshare, las cuatro condiciones clasificaron correctamente los 13.851 XSS. WAMM aporta 168 XSS y ModSec 842. La concentración de capturas y las etiquetas heredadas acotan la conclusión al desarrollo de P4. Los intervalos se condicionan a las predicciones y los pliegues fijados. No acreditan generalización externa ni explican causalmente los errores de P01–P06.

## Integridad, recursos e incidencias

- La ventana entre el guardado del manifiesto y el último pliegue duró **110,8 s**. La consolidación recuperada tomó **6,0 s**. RAM física disponible antes de los pliegues entre **4,24 y 4,45 GiB**. Las evidencias ocupan aproximadamente **15,7 MiB**.
- El primer intento ajustó T0 del primer pliegue y falló al leer la tupla que devuelve el estimador. Se corrigió la llamada y se conservó el manifiesto del intento. Después, un error en el tipo de identificador de proceso de la consulta de memoria impidió escribir el resumen inicial. Se recuperaron los cinco pliegues validados y se consolidó con la llamada corregida, sin nuevos ajustes. El pico residente de **315,8 MiB** corresponde solo al proceso de consolidación recuperada. El pico exacto del proceso de ajuste quedó sin registrar.
- La sensibilidad de precisión previa con discordancias plausibles prevista en el protocolo no se documentó antes de ajustar. Los intervalos se interpretan según el diseño ratificado y esta omisión queda registrada como limitación.
- Se validaron las cinco huellas de pliegue, los IDs de evaluación de FI05, su cobertura única, las cuatro matrices reconstruidas y la huella del modelo F03. Los registros de DS05 y DS06 quedaron fuera de la ejecución.
- Manifiesto SHA-256 `6e203aa10d3f3a2c019c4a694c8f0e997eeee6f10e6e3004bc66a462edbe35c4`. Resumen SHA-256 `d315c71b302198692730f220a748e4c66a4742e639cae347fca3a18569c263aa`. Modelo congelado SHA-256 `9cd217efc969c059f326d03634ab52432f7fe7ce81aff419115e018983ff243f`.

[Manifiesto](../reports/fase3a/manifest.json) · [Resumen JSON y estratos](../reports/fase3a/summary.json) · [Ejecutor](../reports/fase3a/run_fase3a.py) · [Plan maestro](Plan_Maestro_Mejora_F03_v1_2.md)

