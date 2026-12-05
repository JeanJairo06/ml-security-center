# D03 — Instrumento consolidado de revisión académica de etiquetas

**Versión del instrumento:** 1.0

**Fecha de preparación:** 5 de diciembre de 2026

**Corpus de referencia:** OE2-CAND-v0.1

**Documentos base:** OE2 Fase 3B, OE2 Fase 1, P1 y D02

**Estado:** preparado para revisión y firma del tesista y validación metodológica del asesor; ningún dictamen académico ha sido emitido.

## Propósito y límites

Este instrumento consolida las nueve fichas fuente × clase ya previstas en OE2 Fase 3B. Los campos de procedencia, unidad, regla documentada y soportes agregados se han precargado desde la documentación acreditada. El tesista conserva la responsabilidad por las decisiones de investigación; el asesor valida la metodología y registra sus observaciones. Ningún juicio experto está precargado.

El instrumento cubre una **revisión documental**. La precarga no valida semánticamente las etiquetas ni constituye una resolución de especialista. La propuesta de revisión semántica muestral de D02 se identifica como pendiente de aprobación y no se ejecuta aquí.

**Restricción de alcance cumplida:** este documento usa solo documentación y agregados. No se abrieron registros individuales, particiones congeladas, DS05 ni DS06; no se modificaron datos, etiquetas o modelos.

## Criterios ya aprobados en OE2 Fase 3B

Se consideran criterios existentes del instrumento OE2 —no propuestas nuevas— los siguientes:

1. Una ficha por combinación de fuente, clase y origen de etiqueta, inicialmente nueve fichas.
2. Registrar fuente/versión, clase homologada, unidad original, tipo de asignación, denominador y unidad.
3. Anclar las afirmaciones a documento/sección/tabla, criterio original, mapeo y política de conflictos.
4. Valorar la trazabilidad como **acreditada, parcial, indeterminada o no aplicable** y citar el soporte.
5. Distinguir la asignación por registro, transacción o escenario; especificar cobertura de validación independiente.
6. Separar conflictos de clase y de estado, y material en cuarentena del corpus admitido.
7. Reportar fichas revisadas sobre elegibles y soporte agregado cubierto por procedencia, con denominadores y unidades explícitos.
8. El asesor recibe documentos y agregados, no predicciones ni datos individuales. La revisión documental no se presenta como validación semántica por solicitud.

## Propuestas de D02 pendientes de aprobación académica

Los siguientes puntos no son criterios aprobados por OE2. El asesor registra la **validación metodológica**; el tesista registra la **decisión de investigación**. Ninguna casilla adjudica resultados por adelantado.

| Propuesta D02 | Validación metodológica del asesor | Decisión del tesista |
|---|---|---|
| Separar una Fase A documental de una Fase B semántica, con autorización independiente para esta última. | ☐ Viable ☐ Requiere ajuste ☐ No validado · Observaciones: __________________ | ☐ Adoptar ☐ Ajustar ☐ Diferir · Fundamento: __________________ |
| Si se autoriza fase semántica: dos especialistas clasifican independientemente; un tercer especialista adjudica discrepancias. Revisores sin participación en etiquetas, selección, entrenamiento o evaluación de F03. | ☐ Viable ☐ Requiere ajuste ☐ No validado · Observaciones: __________________ | ☐ Adoptar ☐ Ajustar ☐ Diferir · Fundamento: __________________ |
| Cegamiento frente a etiquetas heredadas y predicciones F03 durante primera clasificación; registrar confianza, fundamento, ambigüedad e insuficiencia de evidencia. | ☐ Viable ☐ Requiere ajuste ☐ No validado · Observaciones: __________________ | ☐ Adoptar ☐ Ajustar ☐ Diferir · Fundamento: __________________ |
| Para declarar respaldo por cruce: límite inferior unilateral simultáneo del 95 % de proporción confirmada ≥0,95, con corrección por nueve cruces y diseño real. | ☐ Viable ☐ Requiere ajuste ☐ No validado · Observaciones: __________________ | ☐ Adoptar ☐ Ajustar ☐ Diferir · Fundamento: __________________ |
| Punto de partida de tamaño: 102 unidades independientes por cruce solo permite alcanzar ese límite en el caso ideal de cero discrepancias; recalcular ante discrepancias, muestreo finito o conglomeración. | ☐ Viable ☐ Requiere ajuste ☐ No validado · Observaciones: __________________ | ☐ Adoptar ☐ Ajustar ☐ Diferir · Fundamento: __________________ |
| Para etiquetas por escenario, muestrear y reportar por escenario/captura; no tratar solicitudes de un mismo escenario como unidades independientes. | ☐ Viable ☐ Requiere ajuste ☐ No validado · Observaciones: __________________ | ☐ Adoptar ☐ Ajustar ☐ Diferir · Fundamento: __________________ |
| No cambiar etiquetas ni recalcular métricas como parte de esta revisión; cualquier cambio futuro requiere autorización y versión separadas. | ☐ Viable ☐ Requiere ajuste ☐ No validado · Observaciones: __________________ | ☐ Adoptar ☐ Ajustar ☐ Diferir · Fundamento: __________________ |

