# Modelo dimensional implementado (diagrama físico y ajustes al diseño del BI)

El diseño funcional es la constelación de Fernando (`2-bi-analyst/docs/01_modelo_dimensional.md` y `modelo/diccionario_modelo.csv`). Data Engineering decidió la implementación física: tipos, claves, particionamiento, restricciones, índices y carga. DDL: `sql/ddl/08_dw.sql`. Carga: `sql/transformacion/30_dimensiones.sql`, `40_hechos_periodo.sql` y `50_agregados.sql`.

## 1. Diagrama físico (implementado)

```mermaid
erDiagram
    dim_fecha ||--o{ fact_vuelos : "fecha_key (AAAAMMDD)"
    dim_aerolinea ||--o{ fact_vuelos : "aerolinea_key (SCD2 por tramo)"
    dim_aeropuerto ||--o{ fact_vuelos : "aeropuerto_origen_key = OriginAirportSeqID"
    dim_aeropuerto ||--o{ fact_vuelos : "aeropuerto_destino_key = DestAirportSeqID"
    dim_ruta ||--o{ fact_vuelos : "ruta_key (OriginAirportID, DestAirportID)"
    dim_bloque_horario ||--o{ fact_vuelos : "bloque_salida_key / bloque_llegada_key"
    dim_estado_vuelo ||--o{ fact_vuelos : "estado_vuelo_key"
    dim_grupo_retraso ||--o{ fact_vuelos : "grupo_retraso_llegada_key / salida (-99 no evaluable)"
    dim_grupo_distancia ||--o{ fact_vuelos : "grupo_distancia_key"
    dim_lote_carga ||--o{ fact_vuelos : "lote_key = periodo"
    fact_vuelos ||--o{ fact_desvio_aterrizaje : "vuelo_id (1:0..3)"
    dim_aeropuerto ||--o{ fact_desvio_aterrizaje : "aeropuerto_key = DivNAirportSeqID"
    dim_fecha ||--o{ agg_ruta_mensual : "mes_key (AAAAMM01)"
    dim_aerolinea ||--o{ agg_ruta_mensual : "aerolinea_key"
    dim_aeropuerto ||--o{ agg_ruta_mensual : "origen / destino"
    dim_grupo_retraso ||--o{ agg_distribucion_mensual : "grupo_retraso_key"
    dim_fecha ||--o{ agg_segmentos_mensual : "mes_key"
    curado_vuelo ||--|| fact_vuelos : "vuelo_id (1:1, misma operación)"

    fact_vuelos {
        bigint vuelo_id PK "periodo*10^7+ordinal; RANGE por mes"
        int periodo "CHECK vuelo_id/10^7 = periodo"
        int fecha_key FK
        int aerolinea_key FK
        int aeropuerto_origen_key FK
        int aeropuerto_destino_key FK
        int ruta_key FK
        smallint estado_vuelo_key FK
        bool elegible_b
        bool elegible_r
        bool elegible_s "propuesta BI"
        text_array motivos_exclusion
        smallint retraso_salida
        smallint retraso_llegada
        smallint retraso_total "ArrDelayMinutes solo en R"
        smallint retraso_total_causas
        smallint distancia
    }
    dim_aerolinea {
        int aerolinea_key PK
        int dot_id_aerolinea "clave natural + codigo"
        varchar codigo_aerolinea
        varchar nombre_aerolinea "tramo o transición"
        varchar nombre_actual "tipo 1"
        date fecha_inicio_vigencia "EXCLUDE sin solapes"
        date fecha_fin_vigencia
    }
    dim_aeropuerto {
        int aeropuerto_key PK "= AirportSeqID"
        int airport_id "estable"
        varchar codigo_aeropuerto
        varchar lat_long "tipo 1"
        varchar zona_iana
        date fecha_inicio_vigencia
        date fecha_fin_vigencia
    }
    fact_desvio_aterrizaje {
        bigint vuelo_id PK
        smallint secuencia PK "1..3"
        int aeropuerto_key FK
    }
```

## 2. Tablas, grano y volumen
Las filas reales cargadas están en `docs/17_RESULTADOS_Y_RENDIMIENTO.md` (control CG15 y conteos).

