# Contratos de consumo analítico

## Contrato común

Las salidas se identifican por versión de datos, versión de reglas, período y esquema. Cada fila conserva su referencia de fuente; las transformaciones mantienen las unidades originales de minutos y millas. Las operaciones de conteo distinguen filas reportadas de operaciones cuya identidad ha sido conciliada. La [definición de B/R](08_poblaciones_kpis_variables.md) gobierna la elegibilidad; no se sustituye por un filtro informal de valores presentes.

Los formatos documentales de consumo son Parquet particionado por año/mes y vistas SQL equivalentes cuando la plataforma esté disponible. Su definición no acredita que ya exista una publicación. Los tipos físicos, ruta, orden de campos, precisión numérica y permisos se cerrarán con el esquema efectivo y sus pruebas de lectura.

## Análisis descriptivo

El [mapeo](../metadatos/mapeo_descriptivo.csv) contiene los 50 campos de consumo descriptivo conocidos y `ArrDelayMinutes` como campo adicional de coherencia. Los nombres canónicos de origen permanecen disponibles para conciliación. Los derivados comunes conservan una definición única aunque la salida utilice alias documentados.

El análisis de volumen, cancelaciones y desvíos utiliza B; el de puntualidad de llegada utiliza R. Las distribuciones declaran su población y tratamiento de faltantes. La comparación temporal conserva todo 2011–2021, separa 2011–2019 de 2020–2021 cuando sea pertinente y muestra la cobertura y el tamaño de cada grupo. Las causas atribuidas no se interpretan como evidencia causal de observaciones meteorológicas.

Los resultados de consumo deben aportar conteos mensuales, numeradores, denominadores y excluidos, además de ejemplos verificables. Medias con signo, medias no negativas y severidad entre retrasados se identifican por separado. La sensibilidad a extremos puede presentarse como análisis complementario sin modificar por defecto la población principal. La suma de causas exige las cinco medidas válidas, pertenencia a R retrasada y diferencia máxima de 0,5 minutos respecto a ArrDelayMinutes; las condiciones completas se fijan en el contrato común. La homologación de las conclusiones del EDA requiere el notebook y sus resultados sobre la misma versión común; no se considera realizada en este paquete.

## Análisis predictivo

La tarea es clasificación binaria de retraso de llegada entre registros de R. La etiqueta es `ArrDel15`, positiva cuando `ArrDelay >= 15`, contrastada con `ArrDelayMinutes`. Los faltantes y las operaciones no evaluables no se etiquetan como negativos.

| Función | Contenido y condición |
| --- | --- |
| Predictores candidatos | Calendario, aerolínea, ruta dirigida, programación y distancia, sujetos a prueba de disponibilidad anterior al instante de predicción. |
| Etiqueta | ArrDel15 validada en R; los 15 minutos pertenecen a la definición del evento. |
| Validación de población | Cancelled, Diverted, medidas de llegada y banderas; se utilizan para elegibilidad, sin incorporarse como información futura a los predictores. |
| Procedencia | Identificador técnico, período, ordinal, hashes y versiones para conciliar predicciones. |
| Información posterior | Horas reales, demoras reales, rodaje, tiempos de vuelo, causas, resultados de desvíos y derivados de llegada quedan fuera de predictores anteriores a la salida. |

La selección comunicada de 48 campos no se convierte en una lista deducida. Su identificación exacta, función y tipo permanece pendiente del analista predictivo. La matrícula solo se admite como predictor si existe evidencia de disponibilidad temporal suficiente.

El horizonte se sitúa antes de la salida programada; la antelación exacta requiere definición técnica. Un valor registrado al cierre de una operación no demuestra disponibilidad en ese horizonte. Las agregaciones históricas deben excluir información futura y cualquier resumen debe respetar el corte temporal de cada predicción.

La partición de referencia comunicada comprende entrenamiento en 2011–2018, validación en 2019 y prueba en 2021. Su materialización, conteos y justificación de la exclusión de 2020 del experimento permanecen pendientes. La base general conserva 2020; cualquier evaluación específica de estabilidad debe diferenciarse de la selección de hiperparámetros.

La imputación, codificación, escalamiento, selección y balanceo se ajustan exclusivamente con entrenamiento. Validación y prueba conservan su distribución, sin rebalanceo. Se registran semillas, categorías nuevas, filtros, versiones y parámetros aprendidos. Las operaciones relacionadas no pueden quedar repartidas de forma que introduzcan fuga de información.

La comparación requiere al menos tres modelos, una referencia simple y métricas consistentes: matriz de confusión, precisión, recall, F1, ROC-AUC y PR-AUC cuando sean aplicables. El umbral de probabilidad se elige con validación y criterio operativo documentado; es distinto del umbral de 15 minutos. Los costos, la prioridad entre errores y la meta cuantitativa permanecen pendientes antes de certificar el modelo seleccionado.

Los experimentos referidos incluyen regresión logística, Random Forest y Gradient Boosting. La documentación de experimentos, predicciones, matrices y métricas reproducibles se incorporará con sus artefactos; esta entrega no acredita haberlos entrenado ni evaluado.

## Consumo BI

La tabla de hechos debe mantener una granularidad verificable, distinguir los dos roles de aeropuerto y evitar multiplicaciones por catálogos. Las vistas de indicadores deben exponer filtros, período, volumen, numerador, denominador y versión. El dashboard se acepta contra consultas SQL sobre la misma versión y población, incluidos casos de denominador cero, faltantes y estados no evaluables.

El modelo físico, las claves y vigencias de catálogos oficiales, la herramienta de visualización y los mínimos de ranking requieren sus artefactos finales. Los agregados no sustituyen el detalle necesario para recalcular medianas o validar exclusiones.
