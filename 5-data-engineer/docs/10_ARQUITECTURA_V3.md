# Arquitectura de la implementación de Data Engineering (versión 3)

**Proyecto:** BTS Reporting Carrier On-Time Performance, enero 2011 – diciembre 2021 (Grupo 3).
**Rol:** Data Engineer. **Contratos de referencia:** Data Administrator v1.1, BI Analyst v1.0, especificaciones del Data Analyst predictivo (48 columnas) y descriptivo (51 campos).

## 1. Flujo general

```mermaid
flowchart LR
  RAW["RAW: 132 CSV mensuales<br/>(solo lectura, SHA-256)"] --> INV["Inventario y procedencia<br/>manifiesto_raw_132"]
  INV --> EXT["Extracción + validación estructural<br/>Python, 110 campos, Q01-Q15 / C01-C12"]
  EXT --> STGF["Staging en archivos<br/>staging_AAAAMM.csv.gz + _EXITO.json"]
  STGF -->|"SHA re-verificado + COPY<br/>1 transacción por mes"| STG[("staging.vuelos<br/>109 campos + linaje")]
  REF["Referencias<br/>catálogos BTS, calendario federal,<br/>zonas IANA"] --> CUR
  STG --> ID["Identidad global<br/>copias exactas / claves repetidas"] --> CUR[("curado.vuelo<br/>RD01-RD14, B/R/S, derivadas, UTC")]
  CUR --> DIM[("dw.dim_*<br/>SCD2, miembro -1")]
  CUR --> FACT[("dw.fact_vuelos<br/>dw.fact_desvio_aterrizaje")]
  DIM --> FACT --> AGG[("dw.agg_*<br/>aditivos + medianas")]
  AGG --> KPI["publica.v_kpi_*<br/>K01-K22"]
  CUR --> PUB["publica.v_vuelos_descriptivo<br/>publica.v_vuelos_predictivo"]
  PUB --> PQ["Parquet hive<br/>anio/mes"]
  AGG --> BI["CSV.gz / Parquet<br/>para Looker Studio"]
  CUR -.-> CLI["clima.* (piloto NOAA)<br/>vista 1:1, no altera B/R"]
  CTRL[("control.* / calidad.*<br/>ejecuciones, cargas, CG01-CG20")] -.- STG & CUR & FACT & AGG
```

Una sola base PostgreSQL (`bts_vuelos`) con un esquema por capa. **No hay tres pipelines**: los tres consumidores leen proyecciones de la misma capa curada y del mismo modelo dimensional, con la misma versión de datos y de reglas.

## 2. Capas y responsabilidades

| Capa | Objeto | Grano | Qué garantiza |
|---|---|---|---|
| RAW | `Descomprimidos/*.csv` | registro del archivo mensual | Inmutabilidad (solo lectura; SHA-256 antes y después). |
| Procedencia | `manifiestos/manifiesto_raw_132.*`, `control.archivo_fuente` | archivo | Nombre, periodo, bytes, SHA-256, cabecera, conteos. |
| Staging (archivo) | `resultados/staging/periodo=AAAAMM/` | registro | 109 campos tipificados sin pérdida + `periodo`, `registro_ordinal`, `huella_fila`; hallazgos y rechazos separados; conciliación leídos = staging + rechazados. |
| Staging (BD) | `staging.vuelos` (LIST por periodo) | registro | Carga transaccional idempotente; SHA del archivo re-verificado justo antes del COPY. |
| Identidad | `curado.copia_exacta`, `curado.clave_repetida`, `curado.identidad_fila` | grupo / fila | RD04 entre archivos: copia exacta ≠ colisión de clave; representante determinista. |
| Curado común | `curado.vuelo` (LIST por periodo) | registro | RD01-RD14, B/R (contrato) y S (propuesta BI), motivos superpuestos, derivadas comunes, calendario, horas UTC. **Ninguna fila se elimina.** |
| Dimensional | `dw.dim_*`, `dw.fact_vuelos` (RANGE por `vuelo_id`), `dw.fact_desvio_aterrizaje` | operación reportada / aterrizaje de desvío | Constelación del BI con FK reales, SCD2 sin solapes (EXCLUDE), miembro -1. |
| Agregados | `dw.agg_*` | mes × aerolínea × ruta (+ grupo / causa / segmentos) | Solo numeradores y denominadores; medianas recalculadas desde el detalle. |
| Consumo | `publica.v_*`, Parquet, CSV | variable | Vistas por consumidor; KPIs como cociente de sumas; exportaciones con manifiesto SHA-256. |
| Auditoría | `control.*`, `calidad.*` | ejecución / periodo / control | Historial de cargas y transformaciones, 20 controles globales con evidencia JSON. |

## 3. Tecnologías y justificación

