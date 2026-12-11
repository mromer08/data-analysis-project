# Normalización de zonas horarias (P09 del contrato; requisito del enunciado)

## Problema
BTS publica `CRSDepTime`, `DepTime`, `CRSArrTime`, `ArrTime`, `WheelsOff`, `WheelsOn` y `FirstDepTime` como **HHMM en hora local del aeropuerto correspondiente**, y solo la fecha de salida (`FlightDate`). Origen y destino pueden estar en zonas distintas (incluidos Hawái, Alaska, Puerto Rico, Guam y Samoa), con o sin horario de verano, y la llegada puede caer en otra fecha. Un desplazamiento UTC fijo no representa el histórico (DST cambia dos veces al año; Arizona y Hawái no lo aplican).

## Solución implementada
1. **Zona IANA por aeropuerto estable** (`ref.aeropuerto_zona`, `bts_etl.referencias.asignar_zona`). Se parte del offset **estándar** publicado por BTS en Master Coordinate (`UTC_LOCAL_TIME_VARIATION`) y del estado, con excepciones explícitas: Arizona → `America/Phoenix` (sin DST), Indiana, Kentucky y Michigan orientales, Idaho de montaña → `America/Boise`, Aleutianas → `America/Adak`, Islas Vírgenes, Guam, Saipán y Samoa por código.
   - **Verificación 1 (catálogo):** el offset estándar de la zona IANA el 15/01/2011 debe ser igual al offset de Master Coordinate para todos los aeropuertos (control `CG19`; la carga aborta si no).
   - **Verificación 2 (catálogo):** un aeropuerto con versiones de offset distintas dentro de 2011–2021 no recibe zona (`offsets_multiples_en_periodo`).
2. **Base de reglas DST:** la de PostgreSQL (`AT TIME ZONE`), que incorpora la base IANA completa con su historia; las conversiones usan la regla vigente en cada fecha.
3. **Salida programada** (`curado.normalizar_programado`): `FlightDate + CRSDepTime` en la zona del origen.
   - `2400` se representa como las 00:00 del día siguiente (RD12); nunca se usa `0000` para ausencias.
   - **Hora inexistente** (salto de primavera, p. ej. 02:30 del 12/03/2017 en Nueva York) → `NULL`, estado `hora_inexistente_dst`.
   - **Hora ambigua** (otoño, p. ej. 01:30 del 05/11/2017): se prueban las dos interpretaciones y se acepta la única que reproduce la llegada programada (`ambigua_dst_resuelta`); si ninguna o ambas lo hacen → `NULL` (`ambigua_dst_no_resuelta`).
4. **Llegada programada:** `salida_UTC + CRSElapsedTime` (solo si > 0, RD06). Se acepta únicamente si, expresada en la zona del destino, **reproduce el `CRSArrTime` publicado** (`resuelta_por_duracion`). Así la fecha de llegada (cruce de medianoche, cambio de zona) se deduce con evidencia: sin duración válida → `sin_duracion_valida`; si no reproduce → `incoherente_con_duracion`. **Nunca se inventa una fecha de llegada.**
5. **Horas reales UTC** (`curado.hora_real_utc`): `programada_UTC + DepDelay` (o `ArrDelay`); se aceptan solo si la hora local resultante reproduce `DepTime` (o `ArrTime`). Los desvíos sin `ArrDelay` quedan sin llegada real normalizada.
6. **Se conservan los HHMM originales** (`char(4)`) y las horas locales derivadas (`salida_programada_local`, `llegada_programada_local`), que son las que necesitan el EDA y el modelo (bloques horarios, `hora_salida_programada`).

## Por qué es correcto (validación empírica)
La llegada programada solo se acepta cuando la aritmética UTC con la zona IANA del origen, la duración programada y la zona IANA del destino **reproduce exactamente** el HHMM que BTS publicó. Una zona mal asignada, o un DST mal aplicado, produciría desajustes de ±60 minutos o más. En la PoC de enero de 2011 se resolvieron 494.399 de 494.400 llegadas (la restante no tiene duración válida). Las cifras de los 132 meses están en `CG08` y en `docs/17_RESULTADOS_Y_RENDIMIENTO.md`.

## Limitaciones declaradas
- La zona se asigna por aeropuerto para todo 2011–2021; un cambio de zona de un aeropuerto dentro del periodo no se modela (la verificación 2 lo detectaría).
- Las horas reales de rueda (`WheelsOff/On`) y de desvíos se conservan en HHMM local sin normalizar.
- La hora UTC no se usa en las claves ni en B/R: es un atributo analítico adicional.
