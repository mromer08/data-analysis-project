# Entrega del Data Administrator

**Proyecto:** análisis de vuelos BTS — Grupo 3.  
**Responsable documental:** Manuel, Data Administrator.  
**Versión:** 1.0.  
**Fecha:** 10 de diciembre de 2026.

La entrega reúne la documentación de negocio, el gobierno de datos, las definiciones analíticas, los criterios de calidad, los programas y la evidencia del trabajo de administración de datos. El ámbito del proyecto comprende enero de 2011 a diciembre de 2021, incluidos 2020 y 2021.

La evidencia ejecutada por el Data Administrator corresponde a **68 meses y 34.128.132 registros**. Se conserva también la evaluación inicial de once diciembres. El inventario general de **132 meses y 66.794.677 registros** constituye información técnica del conjunto completo; sus controles globales y la conciliación de la capa curada permanecen pendientes de incorporación. Las definiciones de esta versión constituyen el contrato documental de la entrega; su implementación y aceptación en los productos consumidores se registrarán con sus resultados correspondientes.

## Documentos principales

| Documento | Contenido |
| --- | --- |
| [Documento CRISP-DM](DOCUMENTO_CRISP_DM.md) | Integración de las seis fases desde la responsabilidad del Data Administrator. |
| [Business Understanding](docs/01_business_understanding.md) | Problema, usuarios, cuatro objetivos, indicadores, criterios de éxito y organización del trabajo. |
| [Canvas Data Product](docs/02_canvas_data_product.md) | Valor, usuarios, entradas, salidas, métricas, riesgos y operación del producto. |
| [Inventario y procedencia](docs/03_inventario_procedencia.md) | Fuentes, cobertura y límites de la procedencia conocida. |
| [Diccionario de datos](docs/04_diccionario_datos.md) | Los 109 campos con nombre y sus características observadas. |
| [Selección y justificación de columnas](docs/05_seleccion_columnas.md) | Necesidades comunes, mapeo descriptivo y selección pendiente de consumidores. |
| [Gobierno y versionado](docs/06_gobierno_datos.md) | Responsabilidades, acceso, cambios, conservación y mantenimiento. |
| [Calidad y depuración](docs/07_calidad_depuracion.md) | Q01–Q15, reglas documentales, incidencias y criterios de aceptación. |
| [Poblaciones, KPIs y variables](docs/08_poblaciones_kpis_variables.md) | Definiciones comunes de B/R, medidas y variables derivadas. |
| [Contratos analíticos](docs/09_contratos_analiticos.md) | Datos descriptivos y predictivos, etiqueta y prevención de fuga. |
| [Informe de calidad](docs/10_informe_calidad.md) | Resultados verificados sobre los 68 meses y hallazgos del histórico de referencia. |
| [Linaje y transformaciones](docs/11_linaje_conciliacion.md) | Recorrido de datos, diferencias entre diagnóstico y ETL, y reconciliaciones. |
| [Informe de evaluación](docs/12_informe_evaluacion.md) | Cumplimiento del rol, límites de aceptación y mejoras. |
| [Manual técnico](docs/13_manual_tecnico.md) | Programas, reproducción y operación de nuevas versiones. |
| [Matriz de entregables](docs/14_matriz_entregables.md) | Correspondencia entre responsabilidades, documentos y evidencia. |
| [Dependencias pendientes](docs/15_pendientes_dependencias.md) | Componentes que requieren entregables de BI, análisis o ingeniería. |
| [Síntesis de presentación](docs/16_sintesis_presentacion.md) | Contenido para comunicar y defender el trabajo del rol. |

## Evidencia y programas

Los directorios `resultados/diagnostico_11_meses/` y `resultados/diagnostico_68_meses/` contienen copias de resultados existentes: diccionario CSV, inventarios, perfiles, controles, incidencias, cobertura, frecuencias y manifiestos. Los programas originales se conservan en `scripts/` y las pruebas en `pruebas/`. El [README de BTS](data/readme.html) mantiene la definición de la fuente.

Las [validaciones históricas](metadatos/validacion_historica_68_meses.json) corresponden a ejecuciones anteriores. Esta entrega no añade ejecuciones de diagnóstico, pruebas, ETL o modelos. Los documentos nuevos organizan y formalizan la evidencia y los criterios del rol.

Los metadatos incluyen el [contrato documental](metadatos/contrato_documental_v1.json), el [mapeo descriptivo](metadatos/mapeo_descriptivo.csv), la [selección por uso](metadatos/seleccion_campos_por_uso.csv), el [registro de incidencias](metadatos/registro_incidencias.csv), el [historial documental](metadatos/historial_documental.csv) y la [descripción del paquete](metadatos/registro_entrega.json).

Los CSV originales de vuelos y los índices completos de linaje por registro no se duplican en esta carpeta. Los manifiestos históricos conservan sus huellas y los programas permiten regenerar esos índices. Las rutas absolutas registradas en los inventarios pertenecen al entorno de ejecución original. Las nuevas ejecuciones deben utilizar sus propias entradas y salidas, según el manual técnico.

## Estado de cierre

Se entregan los componentes documentales y el diagnóstico respaldado por artefactos disponibles. La aceptación de los 132 meses, la ejecución del curado, el diagrama físico de BI, la conciliación del dashboard y la evaluación reproducible de modelos dependen de resultados técnicos que se detallan en el registro de pendientes. No se atribuye a esos componentes un estado de ejecución que todavía no está acreditado.
