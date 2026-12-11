# Especificación de datos para el modelado predictivo

**Para:** Data Engineering (ETL) y Data Administrator
**De:** Data Analyst 2 – Predictivo
**Fuente de verdad:** `scripts/01_extract_to_parquet.py` y `scripts/03_build_features.py`. Si este documento y el código difieren, manda el código.

## 1. Las 48 columnas seleccionadas

La lista completa, con categoría BTS, tipo y uso en el modelo, está en **`docs/columnas_seleccionadas.csv`**. Resumen por uso:

| Uso en el modelo | Cant. | Columnas |
|---|---|---|
| Objetivo | 1 | `ArrDel15` |
| Predictor directo | 8 | `Month`, `DayofMonth`, `DayOfWeek`, `Reporting_Airline`, `Origin`, `Dest`, `CRSElapsedTime`, `Distance` |
| Base de variables derivadas | 4 | `FlightDate`, `Tail_Number`, `CRSDepTime`, `CRSArrTime` |
| Filtro | 3 | `Year` (partición), `Cancelled`, `Diverted` |
| Excluida por fuga de información | 20 | `DepTime`, `DepDelay`, `DepDelayMinutes`, `DepDel15`, `TaxiOut`, `TaxiIn`, `ArrTime`, `ArrDelay`, `ArrDelayMinutes`, `ActualElapsedTime`, `AirTime`, `CancellationCode`, las 5 causas de retraso (`*Delay`) y las 3 de *gate return* |
| No usada en el modelo (sí sirve al dashboard o al EDA) | 12 | identificadores, nombres de ciudad o estado, `Quarter`, `DepTimeBlk`, `ArrTimeBlk`, `DistanceGroup` |

Las 20 columnas "excluidas por fuga" **sí deben quedar en el dataset limpio**: el EDA y el dashboard las necesitan. Solo el modelo no las usa, porque se conocen después de que el vuelo sale o llega.

Formato de las horas: `CRSDepTime`, `CRSArrTime`, `DepTime`, `ArrTime` y `FirstDepTime` vienen como `hhmm` en hora local del aeropuerto. Las guardé como entero (`0910` → `910`). BTS usa `2400` para medianoche.

## 2. Variables del modelo

**Total: 18 predictores**, 14 numéricos y 4 categóricos, más el objetivo.

### Predictores directos (8)
`Month`, `DayofMonth`, `DayOfWeek`, `CRSElapsedTime`, `Distance` (numéricos) y `Reporting_Airline`, `Origin`, `Dest` (categóricos).

### Variables derivadas (10)

| Variable | Definición exacta | Se calcula sobre |
|---|---|---|
| `dep_hour` | `(CRSDepTime // 100) % 24` (2400 → 0) | cada vuelo |
| `arr_hour` | `(CRSArrTime // 100) % 24` | cada vuelo |
| `week` | semana ISO de `FlightDate` (1–53) | cada vuelo |
| `dias_a_feriado` | días hasta el feriado federal de EE. UU. más cercano, antes o después (valor absoluto), con tope de 15. Calendario: `pandas.tseries.holiday.USFederalHolidayCalendar` | cada vuelo |
| `route` | `Origin + "-" + Dest` (categórica) | cada vuelo |
| `origin_dep_hour_n` | n.º de vuelos programados con el mismo (`FlightDate`, `Origin`, `dep_hour`) | **todos los vuelos programados** |
| `dest_arr_hour_n` | n.º de vuelos programados con el mismo (`FlightDate`, `Dest`, `arr_hour`) | **todos los vuelos programados** |
| `origin_day_n` | n.º de vuelos programados con el mismo (`FlightDate`, `Origin`) | **todos los vuelos programados** |
| `tail_leg` | orden del vuelo dentro de (`FlightDate`, `Tail_Number`), ordenado por `CRSDepTime` (orden estable), empezando en 1 y con tope de 20. Vale 0 si no hay matrícula (nula o vacía) | **todos los vuelos programados** |
| `tail_legs_day` | n.º de vuelos con el mismo (`FlightDate`, `Tail_Number`), con tope de 20. Vale 0 si no hay matrícula | **todos los vuelos programados** |

**Importante para el ETL:** las cinco variables de congestión y de rotación se calculan **antes** de quitar los cancelados y desviados. La programación se conoce de antemano, así que un vuelo cancelado también ocupaba un lugar en el horario del aeropuerto. Por eso el dataset limpio **debe conservar los vuelos cancelados y desviados**, marcados con su columna, no eliminados.

Supuesto documentado: `tail_leg` asume que la matrícula asignada se conoce el día del vuelo. Sin las dos variables de rotación, el mejor modelo baja de ROC-AUC 0,659 a 0,652 (ver `resultados/ablation_tail_features.csv`).

## 3. Filtros, en este orden

| # | Filtro | Filas afectadas (2011–2021) |
|---|---|---|
| 1 | Excluir vuelos con `CRSDepTime`, `CRSArrTime` o `CRSElapsedTime` nulos (sin horario programado completo) | 186 |
| 2 | *(Calcular aquí las variables derivadas de la sección 2)* | — |
| 3 | Población del modelo: `Cancelled = 0` y `Diverted = 0` | 1.447.115 excluidos: 1.291.661 cancelados más 155.467 desviados, menos 13 que tienen ambas marcas |
| 4 | `ArrDel15` no nulo | 353 excluidos (350 son de 2018) |
| 5 | Partición temporal y muestreo (ver abajo) | — |

