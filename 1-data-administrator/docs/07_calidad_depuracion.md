# Criterios de calidad y reglas de depuración

## Estados de aplicación

La entrega distingue controles ejecutados, reglas documentadas para preparación y componentes pendientes de implementación o resolución. Q01–Q15 se ejecutaron sobre 68 meses. Las reglas de consumo no se presentan como una transformación de esos resultados ni como una limpieza del histórico completo ya aplicada.

## Controles implementados

| ID | Verificación y población aplicable | Interpretación |
| --- | --- | --- |
| Q01 | Cantidad de campos por registro respecto a la cabecera. | Un error estructural se identifica antes del perfilado de columnas. |
| Q02 | Fecha y coherencia de año, trimestre, mes, día y día ISO de semana. | El calendario debe corresponder a la fecha válida. |
| Q03 | Fecha interna frente al período nominal del archivo. | Se detectan mezclas o errores de cobertura. |
| Q04 | Indicadores presentes representables por 0/1. | Se valida dominio; su ausencia se informa separadamente. |
| Q05 | Horas presentes de cuatro dígitos HHMM, con 2400 admitido como caso especial. | No se reconstruyen instantes UTC. |
| Q06 | Coherencia de DepDelay, DepDelayMinutes y DepDel15 cuando están disponibles. | Se respeta el signo de anticipación y el umbral de 15 minutos. |
| Q07 | Coherencia equivalente de llegada. | No se imputa una medida ausente para superar el control. |
| Q08 | ArrDelay y ActualElapsedTime ausentes en vuelos desviados, según README. | Se distingue ausencia estructural de error. |
| Q09 | Motivo informado en cancelados. | Observación contextual para revisión. |
| Q10 | Componentes de la clave candidata presentes. | Se identifica una clave incompleta, sin perder su referencia técnica. |
| Q11 | Columna adicional sin nombre vacía. | Se conserva la cabecera original. |
| Q12 | ArrDelay presente en regulares no cancelados ni desviados. | Observación contextual de llegada no evaluable. |
| Q13 | Medidas e identificadores numéricos finitos, con integridad entera donde aplica. | Se detecta un valor no representable en su dominio. |
| Q14 | Duraciones y distancias no negativas; demoras con signo excluidas de esa restricción. | Cero no incumple este control; un control complementario de no positivos es distinto. |
| Q15 | Cancelled y Diverted presentes. | Se conserva un contexto indeterminado si falta un estado. |

Las comprobaciones de duplicados exactos, coincidencias de clave, frecuencias y extremos IQR se realizan adicionalmente. Q04 no detecta por sí solo la contradicción de dos indicadores válidos que sean simultáneamente uno; ese caso necesita una regla de combinación de estados.

El [CSV de controles](../resultados/diagnostico_68_meses/controles_calidad.csv) conserva evaluaciones, fallos, severidad y ejemplos. Los conteos de celdas y registros no son intercambiables. Un control sin población aplicable no acredita ausencia de errores en toda la tabla.

## Catálogo documental de tratamiento

