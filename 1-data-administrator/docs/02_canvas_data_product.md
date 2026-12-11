# Canvas Data Product

**Producto:** desempeño histórico de vuelos de Estados Unidos.  
**Grupo:** 3. **Período:** 2011–2021. **Versión:** 1.1.

| Componente | Definición del producto |
| --- | --- |
| Problema | Las diferencias de puntualidad y continuidad operacional requieren comparaciones con poblaciones, cobertura y calidad explícitas. |
| Usuarios funcionales | Responsables de planificación y desempeño de aerolíneas y aeropuertos; analistas de operaciones. |
| Consumidores técnicos | BI Analyst, Data Analyst descriptivo, Data Analyst predictivo y Data Engineering. |
| Decisión apoyada | Priorizar aerolíneas, aeropuertos, rutas y períodos para investigar demoras, cancelaciones y desvíos. |
| Valor | Información histórica comparable, trazable y reproducible; visibilidad del tamaño de los segmentos y de los casos no evaluables. |
| Objetivos | O1: puntualidad por aerolínea; O2: retrasos por aeropuerto/ruta; O3: variación temporal; O4: cancelaciones y desvíos. |
| Fuente principal | Reporting Carrier On-Time Performance, BTS TranStats; 132 períodos esperados entre enero de 2011 y diciembre de 2021. |
| Evidencia del rol | Diagnóstico de los programas del rol ejecutado externamente sobre 132 meses y 66.794.677 registros; antecedentes de once y 68 meses preservados. |
| Unidad de fuente | Una fila reportada por BTS, identificada técnicamente mediante versión de archivo y ordinal. La clave candidata de negocio no es una restricción de unicidad del histórico. |
| Preparación | Conservación RAW, inventario, tipificación, controles, incidencias, curado versionado y salidas según consumidor. La ejecución del curado general corresponde a ingeniería. |
| Reglas compartidas | Poblaciones B/R, estados, tratamiento contextual de ausencias, demoras con signo, elegibilidad y motivos de exclusión. |
| Salidas | Dashboard histórico, vistas SQL, extractos analíticos por período, diccionario, informes de calidad y manifiestos. |
| Funciones del dashboard | Puntualidad por aerolínea, mapa por aeropuerto, distribución de demoras, comparación programada/real, rankings y filtros por fecha, aerolínea y aeropuerto. |
| Métricas de negocio | Volumen B/R, puntualidad y retraso sobre R, cancelación/desvío sobre B, medias de llegada y severidad de retrasados. |
| Éxito del producto | Cobertura conciliada, cuatro objetivos respondidos, métricas consistentes entre consumidores, trazabilidad de versiones y limitaciones visibles. |
| Límites de interpretación | El análisis histórico no acredita causalidad ni impacto real de una intervención. Los resultados de una población evaluable no representan automáticamente todas las operaciones programadas. |
| Riesgos | Identidad no resuelta, estados contradictorios, faltantes, extremos, cambios históricos de catálogos, fuga de información y diferencias entre poblaciones analíticas. |
| Fuentes complementarias | Catálogos BTS, coordenadas, zonas IANA, festivos y eventual meteorología externa. Su integración queda pendiente de fuente, cobertura y resultados verificados. |
| Gobierno | Data Administrator mantiene definiciones, calidad, versiones y linaje; cada productor responde por la evidencia técnica de su componente. |
| Entrega y actualización | Publicación por versión del histórico, con acceso de lectura para consumidores. BI especifica Looker Studio y valida el dashboard contra SQL. |
| Dependencias de cierre | Base curada y B/R/S materializadas, controles complementarios globales, implementación dimensional, conciliación de indicadores, EDA homologado y evaluación del [criterio P14](09_contratos_analiticos.md#criterio-operativo-p14). |

El producto conserva 2020 y 2021 en su base general. La comparación 2011–2019 frente a 2020–2021 constituye una segmentación descriptiva; no establece fechas epidemiológicas exactas ni una explicación causal automática.

El [registro de dependencias](15_pendientes_dependencias.md) identifica los resultados que todavía deben incorporarse. El [Business Understanding](01_business_understanding.md) y el [diccionario de indicadores](08_poblaciones_kpis_variables.md) desarrollan las definiciones del Canvas.
