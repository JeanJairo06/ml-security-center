# Fase 2A · Protocolo interno de tratamientos del desbalanceo

**Estado** · Diseño preparado. Se registra el cierre documental de las fases 1, 1B y 1C. La ampliación externa de OE2 sigue como línea paralela pendiente de disponibilidad y elegibilidad. Este protocolo usa exclusivamente DS03 para desarrollo. Cualquier ejecución requiere autorización expresa. [Plan maestro](Plan_Maestro_Mejora_F03_v1_2.md) · [Fase 1C](OE2_Fase_1C_Consolidacion_y_Factibilidad.md)

## Pregunta e hipótesis

¿La ponderación por clase reduce la proporción de SQLi y XSS clasificados como benignos en los pliegues internos de DS03, manteniendo las falsas alarmas y el recall por clase dentro de márgenes predefinidos? Como contraste secundario, ¿qué cambia al retener los registros que descarta el submuestreo histórico?

- **H0 principal, para cada ponderación.** La reducción de omisión estricta respecto del train completo uniforme es menor o igual a cero. **H1:** es mayor que cero. La decisión también exige magnitud práctica y cumplimiento de guardas.
- **Hipótesis secundaria.** El train completo recupera diversidad de benignos y SQLi. Su efecto predictivo puede diferir por clase. El contraste estima el efecto conjunto de cambiar los registros de ajuste y el vocabulario aprendido.
- FI04 ya mostró compensaciones internas entre recall SQLi, recall XSS y falsas alarmas. P1 acreditó que DS04 retuvo todos los XSS y el 62,71 % de las familias de ruta SQLi. Los resultados históricos predisponen la pregunta y quedan como contexto. [Fase 1B](OE2_Fase_1B_Ampliacion_y_Representacion.md) · [P1](P1_Diagnostico_F03_v1_2.md)

## Tratamientos y variables controladas

| Tratamiento | Datos del train del pliegue | Ponderación | Comparación |
|---|---|---|---|
| T0 · Control histórico de submuestreo | Selección 40/40/20 según la regla histórica, aplicada dentro de cada train de DS03. Conservar sus XSS, usar cuotas por procedencia y desempate determinista documentado. | Uniforme | T1 − T0, contraste secundario descriptivo. |
| T1 · Train completo | Todos los registros de DS03 asignados al train del pliegue. | Uniforme | Referencia principal. |
| T2 · Ponderación moderada | Mismas filas que T1. | Peso bruto proporcional a la raíz de la frecuencia inversa de cada clase. | T2 − T1. |
| T3 · Ponderación inversa | Mismas filas que T1. | Peso bruto inversamente proporcional a la frecuencia de cada clase. | T3 − T1. |

