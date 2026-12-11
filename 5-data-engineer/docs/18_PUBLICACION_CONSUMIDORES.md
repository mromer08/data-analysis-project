# Salidas para los consumidores y publicación

Todas las salidas derivan de **la misma versión** de `curado.vuelo` y del modelo dimensional (versión de datos `BTS-OTP-2011-2021/3.0.0`, reglas `RD-1.1`). Cada archivo exportado queda en un manifiesto con filas, bytes y SHA-256.

## 1. Data Analyst descriptivo (Arturo)
| Elemento | Contenido |
|---|---|
| Vista SQL | `publica.v_vuelos_descriptivo` |
| Campos | Los **51 de `mapeo_descriptivo.csv`** con sus nombres de consumo (`fl_date`, `carrier_code`, `arr_delay_minutes`, …) |
| Derivadas comunes | `estado_vuelo`, `elegible_b`, `elegible_r`, `motivos_exclusion`, `categoria_retraso`, `severidad_retraso`, `retraso_total`, `indicador_puntualidad`, `causas_evaluables`, `retraso_total_causas`, `causa_principal`, calendario ISO y festivos, `ruta_dirigida`, `velocidad_implicita`, banderas de calidad, horas normalizadas |
| Nombre de aerolínea | `carrier_name`, desde L_UNIQUE_CARRIERS, como pidió el analista |
| Procedencia | `vuelo_id`, `periodo`, `registro_ordinal` |
| Parquet | `salidas/parquet/descriptivo/anio=AAAA/mes=MM/parte_AAAAMM.parquet` (zstd, *row groups* de 256.000 filas) |
| Lectura | `duckdb.sql("SELECT ... FROM read_parquet('salidas/parquet/descriptivo/**/*.parquet', hive_partitioning=true) WHERE anio = 2019")`: lee solo las columnas y particiones necesarias, sin cargar 66,8 M filas en memoria |

Poblaciones: volumen, cancelaciones y desvíos sobre `elegible_b`; puntualidad sobre `elegible_r`. El EDA existente (`../clean/**/*.parquet`) se adapta cambiando la variable `DATOS` a esta ruta. Las columnas de consumo coinciden con su mapeo.

## 2. Data Analyst predictivo (Luis)
| Elemento | Contenido |
|---|---|
| Vista SQL | `publica.v_vuelos_predictivo` |
| Columnas | Las **48 de `columnas_seleccionadas.csv`** con su nombre BTS exacto y su tipo Parquet (`Year` int16, `ArrDel15` original, HHMM como entero: 0910 → 910) |
| Las 16 mínimas | `Year`, `Month`, `DayofMonth`, `DayOfWeek`, `FlightDate`, `Reporting_Airline`, `Tail_Number`, `Origin`, `Dest`, `CRSDepTime`, `CRSArrTime`, `CRSElapsedTime`, `Distance`, `Cancelled`, `Diverted`, `ArrDel15` |
| Banderas | `elegible_B`, `elegible_R`, `motivos_exclusion`, `horario_programado_completo` (población del modelo = `elegible_R` y horario completo) |
| Genéricas | `semana_iso`, `trimestre`, `es_dia_festivo`, `es_festivo_nominal`, `hora_salida_programada` (= `dep_hour`), `hora_llegada_programada` (= `arr_hour`), `crs_elapsed_time_an`, horas UTC |
| Parquet | `salidas/parquet/predictivo/anio=AAAA/parte_AAAAMM.parquet`: particionado por año, un archivo por mes, lectura selectiva por columnas y años |
| Conserva | Cancelados, desviados, matrícula, horarios locales, `ArrDel15` sin recalcular, 2020 completo y todo 2011–2021 |

**Separación de responsabilidades.** Las variables de congestión (`origin_dep_hour_n`, `dest_arr_hour_n`, `origin_day_n`) y de rotación (`tail_leg`, `tail_legs_day`), así como el muestreo, la partición, el preprocesamiento y el entrenamiento, quedan en `03_build_features.py` del analista. El dataset trae los insumos para calcularlas correctamente, antes de excluir cancelados y desviados. Las variables de calidad y de resultado del vuelo (horas reales, demoras, causas) no deben usarse como predictores anteriores a la salida.

## 3. BI Analyst (Fernando)
**Fuente de verdad: PostgreSQL.** El esquema `publica` contiene las vistas de rol de aeropuerto (`v_aeropuerto_origen` y `v_aeropuerto_destino`), `v_bi_ruta_mensual` (el agregado mes × aerolínea × ruta con atributos legibles) y las vistas de KPIs:
- `v_kpi_global`, `v_kpi_anual`, `v_kpi_mensual`, `v_kpi_periodo_comparacion`, `v_kpi_anual_aerolinea` y `v_kpi_anual_origen`, con K01–K10 y K12–K22;
- K16 en `v_kpi_causas_anual` y K11 en `v_kpi_mediana`.

Los KPIs se calculan siempre como cociente de sumas y devuelven NULL si el denominador es cero. Los KPIs K12–K22 llevan el sufijo `_propuesto` hasta su aceptación.

**Exportaciones** (`salidas/bi/`): todas las dimensiones, agregados y vistas de KPIs en **CSV UTF-8 comprimido (gzip)** y **Parquet**, con su `_manifiesto.json`.

**Agregados para filtros.** `agg_ruta_mensual` (grano del diseño BI) no tiene día de la semana, festivo, franja ni distancia. Para aplicar esos filtros de página se publica `agg_segmentos_mensual`: mes × aerolínea × aeropuerto de origen × día de la semana × festivo × franja × rango de distancia. Un filtro se aplica solo sobre el agregado que contiene su atributo; no se simula sobre un agregado que no lo tiene.

**Cuotas por causa.** `agg_causas_mensual` no repite un «total de la celda» en cada causa. El denominador de K16 es `SUM(minutos)` de las cinco causas del mismo filtro (igual a `SUM(retraso_total_causas)`), así que no se duplica.

### Looker Studio y PostgreSQL local: alternativas y limitaciones
| Alternativa | Viabilidad | Limitación |
|---|---|---|
| Conector PostgreSQL nativo de Looker Studio | No con la instancia local | Looker Studio se ejecuta en la nube de Google y necesita una IP pública accesible. Exponer PostgreSQL a Internet **no se hace sin autorización**: implica abrir puertos, TLS, usuarios de solo lectura y reglas de firewall. |
| Archivos CSV / Parquet exportados → carga manual en Looker Studio | Sí (inmediata) | Hay que republicar cuando cambie la versión. El límite de tamaño por archivo se cumple con los agregados, no con el detalle. |
| Google Sheets | Parcial | Límite de celdas: sirve para dimensiones y KPIs, no para `agg_ruta_mensual`. |
| BigQuery (sandbox) | Decisión de BI | Fernando puede cargar los CSV o Parquet exportados. **Data Engineering no implementa ni administra BigQuery.** El sandbox expira las tablas a los 60 días. |

Recomendación: publicar los agregados y dimensiones exportados (el volumen es publicable) y conservar el detalle en PostgreSQL para auditoría y validación SQL de los criterios de aceptación CA01–CA13.

## 4. Base común
`curado.vuelo` (66,79 M filas, 93 campos BTS de la base analítica, valores analíticos `*_an`, banderas, motivos, derivadas, horas normalizadas) es la versión limpia, documentada, reproducible y trazable. Se excluyen de consumo la columna física sin nombre y los 16 campos Div4/Div5 vacíos (RD13). El staging conserva los 109 campos.