La viabilidad semántica depende también de permiso del custodio, autorización institucional, disponibilidad de evidencia primaria y suficiencia de unidades independientes. Firmar este instrumento documental no autoriza abrir DS05/DS06 ni datos individuales.

## Resumen precargado de evidencia y denominadores

Los soportes siguientes son **membresías de fuente de DS-01** según OE2. No deben confundirse con filas únicas: existen 181.386 membresías para 181.383 predictores únicos, con tres benignos multifuente.

| Fuente | Benign | SQLi | XSS | Unidad documentada |
|---|---:|---:|---:|---|
| WAMM | 52.670 | 81.366 | 234 | Registro |
| ModSec-WP v2 | 823 | 12.543 | 1.264 | Transacción |
| Figshare GS03 | 6.204 | 6.551 | 19.731 | Escenario/exportación |
| **Membresías** | **59.697** | **100.460** | **21.229** | Las tres filas benignes incluyen solapamiento multifuente |

Control adicional documentado: 148.900 membresías (82,09 %) por registro/transacción y 32.486 (17,91 %) por escenario. 19.731/21.229 XSS (92,94 %) se asignaron por escenario Figshare. Los denominadores de una ficha corresponden a su fuente × clase, no al total de filas únicas.

En DS04 constan 74.305 filas con etiqueta heredada y 74.306 membresías; no se revisan filas de DS04 en este instrumento. OE2 registra 134 núcleos con conflicto de etiqueta o estado en cuarentena y 44 convergencias de distintos núcleos a un predictor. Son controles/documentos separados y no se incorporan a los soportes de las nueve fichas.

## Nueve fichas precargadas

En todas las fichas:

- **Estado de revisión semántica independiente acreditada:** ninguna; OE2 informa 0 % de cobertura. Esto es un hecho documental, no un dictamen sobre la exactitud de la clase.
- **Dictamen del asesor, valoración de trazabilidad, alcance de referencia, conflictos/ambigüedad, fundamento y firma:** pendientes y reservados.
- **Control de alcance:** usar evidencia citada y estadísticas agregadas; no incorporar solicitudes individuales ni predicciones.

### Ficha 01 — WAMM × Benign

