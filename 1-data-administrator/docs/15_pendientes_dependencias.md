# Registro de componentes pendientes

La documentación del Data Administrator queda entregada en versión 1.0. Los componentes siguientes permanecen pendientes porque su conclusión requiere datos técnicos, resultados o artefactos aún no incorporados. Su cierre se registrará con versión y evidencia, sin sustituir el diagnóstico histórico.

| ID | Componente pendiente | Responsable del insumo | Evidencia o condición de cierre |
| --- | --- | --- | --- |
| P01 | Aceptación del histórico completo. | Data Engineering; revisión del Data Administrator. | Inventario verificable de 132 meses, hashes, esquema, resultados globales Q01–Q15 y C01–C12, ejemplos y conciliación con los 68 archivos ya evaluados. |
| P02 | Resolución de identidad de claves coincidentes e incompletas. | Data Administrator y Data Engineering; efecto en BI/análisis. | Evidencia de las cuatro parejas de filas distintas y del caso sin CRSDepTime, unidad de análisis resuelta, tratamiento versionado y pertenencia final a B/R. No requiere inventar una hora ni borrar filas por clave. |
| P03 | Tratamiento efectivo de medidas no utilizables y estados contradictorios. | Data Engineering y Data Administrator; consumidores afectados. | Reglas por campo/contexto, referencias afectadas, acción realizada y efecto en medidas y elegibilidad; conservar valor original y casos sin resolución. |
| P04 | Materialización del curado y de B/R. | Data Engineering. | Esquema y tipos, transformaciones ejecutadas, conteos por período y población, motivos superpuestos conciliados, bitácora y manifiesto de publicación. |
| P05 | Modelo dimensional y catálogos oficiales. | BI Analyst; implementación de Data Engineering. | Diagrama y diccionario físico, claves y vigencias, tablas Get Lookup identificadas de forma exacta, procedencia, cardinalidad y cobertura de cruces. |
| P06 | Carga y acceso real a la base de datos. | Data Engineering. | Ejecución PostgreSQL, conciliación de carga, integridad, idempotencia y restauración comprobadas, versión de contenedores y permisos efectivos de consulta/publicación. La configuración preparada no acredita carga real. |
| P07 | Interpretación histórica de códigos especiales. | Data Administrator, con catálogos de BI/ingeniería. | Fuente oficial y vigencia para CancellationCode D y DivAirportLandings 9, correspondencias y diferencias documentadas. Hasta entonces permanecen como códigos originales. |
| P08 | Calendario de festivos. | Data Administrator y Data Engineering; uso de BI/análisis. | Fuente federal histórica, versiones, fechas nominales/observadas, cobertura 2011–2021 y criterio de unión con FlightDate. |
| P09 | Normalización temporal. | Data Engineering; revisión del Data Administrator. | Catálogo histórico aeropuerto–zona IANA, reglas DST, tratamiento de 2400 y cambio de fecha, ambigüedades de llegada, casos de prueba y cobertura. |
| P10 | Observaciones meteorológicas externas. | Data Analysts y Data Engineering; documentación del Data Administrator. | Alcance, fuente, estación/aeropuerto, granularidad, corte temporal, permisos y cobertura definidos; integración con control de cruces. WeatherDelay no satisface por sí sola esta integración. |
| P11 | EDA homologado a la base común. | Data Analyst descriptivo. | Notebook y código con versión de entrada, KPIs recalculados según B/R, distribuciones, sensibilidad a anomalías, gráficos y conclusiones con cifras conciliadas. |
| P12 | Lista predictiva y horizonte exactos. | Data Analyst predictivo. | Lista de 48 campos con función, tipo y disponibilidad, antelación de predicción, filtros y salida requerida. No todas las columnas deben ser predictores. |
| P13 | Particiones y preprocesamiento predictivo. | Data Analyst predictivo. | Conteos por partición, justificación de la exclusión de 2020 del experimento, prevención de fuga, imputación/codificación/balanceo efectivos, semillas e hiperparámetros. |
| P14 | Evaluación y selección reproducible del modelo. | Data Analyst predictivo. | Referencia simple, al menos tres candidatos, matrices y predicciones, métricas por período/segmento, umbral de probabilidad y criterio de éxito operativo. |
| P15 | Aceptación del dashboard. | BI Analyst, con salidas de ingeniería/análisis. | Herramienta, mockup, medidas implementadas, mínimos de ranking por uso, SQL de referencia y conciliaciones de filtros, tasas, totales y casos límite. |
| P16 | Cierre de la publicación conjunta. | Equipo; integración del Data Administrator. | Ubicación y versión de dataset, modelo/dashboard, manuales efectivos y limitaciones; incorporación de resultados al CRISP-DM conjunto, PDF y presentación. |

## Limitación de procedencia

La fecha, los parámetros y las condiciones exactas de la descarga original no constan en evidencia recuperada. Su reconstrucción solo puede realizarse a partir de registros auténticos de adquisición. Si no se recuperan, el inventario conserva la limitación y la fecha de evaluación como eventos distintos, sin atribuir una fecha de descarga inventada. Esta limitación no impide documentar los archivos y hashes disponibles.

## Registro de cierre

Cada cierre debe consignar ID, responsable, fecha, versión, evidencia incorporada, impacto en reglas y documentos, y resultado de revisión. Ninguna fila se considera cerrada únicamente por la existencia de un diseño o de una cifra comunicada. Las actualizaciones documentales pueden realizarse al incorporarse los resultados sin declarar inconclusa la evidencia histórica ya entregada.
