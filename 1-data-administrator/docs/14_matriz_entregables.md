# Matriz de entregables y responsabilidades

El estado de esta matriz corresponde a la versión documental 1.1. Un componente documental entregado no acredita que su implementación dependiente también esté concluida.

| Fase o responsabilidad | Producto del Data Administrator | Evidencia incluida | Estado |
| --- | --- | --- | --- |
| Business Understanding | Problema, usuarios, O1–O4, preguntas de negocio, requerimientos y criterios de éxito. | [Documento de negocio](01_business_understanding.md). | Entregado; línea base operacional real no disponible, sin promesa de reducción medida. |
| Business Understanding | Canvas del producto de datos. | [Canvas](02_canvas_data_product.md). | Entregado como definición documental del producto. |
| Data Understanding | Inventario, adquisición y procedencia. | [Procedencia](03_inventario_procedencia.md), inventarios de once, 68 y 132 meses, README original. | Inventario y cobertura de 132 meses incorporados; procedencia exacta de la descarga no recuperada. |
| Data Understanding | Diccionario MD y CSV, unidades, contexto y disponibilidad temporal. | [Diccionario](04_diccionario_datos.md) y diccionario CSV de resultados. | Entregado para los 109 campos documentados. |
| Data Understanding | Perfilado, faltantes, frecuencias, cobertura, duplicados y anomalías. | Resultados CSV/JSON/gzip y [informe de calidad](10_informe_calidad.md). | Ejecutado externamente sobre 132 meses; antecedentes conservados. |
| Data Understanding | EDA narrativo, estadístico y visual común. | Contratos de población y consumo. | Aporte documental entregado; notebook, gráficos y conclusiones homologadas dependen del analista descriptivo. |
| Data Preparation | Selección de columnas y justificación por uso. | [Selección](05_seleccion_columnas.md), mapeo CSV de 51 campos, 16 exclusiones Div4/Div5 y registro por uso. | Entregado lo conocido; lista predictiva exacta y esquema de BI pendientes. |
| Data Preparation | Reglas de depuración y clasificación de incidencias. | [Q01–Q15 y RD01–RD14](07_calidad_depuracion.md), CSV de casos. | Diagnóstico completo y RD01–RD14 definitivas; efectos del curado pendientes. |
| Data Preparation | B/R, KPIs, variables derivadas y ausencia por contexto. | [Contrato común](08_poblaciones_kpis_variables.md). | Definiciones definitivas entregadas; materialización y conteos dependen del ETL. |
| Data Preparation | Zonas horarias, festivos y clima. | Condiciones documentadas y pendientes P08–P10. | Modalidad de festivos cerrada; materialización, zonas y meteorología pendientes de integración. |
| Data Preparation | Scripts y resumen de transformaciones. | Directorio scripts y [linaje](11_linaje_conciliacion.md). | Diagnóstico reproducible incluido; dataset curado y bitácora completa dependen de ingeniería. |
| Data Preparation | Diseño de ingesta, particiones y capacidad. | Diseño de preparación en [linaje y conciliación](11_linaje_conciliacion.md). | Unidad mensual y criterios de almacenamiento documentados; capacidad y particionado físico pendientes de implementación acreditada. |
| Modeling | Diccionario, identidad y condiciones del modelo dimensional. | Contratos de selección, consumo y cardinalidad. | Aporte entregado; diseño de BI, catálogos y DDL/carga dependen de BI e ingeniería. |
| Modeling | Etiqueta, disponibilidad temporal y prevención de fuga. | [Contratos analíticos](09_contratos_analiticos.md). | Reglas documentadas; ejecución de tres modelos y comparación dependen del analista predictivo. |
| Evaluation | Evaluación del rol y criterios de aceptación global. | [Informe de evaluación](12_informe_evaluacion.md), validaciones históricas. | Entregado sobre evidencia disponible; aceptación del producto completo pendiente. |
| Deployment | Gobierno, versionado, mantenimiento y reproducción. | [Gobierno](06_gobierno_datos.md), [manual](13_manual_tecnico.md), metadatos y programas. | Documentación entregada; permisos, carga y operación efectiva pendientes. |
| Liderazgo CRISP-DM | Integración de las seis fases y seguimiento de dependencias. | [Documento integrado](../DOCUMENTO_CRISP_DM.md) y [pendientes](15_pendientes_dependencias.md). | Entregado desde el rol; informe conjunto en PDF depende de resultados finales de los demás componentes. |
| Presentación | Síntesis del aporte y evidencia defendible. | [Síntesis](16_sintesis_presentacion.md). | Contenido del rol entregado; diapositivas conjuntas y exposición corresponden al equipo. |

Los entregables propios cubren administración, documentación y validación de datos. Las visualizaciones finales, el dashboard, la construcción física del modelo, los contenedores y los modelos predictivos mantienen sus responsabilidades técnicas específicas. Su incorporación permitirá completar el informe integrado sin atribuir al rol ejecuciones que no realizó.