| Campo | Precarga documental / valoración del asesor |
|---|---|
| Identificación | ID OE2-01 · Fuente WAMM · versión exacta de revisión SQLite fijada: no especificada en el expediente revisado · clase homologada: Benign |
| Etiqueta/origen documentados | Categoría original indicada por OE2: **Normal** · asignación heredada por registro · mapeo documentado Normal → Benign |
| Denominador y unidad | **52.670 membresías de fuente DS-01**; unidad de origen: registro. No es denominador de filas únicas globales. |
| Evidencia precargada | `docs/OE2_Fase_3B_Calidad_Documental.md`, § “Criterios originales y cobertura por procedencia”, tabla WAMM; `docs/OE2_Fase_1_Factibilidad_Representatividad.md`, §2, filas WAMM y totales. |
| Trazabilidad del mapeo | Mapeo documental reportado; validación semántica independiente no acreditada. |
| Límite conocido | Escenario de generación, aplicación, captura y campaña sin resolver; licencia de la revisión exacta pendiente de cotejo. |
| Trazabilidad | ☐ Acreditada ☐ Parcial ☐ Indeterminada ☐ No aplicable · Evidencia/justificación: ______________________________ |
| Alcance de referencia | Unidad efectiva y referencia independiente documentada: ______________________________ |
| Conflictos y ambigüedad | Distinción clase/estado y aplicabilidad de cuarentena: ______________________________ |
| Dictamen del asesor | ☐ Acreditado ☐ Parcial ☐ Indeterminado ☐ No aplicable · Evidencia faltante: ______________________________ |
| Revisor / fecha / firma | ______________________________________________ |

### Ficha 02 — WAMM × SQLi

| Campo | Precarga documental / valoración del asesor |
|---|---|
| Identificación | ID OE2-02 · Fuente WAMM · versión exacta de revisión SQLite fijada: no especificada en el expediente revisado · clase homologada: SQLi |
| Etiqueta/origen documentados | Categoría original indicada por OE2: **SQL Injection** · asignación heredada por registro · mapeo documentado SQL Injection → SQLi |
| Denominador y unidad | **81.366 membresías de fuente DS-01**; unidad de origen: registro. |
| Evidencia precargada | `docs/OE2_Fase_3B_Calidad_Documental.md`, § “Criterios originales y cobertura por procedencia”, tabla WAMM; `docs/OE2_Fase_1_Factibilidad_Representatividad.md`, §2, filas WAMM y totales. |
| Trazabilidad del mapeo | Mapeo documental reportado; validación semántica independiente no acreditada. |
| Límite conocido | Escenario de generación, aplicación, captura y campaña sin resolver; licencia de la revisión exacta pendiente de cotejo. |
| Trazabilidad | ☐ Acreditada ☐ Parcial ☐ Indeterminada ☐ No aplicable · Evidencia/justificación: ______________________________ |
| Alcance de referencia | Unidad efectiva y referencia independiente documentada: ______________________________ |
| Conflictos y ambigüedad | Distinción clase/estado y aplicabilidad de cuarentena: ______________________________ |
| Dictamen del asesor | ☐ Acreditado ☐ Parcial ☐ Indeterminado ☐ No aplicable · Evidencia faltante: ______________________________ |
| Revisor / fecha / firma | ______________________________________________ |

### Ficha 03 — WAMM × XSS

| Campo | Precarga documental / valoración del asesor |
|---|---|
| Identificación | ID OE2-03 · Fuente WAMM · versión exacta de revisión SQLite fijada: no especificada en el expediente revisado · clase homologada: XSS |
| Etiqueta/origen documentados | Categoría original indicada por OE2: **Cross-Site Scripting** · asignación heredada por registro · mapeo documentado Cross-Site Scripting → XSS |
| Denominador y unidad | **234 membresías de fuente DS-01**; unidad de origen: registro. |
| Evidencia precargada | `docs/OE2_Fase_3B_Calidad_Documental.md`, § “Criterios originales y cobertura por procedencia”, tabla WAMM; `docs/OE2_Fase_1_Factibilidad_Representatividad.md`, §2, filas WAMM y totales. |
| Trazabilidad del mapeo | Mapeo documental reportado; validación semántica independiente no acreditada. |
| Límite conocido | Escenario de generación, aplicación, captura y campaña sin resolver; soporte nominal pequeño frente a otras clases. |
| Trazabilidad | ☐ Acreditada ☐ Parcial ☐ Indeterminada ☐ No aplicable · Evidencia/justificación: ______________________________ |
| Alcance de referencia | Unidad efectiva y referencia independiente documentada: ______________________________ |
| Conflictos y ambigüedad | Distinción clase/estado y aplicabilidad de cuarentena: ______________________________ |
| Dictamen del asesor | ☐ Acreditado ☐ Parcial ☐ Indeterminado ☐ No aplicable · Evidencia faltante: ______________________________ |
| Revisor / fecha / firma | ______________________________________________ |

