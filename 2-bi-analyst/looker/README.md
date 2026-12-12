# Tablero en Looker Studio

**Responsable:** Fernando Rodriguez, BI Analyst. **Fecha:** 11 de diciembre de 2026.
**Estado:** tablero de 7 páginas construido y publicado (2026-12-12), con datos conciliados en BigQuery.

- **Enlace público:** https://datastudio.google.com/reporting/cbbd36d6-857a-4ca6-b3c1-1fbeaeed915d

## Arquitectura

```
data/datos/bi/*.parquet ──(subida manual)──▶ BigQuery sandbox, dataset bts_grupo3
                                              │  tablas: v_bi_ruta_mensual, agg_*, dim_*, v_kpi_*, excluidos_b
                                              ▼
                                   vistas lk_* (sql/vistas_looker.sql)
                                              │
                                              ▼
                       Looker Studio: 7 fuentes, KPIs como campos calculados
```

Decisiones:

- **Agregados, no el detalle.** El tablero lee los agregados de Data Engineering; `fact_vuelos` no se carga ([guía de consumo](../../data/documentacion/guia_consumo_bi.md)).
- **BigQuery sandbox.** Es gratis, pero las tablas vencen a los 60 días, así que hay que recargarlas.
- **Sin tasas guardadas.** Los KPIs son campos calculados en Looker, siempre como cociente de sumas.
- **Los mismos nombres de filtro en todas las vistas**, para que un control filtre todas las fuentes.

## Archivos

| Archivo | Contenido |
| --- | --- |
| [01_carga_bigquery.md](01_carga_bigquery.md) | Proyecto, dataset y tablas a subir, vistas y conciliación |
| [02_fuentes_y_campos.md](02_fuentes_y_campos.md) | Fuentes de Looker, tipos de campo, fórmulas K01–K22 y umbrales de ranking |
| [03_paginas.md](03_paginas.md) | Las siete páginas: gráficos, controles y textos fijos |
| [04_operacion.md](04_operacion.md) | Monitoreo y operación: calendario, recarga, controles, alertas y vuelta atrás |
| [manual_construccion_tablero.docx](manual_construccion_tablero.docx) | Versión Word de 01–03 (carga, fuentes y campos, páginas) |
| [manual_operacion_tablero.docx](manual_operacion_tablero.docx) | Versión Word de 04 (operación) |
| [sql/vistas_looker.sql](sql/vistas_looker.sql) | Vistas `lk_*` en BigQuery |
| [sql/conciliacion.sql](sql/conciliacion.sql) | 38 controles contra las vistas de indicadores de Data Engineering |
| [sql/excluidos_b_duckdb.sql](sql/excluidos_b_duckdb.sql) | Extrae las 22 filas fuera de B del dataset descriptivo |
| [datos/excluidos_b.csv](datos/excluidos_b.csv) | Las 22 filas fuera de B (8 identidad no conciliada, 13 estado compuesto, 1 clave incompleta) |

## Verificación hecha

- **Integridad de los archivos.** Los 23 Parquet de `datos/bi` coinciden con `manifiestos/SHA256SUMS`.
- **KPIs.** Las fórmulas K01–K10, K12–K15 y K17–K22 calculadas sobre `v_bi_ruta_mensual` coinciden exactamente con `v_kpi_global`.
- **Conciliación.** `vistas_looker.sql` y `conciliacion.sql` se ejecutaron en DuckDB 2.0.1 sobre los mismos Parquet, con estas traducciones de sintaxis: `EXCEPT` → `EXCLUDE`, `SAFE_CAST` → `TRY_CAST` y `PARSE_DATE` → `strptime`. Los 38 controles dan diferencia 0:
  - KPIs globales e indicadores anuales;
  - N_R por año y aerolínea;
  - N_B por rol;
  - una coordenada por aeropuerto;
  - totales de los agregados de distribución, segmentos y causas;
  - K11 total = 38 y los 22 excluidos.
- **Carga en BigQuery (2026-12-11).** Se subieron al proyecto `bts-grupo3` (sandbox, dataset `bts_grupo3`, US) las 13 tablas y `excluidos_b`, y se crearon las 8 vistas `lk_*`. `conciliacion.sql` ejecutado en BigQuery: 38 controles con `dif = 0`.

- **Construcción (2026-12-11/12).** Durante el armado se compararon contra DuckDB los valores de cada página sin filtros: tarjetas K01–K13 y K18–K19, K11 = 38, mapa de calor, rankings (Hawaiian 9,05 % / JetBlue 23,88 %; KOA 9,74 % / EWR 24,27 % como origen; HNL → KOA 7,07 % / MDW → EWR 32,27 %; 78 aeropuertos y 1.033 rutas sobre el umbral), K17 (JFK 25,80), K16, K20 (D = 84,4 % en 2020) y los cortes por franja, día, distancia y festivo. Esto no reemplaza la ejecución formal de TC01–TC18.

## Pendiente

1. TC01–TC18 ejecutados ([07](../docs/07_ejecucion_tc.md)): 17 de 18 aprobados; falta confirmar TC18 con la vista `lk_excluidos` corregida.
2. Recargar el sandbox antes del 2 de febrero de 2027 ([04](04_operacion.md)).

## Diferencias con los wireframes

- **Página 1.** La serie mensual de K03 con N_B en un eje derecho se separa en dos gráficos alineados, porque no se usa doble eje.
- **Página 3.** Los territorios aparecen en el propio mapa de Google, sin lista aparte.
- **K11.** Se muestra solo en los niveles precalculados y no responde a los controles globales.
