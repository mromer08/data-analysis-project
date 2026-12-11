# Calendario federal y catálogos externos

## 1. Calendario de festivos (P08, DC15)

**Fuente y reglas.** `1-data-administrator/metadatos/reglas_calendario_festivos.csv` (contrato v1.1), que fija los once eventos federales nacionales según OPM (https://www.opm.gov/policy-data-oversight/pay-leave/federal-holidays/) y 5 U.S.C. 6103: Año Nuevo, Martin Luther King Jr., Washington, Memorial, **Juneteenth (desde 2021)**, Independencia, Trabajo, Colón, Veteranos, Acción de Gracias y Navidad. Quedan fuera los festivos estatales y locales, los cierres extraordinarios y la toma de posesión.

**Implementación** (`bts_etl/referencias.py`, versión `CAL-1.1`):
- `ref.festivo_evento`: una fila por evento y año nominal, con `fecha_nominal`, `fecha_observada`, regla, fuente y versión (112 eventos).
  - Las fechas fijas que caen en sábado se observan el viernes anterior; las que caen en domingo, el lunes siguiente.
  - Las fechas móviles se calculan como «n-ésimo / último día de la semana del mes».
  - Se genera Año Nuevo 2022 porque su observancia cae el **31/12/2021**. Año Nuevo 2011 (sábado) se observó el 31/12/2010, fuera del periodo.
- `ref.calendario_dia`: una fila por fecha (01/12/2010–31/01/2022) con año, trimestre, mes, día, día ISO, semana y año ISO, fin de semana, `es_festivo_nominal`, `es_festivo_observado` y nombres agregados.
  - Las banderas son **NULL fuera de la cobertura validada** (2011–2021) y FALSE dentro de ella si no hay coincidencia.
  - Si dos eventos coincidieran en una fecha, sus nombres se agregan en la misma fila: la unión es 1:1 por fecha y no multiplica vuelos.
- `curado.vuelo` y `dw.dim_fecha` se unen por `FlightDate` (PK de `ref.calendario_dia`). `es_dia_festivo` es alias de la fecha **observada**, como fija el contrato.

**Casos de prueba** (`tests/test_v3_unitarias.py::TestCalendario`, `CG18`):
- MLK 17/01/2011, Memorial 30/05/2011, Labor 07/09/2020, Columbus 14/10/2019 y Thanksgiving 25/11/2021.
- Juneteenth 2021: nominal el 19/06 (sábado) y observado el 18/06. Independencia 2021: observada el 05/07.
- Año Nuevo 2022: observado el 31/12/2021.
- Festivos observados por año: 9 en 2011, 10 en 2012–2020 y 12 en 2021.
- El 01/01/2021 es la semana ISO 53 de 2020.

## 2. Catálogos BTS (Get Lookup Table + Master Coordinate)

**Fuente:** `2-bi-analyst/catalogos/raw` (descarga del BI del 11/12/2026, sin filtrar), con `manifiesto_catalogos.json`. Data Engineering **recalcula el SHA-256 de los 20 archivos** antes de cargar; si uno difiere, la carga aborta. La versión del conjunto (`version_catalogos`) es el SHA-256 del manifiesto. No se usan como fuente única los catálogos filtrados por el BI (`catalogos/grupo3`): la cobertura se determina con los 132 CSV.

| Tabla | Contenido | Control |
|---|---|---|
| `ref.catalogo_archivo` | Procedencia: archivo, URL, filas, bytes, SHA-256 verificado | Filas cargadas = filas del manifiesto |
| `ref.lookup` | 19 tablas Code/Description, una fila por línea (L_CARRIER_HISTORY repite códigos) | Ídem |
| `ref.master_cord` | T_MASTER_CORD: 20.303 versiones de aeropuerto con vigencias, coordenadas y offset | PK `AIRPORT_SEQ_ID` (unicidad verificada al cargar) |
| `ref.carrier_tramo` | Tramos «Nombre (AAAA - AAAA)» de L_CARRIER_HISTORY interpretados | Toda línea debe interpretarse |
| `ref.convencion_aerolinea` | Tipo de operador y grupo corporativo (convención del BI) | — |

Codificación: los catálogos mezclan UTF-8 y Windows-1252 (L_AIRPORT); `leer_texto` detecta y registra la codificación sin perder caracteres.

### Uso en el modelo
- **Aerolínea (SCD2).** La clave natural es `DOT_ID + código` (el código se reutiliza: OH Comair → PSA, XE ExpressJet → JSX). Cada tramo de L_CARRIER_HISTORY da una versión con la vigencia **anual que publica el catálogo**.
  - En los años en que dos tramos del mismo código se superponen (p. ej. EV 2019, 9E 2013), los vuelos se asignan a una versión explícita de **año de transición**, que muestra ambos nombres. No se inventa una fecha de cambio que el catálogo no publica.
  - `EXCLUDE USING gist` garantiza que no haya solapes. `nombre_actual` (tipo 1) es el último tramo iniciado dentro del periodo de estudio, para que una reasignación posterior a 2021 no rotule la historia.
- **Aeropuerto (SCD2).** Una fila por `AirportSeqID` con `AIRPORT_START_DATE` y `AIRPORT_THRU_DATE`. El vuelo usa la versión exacta de su `OriginAirportSeqID` o `DestAirportSeqID`. Los mapas agrupan por `airport_id` y usan los atributos tipo 1 de la versión vigente (`lat_long`, `etiqueta_aeropuerto`). Nunca se une por el código IATA, que es reutilizable.
- **Bloques, grupos de retraso, distancia y cancelación.** L_DEPARRBLK, L_ONTIME_DELAY_GROUPS, L_DISTANCE_GROUP_250 y L_CANCELLATION, más los miembros -1 (desconocido) y -99 (no evaluable).

### Interpretación de códigos especiales (RD10, documento 17 del DA)
- **CancellationCode = D → «Seguridad».** Desde la orientación de DOT del 17/04/2020 incluye cancelaciones vinculadas a acciones gubernamentales contra el COVID-19. No equivale a «COVID» en todos los casos. El código se conserva y `dim_estado_vuelo.nota` documenta el contexto; `CG11` publica los conteos de D por año.
- **DivAirportLandings = 9 → retorno aéreo al origen con cancelación final, no nueve aterrizajes.**
  - `indicador_retorno_aereo_cancelado` = TRUE.
  - `conteo_aterrizajes_desvio` = NULL para el 9 y conserva el valor original para 0–5.
  - `fact_desvio_aterrizaje` cuenta los aterrizajes con las filas Div1–Div3 informadas, nunca con el código.