### Ficha 04 — ModSec-WP v2 × Benign

| Campo | Precarga documental / valoración del asesor |
|---|---|
| Identificación | ID OE2-04 · Fuente ModSec-WP v2 · unidad documentada: workbook/transacción · versión de fuente: v2 · clase homologada: Benign |
| Etiqueta/origen documentados | Etiqueta heredada por transacción; valor original específico y regla semántica primaria no desglosados en la evidencia resumida. Mapeo a Benign documentado a nivel de fuente. |
| Denominador y unidad | **823 membresías de fuente DS-01**; unidad: transacción. |
| Evidencia precargada | `docs/OE2_Fase_3B_Calidad_Documental.md`, § “Criterios originales y cobertura por procedencia”, tabla ModSec-WP v2; `docs/OE2_Fase_1_Factibilidad_Representatividad.md`, §2, fila ModSec-WP v2 y totales. |
| Trazabilidad del mapeo | Homologación por fuente documentada; validez semántica independiente no acreditada. |
| Límite conocido | Se documenta un entorno WordPress de investigación; la publicación describe un sitio de laboratorio. No se infiere aplicación/campaña independiente por host. CC BY 4.0 según expediente OE2. |
| Trazabilidad | ☐ Acreditada ☐ Parcial ☐ Indeterminada ☐ No aplicable · Evidencia/justificación: ______________________________ |
| Alcance de referencia | Unidad efectiva y referencia independiente documentada: ______________________________ |
| Conflictos y ambigüedad | Clases adicionales/conflictos y aplicabilidad de cuarentena: ______________________________ |
| Dictamen del asesor | ☐ Acreditado ☐ Parcial ☐ Indeterminado ☐ No aplicable · Evidencia faltante: ______________________________ |
| Revisor / fecha / firma | ______________________________________________ |

### Ficha 05 — ModSec-WP v2 × SQLi

| Campo | Precarga documental / valoración del asesor |
|---|---|
| Identificación | ID OE2-05 · Fuente ModSec-WP v2 · unidad documentada: workbook/transacción · versión de fuente: v2 · clase homologada: SQLi |
| Etiqueta/origen documentados | Etiqueta heredada por transacción; valor original específico y regla semántica primaria no desglosados en la evidencia resumida. Mapeo a SQLi documentado a nivel de fuente. |
| Denominador y unidad | **12.543 membresías de fuente DS-01**; unidad: transacción. |
| Evidencia precargada | `docs/OE2_Fase_3B_Calidad_Documental.md`, § “Criterios originales y cobertura por procedencia”, tabla ModSec-WP v2; `docs/OE2_Fase_1_Factibilidad_Representatividad.md`, §2, fila ModSec-WP v2 y totales. |
| Trazabilidad del mapeo | Homologación por fuente documentada; validez semántica independiente no acreditada. |
| Límite conocido | Se documenta un entorno WordPress de investigación; la publicación describe un sitio de laboratorio. No se infiere aplicación/campaña independiente por host. CC BY 4.0 según expediente OE2. |
| Trazabilidad | ☐ Acreditada ☐ Parcial ☐ Indeterminada ☐ No aplicable · Evidencia/justificación: ______________________________ |
| Alcance de referencia | Unidad efectiva y referencia independiente documentada: ______________________________ |
| Conflictos y ambigüedad | Clases adicionales/conflictos y aplicabilidad de cuarentena: ______________________________ |
| Dictamen del asesor | ☐ Acreditado ☐ Parcial ☐ Indeterminado ☐ No aplicable · Evidencia faltante: ______________________________ |
| Revisor / fecha / firma | ______________________________________________ |