| Tabla | Grano | Clave | Particionamiento | Índices |
|---|---|---|---|---|
| `fact_vuelos` | Operación reportada (incluye las excluidas de B/R) | `vuelo_id` | RANGE por `vuelo_id`, una partición por mes | PK |
| `fact_desvio_aterrizaje` | Vuelo × secuencia de desvío informada | (`vuelo_id`, `secuencia`) | — | PK, `periodo` |
| `dim_fecha` | Día 2011–2021 + -1 | `fecha_key` AAAAMMDD | — | PK, `fecha` única |
| `dim_aerolinea` | Versión (DOT_ID, código, tramo / año de transición) + -1 | `aerolinea_key` | — | PK, EXCLUDE gist |
| `dim_aeropuerto` | `AirportSeqID` de los aeropuertos observados + -1 | `aeropuerto_key` = SeqID | — | PK, `airport_id` |
| `dim_ruta` | (OriginAirportID, DestAirportID) observados + -1 | `ruta_key` | — | PK, UNIQUE del par |
| `dim_bloque_horario` | 19 bloques L_DEPARRBLK + -1 | hora de inicio | — | PK |
| `dim_estado_vuelo` | 9 combinaciones + -1 | 1..9 | — | PK, UNIQUE NULLS NOT DISTINCT |
| `dim_grupo_retraso` | -2..12 + -99 + -1 | código BTS | — | PK |
| `dim_grupo_distancia` | 1..11 + -1 | código BTS | — | PK |
| `dim_lote_carga` | Archivo mensual (versión vigente) | `periodo` | — | PK |
| `agg_ruta_mensual` | Mes × aerolínea × origen × destino | compuesta | — | PK |
| `agg_distribucion_mensual` | … × grupo de retraso (solo R) | compuesta | — | PK |
| `agg_causas_mensual` | … × causa (solo causas evaluables) | compuesta | — | PK |
| `agg_mediana` | nivel × clave × periodo | compuesta | — | PK |
| `agg_segmentos_mensual` (extensión DE) | Mes × aerolínea × origen × día de la semana × festivo × franja × rango de distancia | compuesta | — | PK |

## 3. Ajustes al diseño recibido (requerimientos funcionales respetados)
| Diseño BI | Implementación | Motivo |
|---|---|---|
| `dim_aeropuerto.aeropuerto_key` «generado» | `aeropuerto_key = AirportSeqID` | Entero estable, único y trazable al catálogo; evita una tabla de traducción y hace reproducibles los hechos. |
| Vigencias de aerolínea por año sin solapes «resueltas por DOT_ID» | Versión de **año de transición** cuando dos tramos del mismo DOT_ID y código cubren el mismo año | L_CARRIER_HISTORY solo publica años y el mismo DOT_ID puede cambiar de nombre (Pinnacle → Endeavor, ExpressJet Inc. → LLC). No se inventa la fecha del cambio. |
| `nombre_actual` desde L_UNIQUE_CARRIERS | Último tramo del código iniciado ≤ 2021; respaldo L_UNIQUE_CARRIERS | XE y otros códigos se reasignaron después de 2021 (XE → JSX en 2024). |
| Medidas `NUMERIC(7,2)` | `smallint` (minutos y millas enteros) | Q13 y una afirmación previa a la conversión garantizan que no hay pérdida. Ocupa menos espacio. |
| `agg_causas_mensual` con «total de la celda» | Sin total por fila; denominador = `SUM(minutos)` de las cinco causas | Evita duplicar el denominador de K16 al sumar filas. |
| Filtros de página sobre agregados mensuales | `agg_segmentos_mensual` adicional | El grano mes × ruta no contiene día, festivo, franja ni distancia. |
| `hora_*` HHMM como SMALLINT | Igual (`0910` → 910) en los hechos; el curado conserva `char(4)` | Conservar el original (RD12) y cumplir el diseño. |
| `dim_lote_carga` «132 por versión» | `lote_key = periodo`; el historial de versiones está en `control.*` | Una versión vigente publicada; las anteriores se auditan en `control.transformacion_periodo`. |
| `elegible_s`, K12–K22 | Implementados como **propuesta** (sufijo `_propuesto`) | No modifican B/R ni K01–K11. |

## 4. Garantías de cardinalidad
- Las uniones del hecho con sus dimensiones usan claves únicas: PK, UNIQUE o una vigencia sin solapes garantizada por EXCLUDE. Cada periodo afirma que filas de hechos = filas curadas (`40_hechos_periodo.sql`).
- `CG15` y la prueba de aceptación verifican que unir los hechos con todas sus dimensiones devuelve exactamente 66.794.677 filas.
- Origen y destino son dos FK de la misma fila: pasar de un rol al otro (vistas `v_aeropuerto_origen` / `v_aeropuerto_destino`) nunca cuenta un vuelo dos veces.
