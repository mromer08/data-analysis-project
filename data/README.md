# Data Engineering — Datos para consumo (Grupo 3)

Este paquete trae los mismos datos que `Data_Engineering_Grupo_3.zip`, pero solo en Parquet y sin lo que no hace falta para analizar ni para construir el tablero, así que ocupa bastante menos. Cubre los 132 meses de 2011 a 2021 y las 66.794.677 operaciones, sin muestreos. Las reglas de negocio, las poblaciones y los resultados son los mismos: cada archivo se verificó contra el dataset definitivo y los conteos de control concilian mes a mes.

## Qué usa cada integrante

| Integrante | Carpeta | Contenido |
|---|---|---|
| Arturo (descriptivo) | `datos/descriptivo/` | 132 Parquet (`anio=`/`mes=`), 100 columnas: los 51 campos de consumo, las derivadas comunes, las banderas `elegible_b`, `elegible_r`, `elegible_s_propuesta_bi` y `motivos_exclusion`, y las horas en UTC |
| Luis (predictivo) | `datos/predictivo/` | 132 Parquet (`anio=`), 67 columnas: las 48 de `columnas_seleccionadas.csv`, `elegible_B`, `elegible_R`, `motivos_exclusion`, `horario_programado_completo` y las variables de calendario |
| Fernando (BI) | `datos/bi/` | Los 5 agregados, las 9 dimensiones y las 9 vistas de indicadores (incluida `v_bi_ruta_mensual`, ya unida con etiquetas, estado y coordenadas). Alcanza para todas las páginas del tablero y para los cortes que el mockup marca como ilustrativos |
| Manuel (verificación) | `datos/descriptivo/`, `datos/referencias/`, `conciliacion/`, `sql/` | Valores originales y banderas por fila, motivos de exclusión, calendario y zonas, conteos de control por periodo y SQL de referencia |
| Todos | `documentacion/`, `diccionarios/`, `manifiestos/` | Guías, diccionarios de datos, poblaciones e indicadores, reglas, limitaciones y SHA-256 de cada archivo |

El paquete es un único ZIP. Quien tenga poco espacio puede extraer solo su carpeta (por ejemplo, con 7-Zip o con `tar -xf Data_Engineering_Datos_Consumo.zip datos/predictivo`).

## Diferencias con el paquete completo

| Aspecto | Este paquete | `Data_Engineering_Grupo_3.zip` |
|---|---|---|
| Descriptivo y predictivo | Sin la columna `registro_ordinal`, que se reconstruye exactamente como `vuelo_id % 10000000` (la línea del CSV original), y con una codificación Parquet más compacta para `vuelo_id` y las fechas y horas. Los valores de todas las demás columnas son idénticos, comprobado archivo por archivo | Columnas completas |
| BI | Solo Parquet | Parquet y CSV.gz |
| `fact_vuelos` y `fact_desvio_aterrizaje` | No se incluyen (el tablero usa los agregados) | Incluidos |
| Código, Docker y SQL de creación | No se incluyen | Incluidos |

Si una herramienta no puede leer estos Parquet (por ejemplo, alguna versión antigua de Excel o Power Query), conviene usar los CSV.gz de BI del paquete completo. pyarrow, pandas, DuckDB, Spark y BigQuery los leen sin problemas.

## Poblaciones y KPIs

Las tres poblaciones están como banderas en cada fila; se filtran directamente con la bandera, sin separar los datos. B se cuenta siempre con su bandera y no restando motivos, porque los motivos se superponen. El detalle de denominadores, conteos de control y SQL de referencia está en `documentacion/poblaciones_e_indicadores.md`, `conciliacion/conteos_control_poblaciones_por_periodo.csv` y `sql/poblaciones_y_kpis_duckdb.sql`, que se ejecuta desde esta carpeta.

| Control 2011–2021 | Valor |
|---|---|
| Total / B / R / S (propuesta) | 66.794.677 / 66.794.655 / 65.347.021 / 65.502.198 |
| R con horario programado completo | 65.347.019 |
| K03 / K05 | 81,83 % / 1,93 % |

Los KPIs K01–K11 son los del contrato aprobado. S se usa como población, pero los indicadores que dependen de ella (K12–K13) y el resto de K12–K22 siguen pendientes de aceptación del equipo.

## Leer los datos

```python
import duckdb
duckdb.sql("""SELECT year, count(*) FILTER (WHERE elegible_r) AS n_r,
              100.0 * count(*) FILTER (WHERE elegible_r AND arr_delay < 15) / count(*) FILTER (WHERE elegible_r) AS k03
              FROM read_parquet('datos/descriptivo/**/*.parquet', hive_partitioning = true) GROUP BY 1 ORDER BY 1""").show()
```

Para el tablero, las guías están en `documentacion/guia_consumo_bi.md`; para el modelo predictivo, en `documentacion/datasets.md`, que también explica qué columnas no deben usarse como predictores y cómo convertir los tipos si hace falta. Antes de usar los archivos se pueden comprobar con `manifiestos/SHA256SUMS`.