### Ficha 06 — ModSec-WP v2 × XSS

| Campo | Precarga documental / valoración del asesor |
|---|---|
| Identificación | ID OE2-06 · Fuente ModSec-WP v2 · unidad documentada: workbook/transacción · versión de fuente: v2 · clase homologada: XSS |
| Etiqueta/origen documentados | Etiqueta heredada por transacción; valor original específico y regla semántica primaria no desglosados en la evidencia resumida. Mapeo a XSS documentado a nivel de fuente. |
| Denominador y unidad | **1.264 membresías de fuente DS-01**; unidad: transacción. |
| Evidencia precargada | `docs/OE2_Fase_3B_Calidad_Documental.md`, § “Criterios originales y cobertura por procedencia”, tabla ModSec-WP v2; `docs/OE2_Fase_1_Factibilidad_Representatividad.md`, §2, fila ModSec-WP v2 y totales. |
| Trazabilidad del mapeo | Homologación por fuente documentada; validez semántica independiente no acreditada. |
| Límite conocido | Se documenta un entorno WordPress de investigación; la publicación describe un sitio de laboratorio. No se infiere aplicación/campaña independiente por host. CC BY 4.0 según expediente OE2. |
| Trazabilidad | ☐ Acreditada ☐ Parcial ☐ Indeterminada ☐ No aplicable · Evidencia/justificación: ______________________________ |
| Alcance de referencia | Unidad efectiva y referencia independiente documentada: ______________________________ |
| Conflictos y ambigüedad | Clases adicionales/conflictos y aplicabilidad de cuarentena: ______________________________ |
| Dictamen del asesor | ☐ Acreditado ☐ Parcial ☐ Indeterminado ☐ No aplicable · Evidencia faltante: ______________________________ |
| Revisor / fecha / firma | ______________________________________________ |

### Ficha 07 — Figshare GS03 × Benign

| Campo | Precarga documental / valoración del asesor |
|---|---|
| Identificación | ID OE2-07 · Fuente Figshare GS03 · versión exacta de exportación pendiente de ratificación en la ficha de origen · clase homologada: Benign |
| Etiqueta/origen documentados | Etiqueta heredada por escenario/exportación; captura descrita como tráfico benigno con varios hosts. El valor original exacto del campo de etiqueta debe confirmarse en la documentación fuente. |
| Denominador y unidad | **6.204 membresías de fuente DS-01**; asignación por escenario/exportación. |
| Evidencia precargada | `docs/OE2_Fase_3B_Calidad_Documental.md`, § “Criterios originales y cobertura por procedencia”, tabla Figshare GS03; `docs/OE2_Fase_1_Factibilidad_Representatividad.md`, §2, fila Figshare GS03 · captura de tráfico benigno y totales. |
| Trazabilidad del mapeo | Pertenencia de escenario/exportación documentada; semántica por solicitud no verificada independientemente. |
| Límite conocido | Aplicaciones independientes no inventariadas/acreditadas. La presencia de varios hosts no demuestra capturas o aplicaciones independientes. CC BY 4.0 según expediente OE2. |
| Trazabilidad | ☐ Acreditada ☐ Parcial ☐ Indeterminada ☐ No aplicable · Evidencia/justificación: ______________________________ |
| Alcance de referencia | Escenario, fundamento semántico y verificación independiente: ______________________________ |
| Conflictos y ambigüedad | Conflictos/estado, política aplicada y cuarentena: ______________________________ |
| Dictamen del asesor | ☐ Acreditado ☐ Parcial ☐ Indeterminado ☐ No aplicable · Evidencia faltante: ______________________________ |
| Revisor / fecha / firma | ______________________________________________ |

