# Informe de calidad de datos

## Cobertura y evidencia

La evaluación ampliada comprende **68 archivos, 34.128.132 registros y 15.381.006.985 bytes de fuente**, con 109 campos documentados y una columna física adicional sin nombre. Todos los registros tienen estructura válida. Se encuentran cubiertos 2011–2015 completos, enero, febrero y diciembre de 2016, y diciembre de 2017–2021. Los 64 meses restantes no pertenecen al diagnóstico propio adjunto.

El [resumen](../resultados/diagnostico_68_meses/resumen.json), la [cobertura mensual](../resultados/diagnostico_68_meses/cobertura_mensual.csv), los [esquemas](../resultados/diagnostico_68_meses/esquemas.json) y los [perfiles por archivo](../resultados/diagnostico_68_meses/perfil_por_archivo.csv) delimitan el alcance. No se aplicaron correcciones ni exclusiones sobre los originales.

La fecha observada utiliza `AAAA-MM-DD`, frente a la descripción `yyyymmdd` del README. El diccionario distingue representación observada y definición de fuente; las horas y los códigos conservan ceros iniciales. La columna física adicional permanece vacía en los 68 archivos.

## Resultados de Q01–Q15

| Control | Evaluaciones | Incumplimientos |
| --- | ---: | ---: |
| Q01 — estructura | 34.128.132 | 0 |
| Q02 — calendario | 34.128.132 | 0 |
| Q03 — período del archivo | 34.128.132 | 0 |
| Q04 — dominios de indicadores | 135.396.529 | 0 |
| Q05 — horarios | 202.844.905 | 0 |
| Q06 — coherencia de salida | 33.580.853 | 0 |
| Q07 — coherencia de llegada | 33.479.969 | 0 |
| Q08 — contexto de desvíos | 79.443 | 0 |
| Q09 — motivo de cancelación | 568.720 | 0 |
| Q10 — completitud de clave | 34.128.132 | 1 |
| Q11 — columna sin nombre | 34.128.132 | 0 |
| Q12 — llegada de regulares | 33.479.969 | 0 |
| Q13 — dominios numéricos | 1.050.858.770 | 0 |
| Q14 — medidas no negativas | 302.193.409 | 2 |
| Q15 — presencia de estados | 34.128.132 | 0 |

Las evaluaciones pueden corresponder a celdas, ternas o filas según el control; no representan un denominador común sumable. El [detalle de controles](../resultados/diagnostico_68_meses/controles_calidad.csv) conserva aplicabilidad, severidad y ejemplos. Q14 detecta negativos; los ceros requieren una comprobación complementaria según la medida.

## Estados, ausencias e identificación

| Contexto registrado | Filas |
| --- | ---: |
| Regular | 33.479.969 |
| Cancelado | 568.720 |
| Desviado | 79.443 |

No se observaron estados contradictorios ni indeterminados en esta cobertura. Las [ausencias por contexto](../resultados/diagnostico_68_meses/ausencias_por_contexto.csv) separan falta estructural de información y ausencia susceptible de revisión. El contexto regular no constituye automáticamente la población R del contrato de consumo.

La clave candidata utiliza fecha, aerolínea reportante, número de vuelo, aeropuertos de origen/destino y hora programada de salida. Se registraron 34.128.131 filas con clave completa y el mismo número de claves completas distintas. No se detectaron grupos de [duplicados exactos](../resultados/diagnostico_68_meses/duplicados_exactos.csv) ni [colisiones de clave completa](../resultados/diagnostico_68_meses/colisiones_clave.csv).

## Incidencias localizadas

| Referencia histórica | Hallazgo | Impacto y tratamiento documental |
| --- | --- | --- |
| F022, ordinal 326398; 2012-07-12; WN 935 | CRSDepTime ausente; ArrDelay 612 y DepDelay 548. | Identidad de negocio incompleta. Se preserva la fila y su referencia; la conciliación de identidad y pertenencia a B/R permanecen pendientes. |
| F068, ordinal 401216; 2021-12-27; YX 4865 | CRSElapsedTime = -56; operación desviada. | Duración programada no utilizable sin resolución; no justifica borrar todos los atributos de la operación. |
| F068, ordinal 415569; 2021-12-07; YX 5729 | DivActualElapsedTime = -95; operación desviada. | Revisión de la medida de desvío; se preserva el original y se registra su efecto por uso. |

Las referencias se interpretan con el [inventario](../resultados/diagnostico_68_meses/inventario_archivos.csv) de la misma ejecución. El [detalle de identidad](../resultados/diagnostico_68_meses/incidencias_clave_incompleta.csv) y las [medidas negativas](../resultados/diagnostico_68_meses/incidencias_medidas_negativas.csv) conservan los casos. La exclusión de una medida confirmada inválida no equivale a un rechazo técnico de toda la fila.

## Comparación con la evaluación inicial

El diagnóstico inicial contiene once diciembres y 5.529.259 filas. La ampliación mantiene sin cambios los once archivos comunes según su [comparación](../resultados/diagnostico_68_meses/comparacion_archivos_comunes.csv). La media de ArrDelay con signo pasó de 5,539523 a 4,972337 minutos y la de DepDelay de 10,763318 a 9,272103; son estadísticas de perfilado con su propia disponibilidad, no KPIs calculados sobre B/R. Los máximos observados de llegada y salida permanecieron en 3.069 y 3.072 minutos.

La estabilidad de algunos extremos no implica estabilidad de tasas ni representatividad del período completo. La nueva cobertura modifica el peso de años y meses. Los [perfiles comparados](../resultados/diagnostico_68_meses/comparacion_perfil_columnas.csv) y la [comparación de cobertura](../resultados/diagnostico_68_meses/comparacion_cobertura_anual.csv) permiten revisar esas diferencias sin reinterpretar los perfiles como resultados poblacionales finales.

## Referencia técnica del histórico completo

La información técnica de ingeniería refiere 132 archivos y 66.794.677 filas, con cuatro grupos de claves coincidentes que contienen ocho filas distintas: mayo de 2017, ordinales 57164/57178; julio de 2017, 2513/2514; noviembre de 2017, 277107/277108; junio de 2018, 310191/310192. Estas filas se conservan; su identidad y elegibilidad no se resuelven mediante eliminación automática por clave.

También se refieren 13 estados contradictorios, 353 regulares sin ArrDelay, 640 no cancelados sin DepDelay, 870 demoras de llegada y 870 de salida mayores de 1.440 minutos, y 319 señales de velocidad superior a 700 mph. Los dos conteos de demora no se suman como si fueran conjuntos disjuntos. Se señalan además 237.189 códigos de cancelación D en 2020, 8.761 valores DivAirportLandings=9 y 16 campos Div4/Div5 vacíos.

Estas cifras constituyen antecedentes técnicos del histórico, distintos de la evidencia propia de 68 meses. Sus resultados globales, huellas y ejemplos detallados requieren incorporación antes de certificar el conjunto completo. Los significados de códigos especiales requieren un catálogo con vigencia histórica verificable.

## Dictamen

La cobertura evaluada permite documentar estructura, dominios, ausencias e incidencias con trazabilidad. No acredita un dataset curado listo para todos los consumidores ni la aceptación de los 132 meses. El cierre requiere los resultados globales Q01–Q15 y C01–C12, la resolución de identidad, las reglas efectivamente aplicadas y la conciliación de sus efectos sobre filas, medidas y poblaciones.
