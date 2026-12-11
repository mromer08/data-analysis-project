# Selección y justificación de columnas

## Criterio de conservación y consumo

La fuente conserva sus 109 campos con nombre y la columna física adicional. El diagnóstico evalúa todos los campos, aunque algunos no sean utilizados en cada análisis. La selección de consumo se define por objetivo, granularidad y disponibilidad temporal; no modifica el archivo original.

Se distinguen cuatro conjuntos: fuente completa, validación de calidad, consumo descriptivo y consumo predictivo. El modelo dimensional requiere además sus atributos y catálogos. La unión definitiva de campos curados depende de la lista física de BI y de la selección exacta de 48 columnas del análisis predictivo, que todavía no se encuentra adjunta.

## Justificación por grupo

| Grupo | Campos principales | Justificación y uso |
| --- | --- | --- |
| Calendario | FlightDate, Year, Quarter, Month, DayofMonth, DayOfWeek | O1–O4, cobertura, coherencia de fechas y segmentación temporal. |
| Aerolínea e identidad | Reporting_Airline, DOT_ID_Reporting_Airline, Flight_Number_Reporting_Airline | O1 y O4; comparación multianual y clave candidata. IATA se conserva como referencia, sin presumir unicidad histórica. |
| Aeropuertos y ruta | OriginAirportID, DestAirportID, Origin, Dest, atributos de ciudad/estado | O2 y O4; origen/destino diferenciados y ruta dirigida. Sequence ID y CityMarketID permanecen disponibles para necesidades históricas o territoriales. |
| Programación | CRSDepTime, CRSArrTime, CRSElapsedTime, bloques programados | Comparación programado/real, segmentación y candidatos predictivos sujetos a disponibilidad temporal. |
| Desempeño real | DepTime, ArrTime, DepDelay, DepDelayMinutes, DepDel15, ArrDelay, ArrDelayMinutes, ArrDel15 | Puntualidad, coherencia y severidad. Las medidas de llegada construyen o validan la etiqueta; no son predictores de esa llegada. |
| Estado | Cancelled, CancellationCode, Diverted | Poblaciones, continuidad operacional y O4; tratamiento contextual de ausencias. |
| Duración y distancia | ActualElapsedTime, AirTime, Distance, DistanceGroup, Flights | Distribuciones, consistencia, unidades y control de granularidad. Los tiempos reales no se utilizan como predictores anteriores a la salida. |
| Causas | CarrierDelay, WeatherDelay, NASDelay, SecurityDelay, LateAircraftDelay | Análisis complementario de minutos atribuidos. Requieren población con información suficiente y no sustituyen clima observado. |
| Retorno a puerta | FirstDepTime, TotalAddGTime, LongestAddGTime | Contexto de operaciones excepcionales y análisis descriptivo; nulabilidad condicionada. |
| Desvíos | DivAirportLandings, DivReachedDest, medidas Div* y escalas Div1–Div5 | O4 y análisis específico. Los códigos especiales requieren interpretación histórica respaldada. |

## Consumo descriptivo

El contrato conocido contiene 50 campos originales y añade `ArrDelayMinutes` para conciliar las medidas de llegada y R. El [mapeo de 51 campos](../metadatos/mapeo_descriptivo.csv) relaciona los nombres BTS con sus nombres de consumo descriptivo. El mapeo no cambia los nombres de RAW ni acredita un DDL ya desplegado.

Los campos adicionales necesarios para controles —por ejemplo `DepDelayMinutes`— siguen disponibles en la fuente y en la validación, aunque no formen parte de la selección descriptiva conocida. Las causas, estado, semana y festivos derivados deben ajustarse al contrato común; `retraso_total_causas` no se utilizará como equivalente de la demora final de llegada.

## Consumo predictivo

Los candidatos previos a la salida son calendario, aerolínea, aeropuertos, número de vuelo, distancia, programación y duración programada. Su presencia en una tabla histórica no prueba que estuvieran disponibles en el instante de predicción. La matrícula requiere evidencia específica antes de utilizarse.

`ArrDel15` se reserva como etiqueta; `ArrDelay`, `ArrDelayMinutes`, `Cancelled` y `Diverted` permiten validar la población. Las referencias técnicas se conservan para conciliar predicciones y no se convierten en predictores por defecto. La lista exacta de 48 campos y el papel de cada uno constituyen un pendiente del contrato predictivo, sin sustitución por una lista inventada.

## Campos vacíos y atributos externos

La columna sin nombre está vacía en los 68 meses evaluados. La referencia del histórico completo también identifica las 16 columnas de Div4/Div5 como vacías. Su exclusión de una salida de consumo requiere preservar el origen, documentar el cambio de esquema y verificar que ningún consumidor las necesita. Los resultados de 68 meses no certifican por sí solos la ausencia de información en los 132 meses.

Los catálogos, coordenadas, zonas IANA y festivos se incorporarán con su propia procedencia. Sus nombres, claves, atributos y vigencias deben contrastarse con el diseño físico antes de dar por cerrada la selección del modelo dimensional.

## Trazabilidad de la selección

El [diccionario CSV](../resultados/diagnostico_68_meses/diccionario_datos.csv) relaciona cada campo con categoría, definición, unidad, disponibilidad temporal y objetivos. El [registro de selección](../metadatos/seleccion_campos_por_uso.csv) distingue los usos documentados de las definiciones pendientes. Ninguna exclusión documental de consumo representa una eliminación de datos ya ejecutada.
