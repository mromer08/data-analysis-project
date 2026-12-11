# Dependencias y resultados pendientes

**Revisión documental:** 1.2 (11 de diciembre de 2026). La cobertura y el diagnóstico Q01–Q15 de 132 meses están incorporados. Las reglas RD01–RD14, la clasificación funcional, B/R, las variables comunes, las condiciones de causas, los significados D/9 y la modalidad de festivos quedan definidos.

## Cierres documentales

| Componente anterior | Estado actual |
| --- | --- |
| P01 — cobertura y auditoría Q01–Q15 global | Evidencia incorporada: 132 meses y 66.794.677 filas. Solo los controles complementarios globales siguen abiertos. |
| P02 — tratamiento de identidad | Regla cerrada: ocho filas repetidas distintas y una incompleta fuera de B/R. La conciliación de sus identidades sigue abierta. |
| P03 — duración negativa y estado compuesto | Tratamiento cerrado por campo y población; implementación pendiente de evidencia. |
| P05 — diseño y catálogos de BI | [Checklist de BI](../../2-bi-analyst/docs/respuesta_checklist_bi.md) con diseño estrella, granularidad, claves, vigencias, mapeo de los 109 campos y catálogos. |
| P07 — códigos especiales | Significados documentados y contextualizados con fuentes oficiales; no requieren nueva inferencia. |
| P08 — modalidad de calendario | Ambas fechas conservadas e indicador común observado; reglas y alcance cerrados. Tabla materializada pendiente. |
| P12 — especificación predictiva | [48 campos](../../4-data-analyst-predictivo/docs/columnas_seleccionadas.csv), 18 predictores, etiqueta, filtros, disponibilidad y horizonte documentados en el [checklist predictivo](../../4-data-analyst-predictivo/docs/respuesta_checklist_predictivo.md). |
| P13 — particiones y preprocesamiento | [Especificación](../../4-data-analyst-predictivo/docs/especificacion_datos_modelado.md) e [informe predictivo](../../4-data-analyst-predictivo/resultados/README.md) con conteos, preprocesamiento y 2020 como prueba de robustez. La próxima corrida aplica `elegible_R` en el entrenamiento. |
| P14 — definición de negocio | [Criterio operativo](09_contratos_analiticos.md#criterio-operativo-p14) fijado por el Data Administrator. Recall mínimo de 60 % y costo relativo FN:FP de 3:1. |
| P15 — especificación del dashboard | [Checklist de BI](../../2-bi-analyst/docs/respuesta_checklist_bi.md) con Looker Studio, KPIs, rankings, wireframes, maqueta y pruebas definidas. S y K12–K22 se incorporan al contrato para validación con SQL. |
| Selección de columnas vacías | Exclusión analítica cerrada con evidencia global; 109 campos conservados en staging y 93 candidatos en la base analítica antes de derivados/metadatos. |

## Dependencias efectivas

| ID | Pendiente | Responsable del insumo | Evidencia de cierre |
| --- | --- | --- | --- |
| P01-C | C01–C12 sobre el histórico completo. | Data Engineering. | Conteos por período/regla, ejemplos, cobertura y reconciliación. Q01–Q15 completos no sustituyen estos controles. |
| P02 | Conciliación de identidades conservadas. | Data Administrator y Data Engineering; efecto en BI/análisis. | Evidencia que resuelva los cuatro grupos y el CRSDepTime ausente. La exclusión vigente no espera otra decisión para aplicarse. |
| P03/P04 | Aplicación del curado y materialización de B/R. | Data Engineering. | Valores analíticos inhabilitados, flags/motivos, RD01–RD14, esquema y versión, conteos conciliados sin sumar motivos superpuestos. |
| P05 | Implementación del modelo dimensional. | Data Engineering y BI Analyst. | DDL y carga de hechos y catálogos, vigencias, cardinalidad y pruebas TC13–TC17. |
| P06 | Persistencia y acceso efectivos. | Data Engineering. | Carga real, reconciliación, integridad, idempotencia, restauración y permisos; configuración de contenedores no basta. |
| P08 | Tabla histórica de festivos e integración. | Data Engineering; revisión del Data Administrator. | Materialización de reglas nominales/observadas, años adyacentes, versión/fuente y unión sin multiplicaciones. La definición del calendario ya está cerrada. |
| P09 | Normalización temporal. | Data Engineering. | Aeropuerto–zona IANA con vigencia, DST, cambio de fecha/2400 y casos de llegada. |
| P10 | Meteorología externa. | Data Analysts y Data Engineering. | Alcance y fuente de observaciones, estación/aeropuerto, corte temporal, cobertura y cruces. WeatherDelay no reemplaza esas observaciones. |
| P11 | EDA sobre base común. | Data Analyst descriptivo. | Notebook, gráficos y conclusiones con B/R y causas homologadas; conteos y KPIs conciliados. |
| P14 | Evaluación del umbral con el criterio operativo. | Data Analyst predictivo. | Selección en 2019 con el [criterio P14](09_contratos_analiticos.md#criterio-operativo-p14), umbral congelado, resultados de 2021 y robustez de 2020, comparación con referencias y veredicto de cumplimiento. |
| P15 | Aceptación del dashboard. | BI Analyst y Data Engineering. | SQL de referencia para B/R/S y K01–K22, agregados y tablero publicado. Pruebas TC01–TC18 y aceptación del equipo en el [registro de validación](../../2-bi-analyst/docs/06_registro_validacion.md). |
| P16 | Publicación conjunta. | Equipo; integración documental del Data Administrator. | Versiones efectivamente publicadas, manuales y limitaciones, resultados integrados al informe PDF y presentación. |

## Límites preservados

La fecha y los parámetros de extracción original siguen sin evidencia auténtica; no se sustituyen por la fecha del diagnóstico. El log final externo mantiene su fallo documental y los manifiestos conservan rutas históricas y referencias a índices omitidos. No se requiere repetir el diagnóstico para formalizar estas definiciones.

El [registro consolidado](18_registro_definiciones_comunes.md) separa definición cerrada de aplicación técnica. Cada cierre futuro registra responsable, fecha, versión, artefacto e impacto; no se inventan aprobaciones ni resultados por la existencia de una regla escrita.