### Ficha 08 — Figshare GS03 × SQLi

| Campo | Precarga documental / valoración del asesor |
|---|---|
| Identificación | ID OE2-08 · Fuente Figshare GS03 · versión exacta de exportación pendiente de ratificación en la ficha de origen · clase homologada: SQLi |
| Etiqueta/origen documentados | Etiqueta heredada por escenario/exportación; captura con un host SQLi documentado y escenario Demo TestFire. El valor original exacto del campo de etiqueta debe confirmarse en la documentación fuente. |
| Denominador y unidad | **6.551 membresías de fuente DS-01**; asignación por escenario/exportación. |
| Evidencia precargada | `docs/OE2_Fase_3B_Calidad_Documental.md`, § “Criterios originales y cobertura por procedencia”, tabla Figshare GS03; `docs/OE2_Fase_1_Factibilidad_Representatividad.md`, §2, fila Figshare GS03 · captura SQLi y totales. |
| Trazabilidad del mapeo | Pertenencia de escenario/exportación documentada; semántica por solicitud no verificada independientemente. |
| Límite conocido | Un archivo, un host SQLi documentado y escenario TestFire; no acredita múltiples aplicaciones/campañas independientes. CC BY 4.0 según expediente OE2. |
| Trazabilidad | ☐ Acreditada ☐ Parcial ☐ Indeterminada ☐ No aplicable · Evidencia/justificación: ______________________________ |
| Alcance de referencia | Escenario, fundamento semántico y verificación independiente: ______________________________ |
| Conflictos y ambigüedad | Conflictos/estado, política aplicada y cuarentena: ______________________________ |
| Dictamen del asesor | ☐ Acreditado ☐ Parcial ☐ Indeterminado ☐ No aplicable · Evidencia faltante: ______________________________ |
| Revisor / fecha / firma | ______________________________________________ |

### Ficha 09 — Figshare GS03 × XSS

| Campo | Precarga documental / valoración del asesor |
|---|---|
| Identificación | ID OE2-09 · Fuente Figshare GS03 · versión exacta de exportación pendiente de ratificación en la ficha de origen · clase homologada: XSS |
| Etiqueta/origen documentados | Etiqueta heredada por escenario/exportación; captura con un host y una familia de ruta, escenario Juice Shop. El valor original exacto del campo de etiqueta debe confirmarse en la documentación fuente. |
| Denominador y unidad | **19.731 membresías de fuente DS-01**; asignación por escenario/exportación. Este es el 92,94 % de las 21.229 membresías XSS. |
| Evidencia precargada | `docs/OE2_Fase_3B_Calidad_Documental.md`, § “Criterios originales y cobertura por procedencia”, tabla Figshare GS03; `docs/OE2_Fase_1_Factibilidad_Representatividad.md`, §2, fila Figshare GS03 · captura XSS y totales. |
| Trazabilidad del mapeo | Pertenencia de escenario/exportación documentada; semántica por solicitud no verificada independientemente. |
| Límite conocido | Un archivo, un host y una familia de ruta documentados; concentración que impide tratar las filas como aplicaciones/capturas independientes. CC BY 4.0 según expediente OE2. |
| Trazabilidad | ☐ Acreditada ☐ Parcial ☐ Indeterminada ☐ No aplicable · Evidencia/justificación: ______________________________ |
| Alcance de referencia | Escenario, fundamento semántico y verificación independiente: ______________________________ |
| Conflictos y ambigüedad | Conflictos/estado, política aplicada y cuarentena: ______________________________ |
| Dictamen del asesor | ☐ Acreditado ☐ Parcial ☐ Indeterminado ☐ No aplicable · Evidencia faltante: ______________________________ |
| Revisor / fecha / firma | ______________________________________________ |

## Revisión separada de conflictos y material en cuarentena