| ID | Regla de la entrega | Aplicación y estado |
| --- | --- | --- |
| RD01 | Preservar originales y referencia técnica. | Aplicada al diagnóstico; obligatoria para cualquier capa derivada. |
| RD02 | Conservar nulos por contexto, sin sustituirlos por cero de manera general. | Aplicada como conservación de fuente; las elegibilidades se implementarán en curado. |
| RD03 | Conservar demoras negativas como anticipaciones en DepDelay/ArrDelay. | Aplicada; no se impone no negatividad a estas medidas con signo. |
| RD04 | Diferenciar duplicado exacto de coincidencia de clave con contenido diferente. | Diagnóstico ejecutado; una representación analítica de duplicados exactos exige verificar contenido y preservar vínculos. No hay eliminación automática por clave candidata. |
| RD05 | Marcar demora estrictamente mayor de 1.440 minutos y extremos diagnósticos. | Señal de revisión, sin recorte ni exclusión automática. |
| RD06 | Identificar medidas de duración negativas o no utilizables. | Las dos duraciones negativas propias están localizadas. Su resolución por campo y el efecto en curado permanecen pendientes. |
| RD07 | Mantener cancelados y desviados en la fuente y en sus análisis pertinentes. | Aplicada como conservación; las llegadas ordinarias no se imputan. |
| RD08 | Conservar estados contradictorios con categoría propia y excluirlos de las poblaciones evaluables mientras no se resuelvan. | Regla documental para curado; referencia de 13 casos en el histórico completo pendiente de verificación global adjunta. |
| RD09 | Mantener identidad incompleta o no conciliada con motivo específico. | Un caso propio localizado; pertenencia a la base de operaciones evaluables pendiente de resolución documentada. |
| RD10 | Conservar códigos especiales sin atribuirles significado por inferencia. | CancellationCode D y DivAirportLandings 9 requieren catálogo y vigencia verificados antes de traducirse. |
| RD11 | Separar rechazos técnicos y exclusiones analíticas. | El rechazo impide representar una fila en una etapa; la exclusión limita un uso. Ambos conservan causa, conteo y referencia. |
| RD12 | Preservar horas locales y 2400 hasta disponer de contexto temporal suficiente. | No se convierte por resta directa entre aeropuertos ni se utiliza 0000 para representar una hora ausente. |
| RD13 | Retirar columnas sin información únicamente en una salida de consumo versionada. | La conservación en origen se mantiene; la exclusión de la columna sin nombre y Div4/Div5 requiere evidencia de cobertura y definición del consumidor. |
| RD14 | Reconstrucción o imputación solo mediante regla específica acreditada. | No se reconstruyen automáticamente horas programadas, medidas reales o etiquetas. Los parámetros aprendidos de modelos se ajustarán solo con entrenamiento. |

La velocidad implícita se define para revisión como `60 × Distance / AirTime` cuando ambas medidas son positivas y válidas. Una señal superior a 700 mph no demuestra por sí sola error y no determina una exclusión global. Las causas y las duraciones de vuelos desviados conservan sus propias condiciones de aplicación.

## Reglas definitivas de esta versión y resoluciones pendientes

Quedan establecidas como políticas de esta versión la conservación de originales y trazabilidad, el respeto de nulos contextuales y anticipaciones, la separación entre duplicado exacto y coincidencia de clave, la conservación de cancelados/desviados y la ausencia de recorte automático de extremos. También quedan definidos el tratamiento separado de estados contradictorios, la conservación de códigos especiales sin traducción inferida, la separación de rechazos y exclusiones, y la prohibición de completar horas o etiquetas por defecto. Estas políticas corresponden a RD01–RD05, RD07–RD08 y RD10–RD12/RD14; la ejecución de sus banderas y elegibilidades en curado requiere sus resultados.

Permanecen pendientes la resolución por campo de las medidas negativas de RD06, la conciliación de identidad de RD09 y las exclusiones concretas de columnas en cada salida de RD13. También requieren evidencia la traducción histórica de códigos y la normalización temporal; sus políticas de conservación sí quedan definidas. Una regla documental definitiva no se presenta como una transformación ya ejecutada sobre 132 meses.

El [registro de incidencias propias](../metadatos/registro_incidencias.csv) conserva los tres casos localizados y su estado de resolución. El cierre se incorporará junto con el efecto demostrado sobre los usos afectados.

## Criterios de aceptación

Una versión reproducible debe identificar sus archivos, reglas y código; conciliar todas las filas de entrada con filas persistidas y rechazos; evitar multiplicaciones no explicadas en cruces; registrar cada incidencia y diferenciar poblaciones. La publicación requiere correspondencia entre las reglas documentadas y las efectivamente ejecutadas.

Los problemas de estructura, esquema desconocido, pérdida de procedencia o reconciliación sin explicación bloquean la aceptación de la etapa afectada. Las ausencias estructurales y las advertencias no invalidan automáticamente todos los usos de una fila. La elegibilidad por indicador se expresa mediante flags y motivos, preservando también los casos no evaluables.

La aceptación final de Q01–Q15 sobre 132 meses, de C01–C12 y del curado espera sus resultados globales, ejemplos y conciliaciones. No se establece una tolerancia arbitraria de errores ni se certifica el dataset completo con los resultados de una cobertura parcial.