| Tecnología | Uso | Por qué | Alternativas descartadas |
|---|---|---|---|
| PostgreSQL 17.4 | Motor del ETL (ELT por capas) y del Data Warehouse | Decisión del equipo; particionamiento declarativo (Clase 8), `COPY`, tipos ricos (`timestamptz`, arrays, `daterange`), base IANA integrada para zonas horarias, restricciones `EXCLUDE`. | BigQuery/MySQL/SQL Server (fuera de la decisión del proyecto); DuckDB solo como lector de Parquet en pruebas. |
| Python 3.13 (biblioteca estándar) | Extracción, validación, staging, orquestación, referencias | Reproducible sin instalar nada; streaming por lotes (memoria acotada). | pandas (no instalado; cargaría meses enteros en memoria). |
| `psql` + `COPY` | Carga y exportación | El mecanismo más rápido de PostgreSQL; con `wal_level=minimal` y tabla creada/truncada en la misma transacción no escribe WAL. | INSERT fila a fila (órdenes de magnitud más lento). |
| pyarrow (+ DuckDB para verificar) en `.venv` del proyecto | Parquet para consumidores | Formato pedido por los analistas; columnar, comprimido (zstd), lectura selectiva por columnas/particiones. | CSV gigante (prohibido y poco eficiente). |
| Docker Compose | Infraestructura definitiva | Reproducible, aislada del PostgreSQL nativo, volumen persistente. | Instancia nativa existente (prohibido modificarla). |
| Instancia local transitoria (binarios PG 17.4 existentes, clúster propio) | **Histórico (v3.0)**: ejecución real mientras WSL2/Docker no estaban instalados; migrada a Docker en v3.1 y conservada detenida | Mismo motor, versión, puerto, base, DDL y configuración que el contenedor | Esperar a Docker (habría bloqueado la implementación). |
| WSL2 + Docker Desktop (v3.1) | Infraestructura definitiva: `postgres:17.4`, volumen `bts_pgdata` en `E:\DockerData`, 127.0.0.1:5433 | Reproducible con un archivo, aislada del nativo, persistente | PostgreSQL nativo (prohibido modificarlo). |

## 4. Decisiones físicas principales (propias de Data Engineering)

1. **Identidad técnica `vuelo_id = periodo × 10⁷ + registro_ordinal`.** Es estable, reproducible, reversible (se decodifica a archivo y línea del CSV) y no depende de secuencias. El ordinal es la posición real tras la cabecera aunque haya rechazos intermedios. La clave candidata de negocio **no** es la PK (hay 4 claves repetidas con contenido distinto).
2. **ELT por capas dentro de PostgreSQL.** Python solo lee los CSV y produce staging sin pérdida; las reglas de negocio se expresan en SQL versionado (`sql/transformacion/`), auditable y testeable con PostgreSQL real.
3. **Construcción por partición y sustitución atómica.** Cada periodo se construye en una tabla nueva (`CREATE TABLE … LIKE`, `INSERT … SELECT`, índice, `CHECK`) y se adjunta con `ATTACH PARTITION` en la misma transacción que desconecta la anterior: repetir no duplica, interrumpir no deja medio mes, y con `wal_level=minimal` casi no se escribe WAL.
4. **Medidas en `smallint`.** Minutos y millas son enteros (Q13); el curado lo **afirma** antes de convertir (`control.afirmar`) y aborta si no se cumple: la conversión nunca pierde información.
5. **Hechos particionados por rango de `vuelo_id`.** Permite una PK simple (`vuelo_id`) y FK desde `fact_desvio_aterrizaje` sin incluir la columna de partición.
6. **SCD2 sin solapes por construcción.** `dim_aerolinea` usa `EXCLUDE USING gist (dot_id =, código =, daterange &&)`; la resolución por fecha no puede multiplicar filas. `dim_aeropuerto` usa la versión exacta `AirportSeqID` del vuelo.
7. **Miembro -1 en cada dimensión.** Ninguna fila se pierde por una clave no resuelta; su conteo es el control CG12.
8. **Agregados aditivos + agregado de segmentos.** El grano mes × ruta del diseño BI no contiene día, festivo, franja ni distancia; `agg_segmentos_mensual` los conserva para que los filtros de página se apliquen sobre datos que realmente los tienen.

## 5. Relación con CRISP-DM

| Fase | Entregable de Data Engineering | Habilita a |
|---|---|---|
| Data Understanding | Inventario, perfil y controles Q01-Q15/C01-C12 sobre 132 meses; identidad global | DA (contrato), analistas |
| Data Preparation | Staging, curado (RD01-RD14, B/R, derivadas, calendario, zonas, catálogos, clima piloto) | Todos los consumidores |
| Modeling | Modelo dimensional físico (constelación BI) y agregados; dataset predictivo con banderas | BI (tablero), predictivo (modelos) |
| Evaluation | Controles globales CG01-CG20, conciliación detalle = agregados, pruebas de aceptación | Equipo, ingeniero |
| Deployment | Docker Compose, vistas `publica`, Parquet y CSV con manifiestos, manuales | BI (Looker Studio), analistas |

Data Engineering **no** construye el dashboard, ni entrena modelos, ni redacta la documentación integral del Data Administrator: entrega datos limpios, trazables y conciliados para que esos roles trabajen sobre una única versión.