**Evidencia precargada:** OE2 reporta 134 núcleos con conflicto de etiqueta o estado en cuarentena; la cifra no se desglosa aquí por tipo porque el desglose acreditado está pendiente. También reporta 44 convergencias de distintos núcleos a un predictor, control distinto que no se suma a los 134 ni se interpreta como error.

| Campo reservado al asesor | Valoración |
|---|---|
| ¿El detalle agregado de conflictos está disponible y autorizado para revisión documental? | ☐ Sí ☐ No ☐ Pendiente · Evidencia: ______________________________ |
| ¿Se distingue conflicto de etiqueta frente a conflicto de estado? | ☐ Sí ☐ Parcial ☐ No ☐ Indeterminado · Fundamento: ______________________________ |
| Tratamiento de cuarentena y exclusión de denominadores | ______________________________________________ |
| Dictamen agregado y limitaciones | ______________________________________________ |

Este apartado no incorpora registros en cuarentena en los denominadores de las nueve fichas.

## Consolidación por procedencia para la decisión del tesista

| Procedencia | Fichas elegibles | Fichas revisadas | Fichas acreditadas | Parciales | Indeterminadas | No aplicables | Membresías cubiertas / denominador y unidad |
|---|---:|---:|---:|---:|---:|---:|---|
| WAMM | 3 |  |  |  |  |  |  |
| ModSec-WP v2 | 3 |  |  |  |  |  |  |
| Figshare GS03 | 3 |  |  |  |  |  |  |
| **Total** | **9** |  |  |  |  |  |  |

### Dictamen metodológico del asesor y decisión investigativa del tesista

- **Validación metodológica del asesor:** ☐ validado ☐ validado con cambios ☐ no validado · Justificación: ______________________________
- **Observaciones metodológicas / evidencia faltante señalada por el asesor:** ______________________________________________
- **Decisión investigativa del tesista sobre trazabilidad documental:** ☐ acreditada ☐ parcial ☐ indeterminada · Fundamento: ______________________________
- **Decisión investigativa del tesista sobre la corrección semántica:** ☐ verificada en el alcance revisado ☐ no verificada ☐ requiere Fase B autorizada · Fundamento: ______________________________
- **Alcance de las conclusiones predictivas que el tesista considera respaldadas:** ______________________________________________
- **Decisión del tesista sobre las propuestas D02:** ☐ adoptar ☐ adoptar con cambios ☐ rechazar ☐ diferir · Fundamento: ______________________________

**Tesista — responsable de investigación:** ______________________________________________

**Decisión / fecha / firma del tesista:** ______________________________________________

**Asesor académico — validador metodológico:** ______________________________________________

**Validación / fecha / firma del asesor:** ______________________________________________

### Confirmación de custodia y límites (si procede)

Esta firma confirma únicamente la recepción/revisión documental del presente instrumento; no autoriza por sí sola acceso a datos individuales, DS05/DS06, modificación de etiquetas ni recalculación de resultados.

**Custodio o responsable de datos (si aplica):** ______________________________________________

**Condiciones o autorizaciones adicionales requeridas:** ______________________________________________

**Fecha / firma:** ______________________________________________

## Fuentes documentales precargadas

- `docs/OE2_Fase_3B_Calidad_Documental.md` — reglas originales, instrumento de nueve fichas y límites de evidencia semántica.
- `docs/OE2_Fase_1_Factibilidad_Representatividad.md` — procedencias, soportes DS-01 y límites de cobertura/independencia.
- `docs/P1_Diagnostico_F03_v1_2.md` — consistencia documental de la homologación en DS04 y límites de etiquetas heredadas.
- `docs/D02_Factibilidad_Validacion_Semantica_Etiquetas.md` — propuestas metodológicas aún no aprobadas y requisitos de autorización.

**Criterio de uso:** el contenido precargado es una síntesis de evidencia documental, no un dictamen. Las decisiones de investigación y cualquier interpretación final corresponden al tesista; el asesor valida la metodología y deja constancia de sus observaciones. Toda valoración debe citar fuente y denominador.
