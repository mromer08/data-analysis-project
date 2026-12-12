# Entrega del BI Analyst

**Proyecto:** vuelos BTS, Grupo 3 (enero de 2011 – diciembre de 2021).
**Responsable:** Fernando Rodriguez, BI Analyst.
**Fases CRISP-DM:** Modeling (modelo en estrella) y Deployment (dashboard). Los criterios de aceptación alimentan Evaluation.
**Fecha:** 11 de diciembre de 2026.

Esta entrega contiene:

- el diseño dimensional (constelación con `fact_vuelos` y dimensiones SCD2 construidas desde los catálogos *Get Lookup Table* de BTS);
- los KPIs y variables del tablero;
- los requerimientos para Looker Studio;
- los criterios de aceptación y los wireframes.

Cierra la parte documental de **P05** (modelo físico y catálogos) y **P15** (aceptación del dashboard) de las [dependencias del Data Administrator](../1-data-administrator/docs/15_pendientes_dependencias.md).

## Contenido

| Ruta | Contenido |
| --- | --- |
| [DOCUMENTO_CRISP_DM.md](DOCUMENTO_CRISP_DM.md) | Aporte de BI en las seis fases CRISP-DM, para el documento del grupo. |
| [docs/08_sintesis_presentacion.md](docs/08_sintesis_presentacion.md) | Cinco láminas y guion de demostración para la presentación final. |
| [docs/respuesta_checklist_bi.md](docs/respuesta_checklist_bi.md) | Índice de los 18 puntos del checklist del rol y dónde se responde cada uno. |
| [docs/01_modelo_dimensional.md](docs/01_modelo_dimensional.md) | Diagrama, granularidad, tablas, campos y medidas, claves y cardinalidades. |
| [docs/02_mapeo_y_catalogos.md](docs/02_mapeo_y_catalogos.md) | Mapeo BTS → modelo, catálogos Get Lookup Table y conservación histórica (SCD2). |
| [docs/03_kpis_y_variables.md](docs/03_kpis_y_variables.md) | Validación de K01–K11, KPIs adicionales K12–K22 y variables derivadas. |
| [docs/04_requerimientos_dashboard.md](docs/04_requerimientos_dashboard.md) | Filtros y niveles, umbrales de ranking, mapas, agregados, herramienta, consumo y actualización. |
| [docs/05_criterios_aceptacion.md](docs/05_criterios_aceptacion.md) | Criterios CA01–CA13, casos de prueba TC01–TC18 y validación con stakeholders. |
| [docs/07_ejecucion_tc.md](docs/07_ejecucion_tc.md) | Ejecución de TC01–TC18 sobre el tablero publicado: esperado (SQL), leído y resultado. |
| [docs/06_registro_validacion.md](docs/06_registro_validacion.md) | Registro de sesiones y observaciones de los stakeholders, con su resolución. |
| [modelo/modelo_estrella.mmd](modelo/modelo_estrella.mmd) | Diagrama Mermaid del modelo completo. |
| [modelo/diccionario_modelo.csv](modelo/diccionario_modelo.csv) | Cada campo de cada tabla: tipo SQL, rol, nulabilidad, origen y descripción. |
| [metadatos/mapeo_bts_dimensional.csv](metadatos/mapeo_bts_dimensional.csv) | Los 109 campos BTS con destino, transformación, catálogo y decisión. |
| [metadatos/catalogo_kpis.csv](metadatos/catalogo_kpis.csv) | K01–K22: población, numerador, denominador, unidad, agregación y estado. |
| [metadatos/catalogos_lookup.csv](metadatos/catalogos_lookup.csv) | Inventario de catálogos: clave, dimensión destino, uso, filas y URL. |
| [catalogos/raw/](catalogos/raw) | 19 catálogos *Get Lookup Table* y la tabla Master Coordinate, sin modificar, con su [manifiesto](catalogos/raw/manifiesto_catalogos.json). |
| [catalogos/grupo3/](catalogos/grupo3) | Catálogos filtrados a 2011–2021 (23 aerolíneas, 397 aeropuertos, 1.243 versiones) e [informe](catalogos/grupo3/informe_filtrado.json). |
| [scripts/](scripts) | Descarga, filtrado y validación de la entrega. |
| [wireframes/](wireframes/README.md) | Siete páginas del dashboard en esquema de texto. |
| [mockups/](mockups/README.md) | Mockup interactivo de las siete páginas con datos reales del repositorio y cortes ilustrativos marcados. |
| [looker/](looker/README.md) | Tablero en Looker Studio: carga en BigQuery, vistas `lk_*`, conciliación, campos calculados y guía página por página. |

## Decisiones principales

1. **Grano: una fila por operación reportada.** Se cargan las 66,79 M filas con las banderas `elegible_b`, `elegible_r` y `elegible_s`, para que las exclusiones del contrato se puedan auditar en el tablero.
2. **Aeropuerto en SCD2 por `AirportSeqID`.** El vuelo trae su SeqID, así que la versión se resuelve con unión exacta. Los mapas agrupan por `airport_id` estable.
3. **Aerolínea en SCD2 por tramo de L_CARRIER_HISTORY.** EV, 9E, MQ, OH y YX cambiaron de operador dentro del período, por lo que el código solo no basta como clave.
4. **K01–K11 se adoptan sin cambios.** Tienen observaciones de presentación. Se agregan K12–K22 para salida, programado vs real, causas, retornos a puerta y cantidad de minutos.
5. **Looker Studio consume agregados aditivos publicados en BigQuery.** Las medianas se precalculan. Las tasas son siempre cociente de sumas.

## Reproducción

Requiere Python 3 y solo la biblioteca estándar.

```bash
python scripts/descargar_catalogos.py        # catálogos BTS -> catalogos/raw (+ manifiesto SHA-256)
python scripts/filtrar_catalogos_grupo3.py   # filtra a 2011–2021 -> catalogos/grupo3
python scripts/validar_entrega.py            # cobertura de 109 campos, KPIs, catálogos y enlaces
python scripts/preparar_datos_mockup.py      # datos del mockup -> mockups/datos_mockup.json
```

## Limitaciones

- **Tablero publicado, aceptación pendiente.** El tablero está en Looker Studio (https://datastudio.google.com/reporting/cbbd36d6-857a-4ca6-b3c1-1fbeaeed915d) sobre BigQuery sandbox, cuyas tablas vencen a los 60 días ([looker/](looker/README.md)). Falta ejecutar formalmente TC01–TC12 sobre él y documentar la operación.
- **K12–K22 están propuestos.** Se validan cuando haya valores SQL.
- **El umbral de rutas es provisional.**
- **Origen de los códigos del filtrado.** Los códigos Grupo 3 salen del agregado por aeropuerto de llegada, por lo que el ETL debe resolver contra los catálogos raw.
- **Vigencias de aerolínea.** L_CARRIER_HISTORY solo publica años de vigencia, así que el tramo exacto se resuelve con `DOT_ID_Reporting_Airline` del vuelo.