**Claves repetidas:** esta versión del modelo no aplicó ninguna regla sobre las 4 claves repetidas. El contrato del Data Administrator v1.1 las deja **fuera de B y R** (motivo `identidad_no_conciliada`), y la próxima corrida lo aplicará.

**Estados contradictorios:** 13 vuelos de 2017 tienen `Cancelled = 1` y `Diverted = 1` al mismo tiempo. El contrato los clasifica como `contradictorio` y los deja fuera de B (motivo `estado_compuesto`). Todos son de VX o F9, por ejemplo VX 801 SFO→PSP del 2017-03-30. Para el modelo no importan, porque el filtro 3 los excluye igual.

**Relación con la población R del contrato v1.1** (`1-data-administrator/docs/08_poblaciones_kpis_variables.md`), verificada sobre los 132 meses:

| Conjunto | Registros |
|---|---|
| R según el contrato v1.1 | 65.347.021 |
| R con horario programado completo (población correcta para el modelo) | 65.347.019 |
| Población usada en esta versión del modelo | 65.347.023 |

La diferencia es de 6 registros: la población usada incluye 4 filas de claves repetidas (2017 y 2018) que el contrato excluye, y no incluye 2 registros de R sin horario completo (2011 y 2012). **Efecto en los resultados:** solo 1 de esas 4 filas quedó en la muestra de entrenamiento, que tiene 3,2 millones de filas. Validación (2019), prueba (2021) y robustez (2020) no contienen ninguna, así que sus métricas ya corresponden exactamente a la población del contrato.

**Regla para las próximas corridas:** población del modelo = `elegible_R` **y** horario programado completo. Los filtros 3 y 4 quedan contenidos en R.

### Conteos de control por año (para cuadrar el ETL)

| Año | Total BTS | Sin horario | Cancelados | Desviados | ArrDel15 nulo* | **Población modelo** | % retraso |
|---|---|---|---|---|---|---|---|
| 2011 | 6.085.281 | 3 | 115.976 | 14.399 | 0 | 5.954.903 | 18,64 |
| 2012 | 6.096.762 | 2 | 78.862 | 12.519 | 0 | 6.005.379 | 16,90 |
| 2013 | 6.369.482 | 5 | 96.009 | 14.158 | 0 | 6.259.310 | 20,28 |
| 2014 | 5.819.811 | 6 | 126.980 | 14.447 | 0 | 5.678.378 | 21,85 |
| 2015 | 5.819.079 | 6 | 89.879 | 15.186 | 0 | 5.714.008 | 18,61 |
| 2016 | 5.617.658 | 6 | 65.855 | 13.652 | 0 | 5.538.145 | 17,41 |
| 2017 | 5.674.621 | 7 | 82.686 | 12.530 | 1 | 5.579.410 | 18,45 |
| 2018 | 7.206.195 | 10 | 116.536 | 17.835 | 350 | 7.071.464 | 19,12 |
| 2019 | 7.422.037 | 135 | 134.790 | 18.880 | 0 | 7.268.232 | 19,11 |
| 2020 | 4.688.354 | 5 | 281.029 | 7.744 | 1 | 4.399.575 | 9,82 |
| 2021 | 5.995.397 | 1 | 103.059 | 14.117 | 1 | 5.878.219 | 17,19 |
| **Total** | **66.794.677** | **186** | **1.291.661** | **155.467** | **353** | **65.347.023** | |

\* Entre los vuelos operados, es decir, ni cancelados ni desviados. Las columnas de cancelados y desviados se cuentan después de quitar los vuelos sin horario, y se superponen en 13 vuelos de 2017. Por eso Total − Sin horario − Cancelados − Desviados − Nulos + 13 = Población.

### Particiones

| Partición | Años | Filas | Muestreo |
|---|---|---|---|
| Entrenamiento | 2011–2018 | 3.200.000 | 400.000 por año, aleatorio sin reemplazo, semilla 42 |
| Validación | 2019 | 600.000 | aleatorio, misma secuencia de semilla |
| Prueba | 2021 | 5.878.219 | año completo |
| Robustez | 2020 | 4.399.575 | año completo |

## 4. Lo que necesito del dataset limpio

1. **Granularidad vuelo a vuelo**, con al menos las 16 columnas que usa el modelo: `Year`, `Month`, `DayofMonth`, `DayOfWeek`, `FlightDate`, `Reporting_Airline`, `Tail_Number`, `Origin`, `Dest`, `CRSDepTime`, `CRSArrTime`, `CRSElapsedTime`, `Distance`, `Cancelled`, `Diverted`, `ArrDel15`.
2. **Conservar los cancelados y desviados**, por lo explicado en la sección 2.
3. `ArrDel15` tal como lo publica BTS, sin recalcularlo.
4. Las banderas `elegible_B`, `elegible_R` y `motivos_exclusion` del contrato del Data Administrator, para filtrar la población sin recalcular reglas.
5. Formato: Parquet particionado por año, o tabla en la base de datos. Me adapto a cualquiera de los dos.

Propuesta de división del trabajo: el ETL calcula las derivadas genéricas que pide el enunciado (semana, trimestre, feriado, `dep_hour`). Las específicas del modelo (congestión y rotación) quedan en `03_build_features.py`, que leería desde el dataset limpio. Así cada definición vive en un solo lugar. Si prefieren calcularlas también en el ETL, las definiciones de la sección 2 son exactas.
