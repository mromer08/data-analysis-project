# Respuesta al checklist del BI Analyst

**Para:** Manuel (Data Administrator), con copia a Mariano (Data Engineering)
**De:** Fernando Rodriguez, BI Analyst
**Complementa a:** [09_contratos_analiticos.md](../../1-data-administrator/docs/09_contratos_analiticos.md#consumo-bi) y cierra la parte documental de P05 y P15 de [15_pendientes_dependencias.md](../../1-data-administrator/docs/15_pendientes_dependencias.md).

| # | Punto del checklist | Respuesta |
| --- | --- | --- |
| 1 | Diseño y diagrama completo del modelo estrella | [01 §1](01_modelo_dimensional.md#1-diagrama-del-modelo) y [modelo_estrella.mmd](../modelo/modelo_estrella.mmd) |
| 2 | Granularidad de la tabla de hechos | [01 §2](01_modelo_dimensional.md#2-granularidad-de-la-tabla-de-hechos): una fila por operación reportada |
| 3 | Tablas de hechos y dimensiones | [01 §3](01_modelo_dimensional.md#3-tablas-de-hechos-y-dimensiones) |
| 4 | Campos, atributos y medidas de cada tabla | [01 §4](01_modelo_dimensional.md#4-campos-atributos-y-medidas) y [diccionario_modelo.csv](../modelo/diccionario_modelo.csv) |
| 5 | Claves, relaciones y cardinalidades | [01 §5](01_modelo_dimensional.md#5-claves-relaciones-y-cardinalidades) |
| 6 | Mapeo de campos BTS al modelo | [02 §1](02_mapeo_y_catalogos.md#1-mapeo-de-los-campos-originales-de-bts-hacia-el-modelo) y [mapeo_bts_dimensional.csv](../metadatos/mapeo_bts_dimensional.csv) (109 campos) |
| 7 | Catálogos Get Lookup Table | [02 §2](02_mapeo_y_catalogos.md#2-catálogos-get-lookup-table-que-se-utilizarán), [catalogos_lookup.csv](../metadatos/catalogos_lookup.csv) y [catalogos/](../catalogos) |
| 8 | Conservación histórica de aerolíneas y aeropuertos | [02 §3](02_mapeo_y_catalogos.md#3-conservación-histórica-de-aerolíneas-y-aeropuertos): SCD2 en ambas |
| 9 | Validación de K01–K11 | [03 §1](03_kpis_y_variables.md#1-validación-de-k01k11-documentados-por-manuel): 11 validados, 6 con observación de presentación |
| 10 | KPIs adicionales | [03 §2](03_kpis_y_variables.md#2-kpis-adicionales) y [catalogo_kpis.csv](../metadatos/catalogo_kpis.csv): K12–K22 |
| 11 | Variables derivadas para el dashboard | [03 §3](03_kpis_y_variables.md#3-variables-derivadas-necesarias-para-el-dashboard) |
| 12 | Filtros, agrupaciones y niveles de detalle | [04 §1](04_requerimientos_dashboard.md#1-filtros-agrupaciones-y-niveles-de-detalle) |
| 13 | Volumen mínimo para rankings | [04 §2](04_requerimientos_dashboard.md#2-criterios-de-volumen-mínimo-para-rankings): aerolínea ≥ 3.000, aeropuerto ≥ 1.000 y ruta ≥ 150 llegadas evaluables por mes |
| 14 | Información geográfica y mapas | [04 §3](04_requerimientos_dashboard.md#3-información-geográfica-y-mapas) |
| 15 | Datos agregados | [04 §4](04_requerimientos_dashboard.md#4-requerimientos-de-datos-agregados) |
| 16 | Herramienta de visualización | [04 §5](04_requerimientos_dashboard.md#5-herramienta-de-visualización): Looker Studio |
| 17 | Consumo y actualización de los datos | [04 §6](04_requerimientos_dashboard.md#6-requerimientos-de-consumo-y-actualización) |
| 18 | Criterios de aceptación de los indicadores | [05](05_criterios_aceptacion.md): CA01–CA13 y TC01–TC18 |

Además, para el rol BI del enunciado ("mockups y wireframes del dashboard"):

- los wireframes están en [../wireframes](../wireframes/README.md);
- el mockup interactivo está en [../mockups](../mockups/README.md);
- la carga y la guía de construcción del tablero en Looker Studio están en [../looker](../looker/README.md).

Las pruebas de validación con stakeholders se registran en [06_registro_validacion.md](06_registro_validacion.md).

## Lo que se necesita de otros roles

| Para | Insumo |
| --- | --- |
| Data Engineering | DDL según el [diccionario del modelo](../modelo/diccionario_modelo.csv). Carga de dimensiones desde [catalogos/raw](../catalogos/raw). Materialización de `elegible_b/r/s` y de los agregados. SQL de referencia para TC01–TC18. Exportación a BigQuery |
| Data Administrator | Revisión de las observaciones a K01–K11 y de la población S. Registro de K12–K22 en el registro de definiciones comunes si se aprueban |
| Data Analysts | Revisión de los wireframes y de los umbrales de ranking en la sesión de validación |
