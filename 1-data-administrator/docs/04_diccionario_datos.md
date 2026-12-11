# Diccionario de datos

**Grupo:** 3.  
**Fecha de evaluación:** 10/12/2026 19:57, America/Guatemala.  
**Versión del diagnóstico:** 1.0.0.

## Criterios de descripción

El diccionario documenta los **109 campos con nombre** de la fuente. Las definiciones en español se elaboraron a partir del README, cuya descripción original se conserva en el CSV del diccionario. El tipo observado describe la representación en CSV; el tipo lógico propuesto expresa la semántica y no constituye un DDL para una base de datos específica.

Los identificadores no se tratan como medidas. Los códigos FIPS y las horas conservan su representación textual para preservar ceros iniciales. Las horas son locales y no constituyen instantes UTC. El formato observado de `FlightDate` se contrasta con el formato descrito por el README en el informe de calidad.

Una ausencia corresponde a una cadena vacía o compuesta solo por espacios. Los marcadores textuales como `NA`, `NULL` o `NaN` se cuantifican por separado y no se convierten automáticamente. Los porcentajes siguientes utilizan como denominador los 34,128,132 registros con estructura válida; los registros de estructura inválida, si existen, se informan por separado.

## Catálogo de campos

| Campo | Descripción | Tipo lógico propuesto | Unidad | Ausentes | % ausencia |
| --- | --- | --- | --- | --- | --- |
| `Year` | Año de la operación. | Entero / identificador | no corresponde | 0 | 0.0000% |
| `Quarter` | Trimestre calendario, de 1 a 4. | Entero / identificador | no corresponde | 0 | 0.0000% |
| `Month` | Mes calendario, de 1 a 12. | Entero / identificador | no corresponde | 0 | 0.0000% |
| `DayofMonth` | Día del mes. | Entero / identificador | no corresponde | 0 | 0.0000% |
| `DayOfWeek` | Día de la semana; su correspondencia se contrasta con la fecha. | Entero / identificador | no corresponde | 0 | 0.0000% |
| `FlightDate` | Fecha del vuelo. | Fecha | no corresponde | 0 | 0.0000% |
| `Reporting_Airline` | Código único de la aerolínea informante; permite diferenciar reutilizaciones históricas mediante sufijos. | Texto | no corresponde | 0 | 0.0000% |
| `DOT_ID_Reporting_Airline` | Identificador DOT de la aerolínea que informa bajo un mismo certificado. | Entero / identificador | no corresponde | 0 | 0.0000% |
| `IATA_CODE_Reporting_Airline` | Código IATA de la aerolínea; puede reutilizarse a lo largo del tiempo. | Texto | no corresponde | 0 | 0.0000% |
| `Tail_Number` | Matrícula de la aeronave. | Texto | no corresponde | 95,745 | 0.2805% |
| `Flight_Number_Reporting_Airline` | Número de vuelo informado por la aerolínea; no es único por sí solo. | Entero / identificador | no corresponde | 0 | 0.0000% |
| `OriginAirportID` | Identificador DOT del aeropuerto de origen, adecuado para seguimiento entre años. | Entero / identificador | no corresponde | 0 | 0.0000% |
| `OriginAirportSeqID` | Identificador de la versión temporal de los atributos del aeropuerto de origen. | Entero / identificador | no corresponde | 0 | 0.0000% |
| `OriginCityMarketID` | Identificador del mercado urbano del aeropuerto de origen. | Entero / identificador | no corresponde | 0 | 0.0000% |
| `Origin` | Código del aeropuerto de origen. | Texto | no corresponde | 0 | 0.0000% |
| `OriginCityName` | Nombre de la ciudad del aeropuerto de origen. | Texto | no corresponde | 0 | 0.0000% |
| `OriginState` | Código del estado del aeropuerto de origen. | Texto | no corresponde | 0 | 0.0000% |
| `OriginStateFips` | Código FIPS del estado de origen; se conserva como texto para mantener ceros iniciales. | Texto | no corresponde | 0 | 0.0000% |
| `OriginStateName` | Nombre del estado del aeropuerto de origen. | Texto | no corresponde | 0 | 0.0000% |
| `OriginWac` | Código de área mundial del aeropuerto de origen. | Entero / identificador | no corresponde | 0 | 0.0000% |
| `DestAirportID` | Identificador DOT del aeropuerto de destino, adecuado para seguimiento entre años. | Entero / identificador | no corresponde | 0 | 0.0000% |
| `DestAirportSeqID` | Identificador de la versión temporal de los atributos del aeropuerto de destino. | Entero / identificador | no corresponde | 0 | 0.0000% |
| `DestCityMarketID` | Identificador del mercado urbano del aeropuerto de destino. | Entero / identificador | no corresponde | 0 | 0.0000% |
| `Dest` | Código del aeropuerto de destino. | Texto | no corresponde | 0 | 0.0000% |
| `DestCityName` | Nombre de la ciudad del aeropuerto de destino. | Texto | no corresponde | 0 | 0.0000% |
| `DestState` | Código del estado del aeropuerto de destino. | Texto | no corresponde | 0 | 0.0000% |
| `DestStateFips` | Código FIPS del estado de destino; se conserva como texto para mantener ceros iniciales. | Texto | no corresponde | 0 | 0.0000% |
| `DestStateName` | Nombre del estado del aeropuerto de destino. | Texto | no corresponde | 0 | 0.0000% |
| `DestWac` | Código de área mundial del aeropuerto de destino. | Entero / identificador | no corresponde | 0 | 0.0000% |
| `CRSDepTime` | Hora local programada de salida. | Texto HHMM local | hora local HHMM, sin zona ni fecha completa | 1 | 0.0000% |
| `DepTime` | Hora local real de salida. | Texto HHMM local | hora local HHMM, sin zona ni fecha completa | 547,270 | 1.6036% |
| `DepDelay` | Diferencia entre salida real y programada; conserva valores negativos para salidas anticipadas. | Decimal | minutos | 547,279 | 1.6036% |
| `DepDelayMinutes` | Demora de salida; las salidas anticipadas se representan con cero. | Decimal | minutos | 547,279 | 1.6036% |
| `DepDel15` | Indicador de demora de salida de 15 minutos o más. | Indicador 0/1 | no corresponde | 547,279 | 1.6036% |
| `DepartureDelayGroups` | Grupo de demora de salida en intervalos de 15 minutos, con grupos extremos. | Entero / identificador | no corresponde | 547,279 | 1.6036% |
| `DepTimeBlk` | Bloque horario de la salida programada. | Texto | no corresponde | 1 | 0.0000% |
| `TaxiOut` | Tiempo de rodaje de salida. | Decimal | minutos | 563,167 | 1.6502% |
| `WheelsOff` | Hora local de despegue. | Texto HHMM local | hora local HHMM, sin zona ni fecha completa | 563,167 | 1.6502% |
| `WheelsOn` | Hora local de aterrizaje. | Texto HHMM local | hora local HHMM, sin zona ni fecha completa | 582,642 | 1.7072% |
| `TaxiIn` | Tiempo de rodaje de llegada. | Decimal | minutos | 582,642 | 1.7072% |
| `CRSArrTime` | Hora local programada de llegada. | Texto HHMM local | hora local HHMM, sin zona ni fecha completa | 2 | 0.0000% |
| `ArrTime` | Hora local real de llegada. | Texto HHMM local | hora local HHMM, sin zona ni fecha completa | 582,642 | 1.7072% |
| `ArrDelay` | Diferencia entre llegada real y programada; conserva valores negativos para llegadas anticipadas. | Decimal | minutos | 648,163 | 1.8992% |
| `ArrDelayMinutes` | Demora de llegada; las llegadas anticipadas se representan con cero. | Decimal | minutos | 648,163 | 1.8992% |
| `ArrDel15` | Indicador de demora de llegada de 15 minutos o más. | Indicador 0/1 | no corresponde | 648,163 | 1.8992% |
| `ArrivalDelayGroups` | Grupo de demora de llegada en intervalos de 15 minutos, con grupos extremos. | Entero / identificador | no corresponde | 648,163 | 1.8992% |
| `ArrTimeBlk` | Bloque horario de la llegada programada. | Texto | no corresponde | 2 | 0.0000% |
| `Cancelled` | Indicador de vuelo cancelado. | Indicador 0/1 | no corresponde | 0 | 0.0000% |
| `CancellationCode` | Código del motivo de cancelación; las etiquetas requieren un catálogo de referencia. | Texto | no corresponde | 33,559,412 | 98.3336% |
| `Diverted` | Indicador de vuelo desviado. | Indicador 0/1 | no corresponde | 0 | 0.0000% |
| `CRSElapsedTime` | Duración programada del vuelo. | Decimal | minutos | 22 | 0.0001% |
| `ActualElapsedTime` | Duración real del vuelo; el README señala su ausencia en vuelos desviados. | Decimal | minutos | 648,163 | 1.8992% |
| `AirTime` | Tiempo en vuelo. | Decimal | minutos | 648,163 | 1.8992% |
| `Flights` | Número de vuelos representados por el registro. | Decimal | no corresponde | 0 | 0.0000% |
| `Distance` | Distancia entre los aeropuertos de origen y destino. | Decimal | millas | 0 | 0.0000% |
| `DistanceGroup` | Grupo de distancia del segmento en intervalos de 250 millas. | Entero / identificador | no corresponde | 0 | 0.0000% |
| `CarrierDelay` | Minutos de demora atribuidos a la aerolínea. | Decimal | minutos | 27,710,092 | 81.1943% |
| `WeatherDelay` | Minutos de demora atribuidos al clima; no constituye una observación meteorológica externa. | Decimal | minutos | 27,710,092 | 81.1943% |
| `NASDelay` | Minutos de demora atribuidos al sistema nacional del espacio aéreo. | Decimal | minutos | 27,710,092 | 81.1943% |
| `SecurityDelay` | Minutos de demora atribuidos a seguridad. | Decimal | minutos | 27,710,092 | 81.1943% |
| `LateAircraftDelay` | Minutos de demora atribuidos a la llegada tardía de la aeronave. | Decimal | minutos | 27,710,092 | 81.1943% |
| `FirstDepTime` | Primera hora de salida de puerta en el aeropuerto de origen. | Texto HHMM local | hora local HHMM, sin zona ni fecha completa | 33,928,640 | 99.4155% |
| `TotalAddGTime` | Tiempo total adicional fuera de puerta en retornos a puerta o vuelos cancelados. | Decimal | minutos | 33,928,643 | 99.4155% |
| `LongestAddGTime` | Mayor tiempo adicional fuera de puerta en retornos a puerta o vuelos cancelados. | Decimal | minutos | 33,928,643 | 99.4155% |
| `DivAirportLandings` | Número de aterrizajes en aeropuertos de desvío. | Entero / identificador | no corresponde | 0 | 0.0000% |
| `DivReachedDest` | Indicador de llegada al destino programado después de un desvío. | Indicador 0/1 | no corresponde | 34,048,689 | 99.7672% |
| `DivActualElapsedTime` | Duración del vuelo desviado que alcanza el destino programado. | Decimal | minutos | 34,062,611 | 99.8080% |
| `DivArrDelay` | Diferencia entre llegada programada y real del vuelo desviado que alcanza el destino. | Decimal | minutos | 34,062,611 | 99.8080% |
| `DivDistance` | Distancia entre el destino programado y el aeropuerto final de desvío; cero si se alcanza el destino programado. | Decimal | millas | 34,048,699 | 99.7673% |
| `Div1Airport` | Código del aeropuerto en la escala de desvío 1. | Texto | no corresponde | 34,043,136 | 99.7510% |
| `Div1AirportID` | Identificador DOT del aeropuerto en la escala de desvío 1. | Entero / identificador | no corresponde | 34,043,137 | 99.7510% |
| `Div1AirportSeqID` | Identificador temporal del aeropuerto en la escala de desvío 1. | Entero / identificador | no corresponde | 34,043,137 | 99.7510% |
| `Div1WheelsOn` | Hora local de aterrizaje en la escala de desvío 1. | Texto HHMM local | hora local HHMM, sin zona ni fecha completa | 34,043,136 | 99.7510% |
| `Div1TotalGTime` | Tiempo total en tierra en la escala de desvío 1. | Decimal | minutos | 34,043,136 | 99.7510% |
| `Div1LongestGTime` | Mayor tiempo en tierra en la escala de desvío 1. | Decimal | minutos | 34,043,136 | 99.7510% |
| `Div1WheelsOff` | Hora local de despegue en la escala de desvío 1. | Texto HHMM local | hora local HHMM, sin zona ni fecha completa | 34,061,944 | 99.8061% |
| `Div1TailNum` | Matrícula de la aeronave en la escala de desvío 1. | Texto | no corresponde | 34,061,944 | 99.8061% |
| `Div2Airport` | Código del aeropuerto en la escala de desvío 2. | Texto | no corresponde | 34,127,229 | 99.9974% |
| `Div2AirportID` | Identificador DOT del aeropuerto en la escala de desvío 2. | Entero / identificador | no corresponde | 34,127,228 | 99.9974% |
| `Div2AirportSeqID` | Identificador temporal del aeropuerto en la escala de desvío 2. | Entero / identificador | no corresponde | 34,127,228 | 99.9974% |
| `Div2WheelsOn` | Hora local de aterrizaje en la escala de desvío 2. | Texto HHMM local | hora local HHMM, sin zona ni fecha completa | 34,127,229 | 99.9974% |
| `Div2TotalGTime` | Tiempo total en tierra en la escala de desvío 2. | Decimal | minutos | 34,127,229 | 99.9974% |
| `Div2LongestGTime` | Mayor tiempo en tierra en la escala de desvío 2. | Decimal | minutos | 34,127,229 | 99.9974% |
| `Div2WheelsOff` | Hora local de despegue en la escala de desvío 2. | Texto HHMM local | hora local HHMM, sin zona ni fecha completa | 34,127,886 | 99.9993% |
| `Div2TailNum` | Matrícula de la aeronave en la escala de desvío 2. | Texto | no corresponde | 34,127,886 | 99.9993% |
| `Div3Airport` | Código del aeropuerto en la escala de desvío 3. | Texto | no corresponde | 34,128,121 | 100.0000% |
| `Div3AirportID` | Identificador DOT del aeropuerto en la escala de desvío 3. | Entero / identificador | no corresponde | 34,128,121 | 100.0000% |
| `Div3AirportSeqID` | Identificador temporal del aeropuerto en la escala de desvío 3. | Entero / identificador | no corresponde | 34,128,121 | 100.0000% |
| `Div3WheelsOn` | Hora local de aterrizaje en la escala de desvío 3. | Texto HHMM local | hora local HHMM, sin zona ni fecha completa | 34,128,121 | 100.0000% |
| `Div3TotalGTime` | Tiempo total en tierra en la escala de desvío 3. | Decimal | minutos | 34,128,121 | 100.0000% |
| `Div3LongestGTime` | Mayor tiempo en tierra en la escala de desvío 3. | Decimal | minutos | 34,128,121 | 100.0000% |
| `Div3WheelsOff` | Hora local de despegue en la escala de desvío 3. | Texto HHMM local | hora local HHMM, sin zona ni fecha completa | 34,128,131 | 100.0000% |
| `Div3TailNum` | Matrícula de la aeronave en la escala de desvío 3. | Texto | no corresponde | 34,128,131 | 100.0000% |
| `Div4Airport` | Código del aeropuerto en la escala de desvío 4. | Texto | no corresponde | 34,128,132 | 100.0000% |
| `Div4AirportID` | Identificador DOT del aeropuerto en la escala de desvío 4. | Entero / identificador | no corresponde | 34,128,132 | 100.0000% |
| `Div4AirportSeqID` | Identificador temporal del aeropuerto en la escala de desvío 4. | Entero / identificador | no corresponde | 34,128,132 | 100.0000% |
| `Div4WheelsOn` | Hora local de aterrizaje en la escala de desvío 4. | Texto HHMM local | hora local HHMM, sin zona ni fecha completa | 34,128,132 | 100.0000% |
| `Div4TotalGTime` | Tiempo total en tierra en la escala de desvío 4. | Decimal | minutos | 34,128,132 | 100.0000% |
| `Div4LongestGTime` | Mayor tiempo en tierra en la escala de desvío 4. | Decimal | minutos | 34,128,132 | 100.0000% |
| `Div4WheelsOff` | Hora local de despegue en la escala de desvío 4. | Texto HHMM local | hora local HHMM, sin zona ni fecha completa | 34,128,132 | 100.0000% |
| `Div4TailNum` | Matrícula de la aeronave en la escala de desvío 4. | Texto | no corresponde | 34,128,132 | 100.0000% |
| `Div5Airport` | Código del aeropuerto en la escala de desvío 5. | Texto | no corresponde | 34,128,132 | 100.0000% |
| `Div5AirportID` | Identificador DOT del aeropuerto en la escala de desvío 5. | Entero / identificador | no corresponde | 34,128,132 | 100.0000% |
| `Div5AirportSeqID` | Identificador temporal del aeropuerto en la escala de desvío 5. | Entero / identificador | no corresponde | 34,128,132 | 100.0000% |
| `Div5WheelsOn` | Hora local de aterrizaje en la escala de desvío 5. | Texto HHMM local | hora local HHMM, sin zona ni fecha completa | 34,128,132 | 100.0000% |
| `Div5TotalGTime` | Tiempo total en tierra en la escala de desvío 5. | Decimal | minutos | 34,128,132 | 100.0000% |
| `Div5LongestGTime` | Mayor tiempo en tierra en la escala de desvío 5. | Decimal | minutos | 34,128,132 | 100.0000% |
| `Div5WheelsOff` | Hora local de despegue en la escala de desvío 5. | Texto HHMM local | hora local HHMM, sin zona ni fecha completa | 34,128,132 | 100.0000% |
| `Div5TailNum` | Matrícula de la aeronave en la escala de desvío 5. | Texto | no corresponde | 34,128,132 | 100.0000% |