Para T2 y T3, usar peso bruto `(N/(3*n_c))^alpha`, con alpha 0,5 o 1, respectivamente. Normalizar dividiendo entre la media de pesos por fila del train. Ajustar el coste mediante `class_weight` y registrar el diccionario efectivo. Verificar la preservación de cuotas y estratos de T0 con la regla histórica y sus convenciones de redondeo antes de la ejecución. El ID de selección histórica de DS04 no se reutiliza como subconjunto fijo de T0. [LinearSVC](https://scikit-learn.org/stable/modules/generated/sklearn.svm.LinearSVC.html)

Constantes en las cuatro condiciones: contrato y orden de clases, registros evaluados por pliegue, R0-D y el perfil M02 de F03 (C=1, L2, squared hinge, dual auto, 10.000 iteraciones y semilla 20261201), versiones y reglas de decisión por margen. No se ajustan hiperparámetros ni umbrales. T1–T3 comparten los mismos bloques transformados, vocabulario e IDF de cada train. T0 ajusta su propio vocabulario dentro de su subconjunto. Las diferencias de disposición de atributos se registran por huella.

## Validación agrupada y factibilidad

Reutilizar los cinco pliegues históricos de desarrollo de `src/dataset.py`, con asignación determinista por componente fuerte de P4 y semilla `OE3-F04-v1.0|20261201`. Cada componente queda completo en un solo pliegue de evaluación. Cada fila se predice una vez por condición fuera del ajuste. Se usa un único nivel de validación porque las cuatro condiciones están fijadas de antemano. La selección posterior de una condición consume la evidencia interna y requiere evaluación independiente para una afirmación confirmatoria.

FI05 archivó entre **25.233 y 25.501** filas de evaluación por pliegue y, por clase, **8.117–8.553 B**, **13.930–14.376 S** y **2.893–3.084 X**. Los XSS abarcan **2.873–3.065 componentes** por pliegue. Esto acredita soporte histórico para la geometría propuesta, sin certificar diversidad de captura. Antes de cualquier ajuste, verificar rol train, cobertura única, cero cruce de componentes, soporte triclase en train y evaluación, factibilidad de cuotas T0 y concordancia de las huellas de las filas de evaluación contra FI05. Ante discrepancias, detener y documentar la causa antes de fijar el reparto. El mapa se usa solo para DS03. DS05, DS06 y P01–P06 quedan fuera de este protocolo.

## Métricas, inferencia y decisión preespecificada

| Criterio | Regla propuesta de aceptación interna |
|---|---|
| Omisión estricta, primaria | Número de SQLi o XSS predichos benign, dividido por el total de SQLi y XSS. Exigir reducción puntual de al menos **0,25 pp** y límite inferior simultáneo superior a cero. |
| Falsas alarmas | Benign predicho SQLi o XSS sobre todos los benign. Límite superior del aumento **≤0,50 pp**. |
| Recall SQLi y XSS | Cada recall usa como denominador todos los registros de su clase. Límite inferior de cada cambio **≥−1,00 pp**. |
| Controles descriptivos y validez | Macro-F1, matriz completa, soporte por procedencia/captura, concordancia de IDs y cobertura del 100 %. Un fallo de convergencia, cobertura o integridad invalida la comparación afectada hasta diagnóstico. |

Estimar diferencias en puntos porcentuales con predicciones agrupadas fuera de pliegue. Usar bootstrap pareado de componentes fuertes estratificado por pliegue, con **20.000 réplicas** y semilla propuesta **20261202**. Agregar la matriz por componente y condición, remuestrear el componente entero con los mismos índices en todas las condiciones y recalcular cocientes por réplica. Emplear cuantiles unilaterales Bonferroni con alfa **0,05/8** para las cuatro afirmaciones por cada uno de los dos contrastes primarios. Registrar réplicas sin denominador y declarar inconclusa la métrica si no se puede estimar su intervalo. La incertidumbre es condicional al conjunto de predicciones, los pliegues fijados y las dependencias fuertes registradas. El bootstrap no reproduce la variación del reentrenamiento ni la incertidumbre entre aplicaciones inéditas.

Si ambas ponderaciones superan las guardas, priorizar la mayor reducción puntual de omisión estricta y usar T2 en empate exacto. Si una condición rebasa una guarda con evidencia clara, registrar incumplimiento. Si mejora o guardas quedan imprecisas, declarar inconcluso el contraste. Si ninguna supera todo, mantener T1 como comparador de trabajo, sin promoción. T1−T0 y los estratos son descriptivos. Conservar los márgenes como propuestas de diseño hasta su ratificación previa a la ejecución. Evaluar sensibilidad de precisión con discordancias y tamaños de grupo plausibles antes de la ejecución autorizada. Una mejora interna no sustituye la comparación pareada externa de OE5 ni autoriza cambiar F03.

## Presupuesto y reutilización

- **20 ajustes** de estimador y **10 ajustes** de vectorizador con ejecución secuencial. Dos representaciones ajustadas por pliegue, una en T0 y otra compartida por T1–T3. Un trabajador y un hilo como punto de partida.
- FI05-M02-R0-D-C1 balanceado registró **5,98–12,87 s** por condición/pliegue y **48,75–49,10 MB** de CSR de train. FI04 R0-D con train completo reportó **81,4 MB de media** para la matriz de ajuste. El CSR de evaluación balanceada fue de **19,5–20,7 MB**. Esas cantidades excluyen objetos Python, copias del solver y la agregación estadística.
- **Reserva inicial de planificación** · 30 minutos de cómputo secuencial, 4 GiB de RAM disponible y 1 GiB de espacio libre para salidas, con matrices transitorias y sin duplicar DS03. Son estimaciones conservadoras, no mediciones. Registrar tiempo, pico residente y uso de disco desde el primer pliegue autorizado, y recalcular el presupuesto antes de ampliar concurrencia.
- Reutilizar `src/dataset.py`, el vectorizador de `src/representation.py`, la construcción de M02 en `src/estimator.py` y la lógica de ciclo por pliegue y trazabilidad de `run_tuning.py` / `src/training.py`. El camino histórico espera un subconjunto balanceado preconstruido y M02 fija `class_weight=None`. La ejecución posterior requerirá una adaptación experimental acotada para selección dentro de cada pliegue, pesos, predicciones pareadas y reporte. La ruta de entrenamiento final y el prototipo quedan fuera del diseño de ejecución.

## Secuencia para una ejecución posterior

1. Registrar autorización y versión del protocolo. Fijar hash de DS03, mapa P4, código y dependencias, semillas, reglas, pesos y márgenes. El SHA-256 de DS03 archivado es `e12a7c2a4f0a1a049a831c42e8696267695226958f88f95710ab48dac7e977f3`. El mapa es `955c1298ae956cd028e86dbc2701894f7d4ffa3d642efcd35c68c63c997032d9`.
2. Verificar las condiciones previas sobre DS03 y el mapa. Emitir manifiesto de asignación con soporte por clase, grupo y pliegue y comprobar identidad de filas evaluadas entre condiciones.
3. Ejecutar pliegues en directorio experimental independiente. Persistir por pliegue configuración, huellas de IDs y layout, etiquetas y predicciones por ID controlado, tiempos, memoria y estado. Reanudar únicamente con el mismo manifiesto y salidas íntegras.
4. Consolidar matrices, diferencias, intervalos y dictamen aplicando la regla registrada. Mantener congelados F03 v1.2 y los datasets. La fase 3 queda pendiente de autorización expresa.