## Claves, relaciones y contexto

La clave candidata comprende `FlightDate, Reporting_Airline, Flight_Number_Reporting_Airline, OriginAirportID, DestAirportID, CRSDepTime`. Se evalúa su completitud y repetición antes de considerarla una clave del conjunto final. `Reporting_Airline` y `DOT_ID_Reporting_Airline` permiten rastrear la aerolínea; el código IATA puede reutilizarse históricamente. `OriginAirportID` y `DestAirportID` identifican los aeropuertos; los campos Sequence ID representan versiones temporales de sus atributos. El número de vuelo por sí solo no identifica una operación.

Las relaciones propuestas con las futuras dimensiones corresponden a fecha, aerolínea y aeropuerto en sus papeles de origen y destino. Las PK/FK físicas, las cardinalidades efectivas y las vigencias de las dimensiones no se declaran implementadas en esta entrega. Su definición se contrastará con el esquema que construya el equipo.

Las ausencias se interpretan según cancelaciones, desvíos y aplicación de campos excepcionales. La falta de `ArrDelay` y `ActualElapsedTime` en vuelos desviados se encuentra descrita explícitamente en el README. Los campos de desvíos y retorno a puerta no requieren completitud global. Las causas de demora requieren confirmar su condición de reporte antes de establecer una regla obligatoria de presencia.

## Versión tabular ampliada

[diccionario_datos.csv](../resultados/diagnostico_68_meses/diccionario_datos.csv) incorpora categoría, descripción original, tipo observado, tipo lógico, unidad, política de ausencias, disponibilidad temporal, relación con objetivos y cardinalidad. [perfil_por_archivo.csv](../resultados/diagnostico_68_meses/perfil_por_archivo.csv) permite revisar diferencias entre años. La columna adicional sin nombre se perfila en el diagnóstico, pero no se presenta como un campo semántico documentado por BTS.
