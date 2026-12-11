# Administración de datos del proyecto de vuelos BTS

**Grupo 3 · Data Administrator: Manuel · Versión documental 1.0 · 10 de diciembre de 2026.**

## Alcance y responsabilidad

El proyecto estudia las operaciones aéreas reportadas a BTS entre enero de 2011 y diciembre de 2021. La administración de datos establece el significado, la procedencia, la calidad y las condiciones de uso de la información. La documentación integra las seis fases de CRISP-DM y diferencia los resultados disponibles de los componentes cuya conclusión requiere productos de ingeniería, análisis o BI.

La evidencia propia comprende 68 archivos mensuales, 34.128.132 registros y 109 campos documentados. El inventario técnico del histórico completo refiere 132 archivos y 66.794.677 registros; no constituye una evaluación global ejecutada por el Data Administrator. Los originales permanecieron sin modificaciones y el diagnóstico no aplicó limpieza sobre ellos.

## 1. Business Understanding

La decisión que se apoya es la identificación de diferencias históricas de puntualidad, retrasos e interrupciones operacionales entre aerolíneas, aeropuertos, rutas y períodos. Los usuarios funcionales son equipos de planificación y seguimiento del desempeño operacional. El producto constituye un apoyo analítico académico; no acredita resultados económicos ni mejoras operacionales reales.

Los objetivos son comparar puntualidad por aerolínea, localizar concentración de retrasos por aeropuerto y ruta dirigida, caracterizar variaciones temporales y describir cancelaciones y desvíos. La evaluación exige medidas con poblaciones y denominadores explícitos, cobertura visible y resultados reproducibles. El [Business Understanding](docs/01_business_understanding.md) desarrolla problema, requerimientos, criterios de éxito y organización; el [Canvas](docs/02_canvas_data_product.md) relaciona usuarios, valor, entradas, productos y riesgos.

## 2. Data Understanding

La fuente principal corresponde a los archivos mensuales de vuelos de BTS y su [README original](data/readme.html). El [inventario de procedencia](docs/03_inventario_procedencia.md) registra alcance y limitaciones; el [diccionario](docs/04_diccionario_datos.md) describe nombres, unidades, contexto y disponibilidad temporal.

Se conservan dos evaluaciones: once diciembres con 5.529.259 registros y una ampliación a 68 meses con 34.128.132. La ampliación confirma una estructura uniforme y conserva sin cambios los once archivos iniciales según la verificación histórica. No representa un muestreo aleatorio ni permite estimar por sí sola indicadores de todo el período.

El diagnóstico implementa Q01–Q15, perfiles por columna y archivo, cobertura mensual, ausencias por contexto, frecuencias, duplicados exactos e identificación por clave candidata. La evaluación ampliada localizó una identidad incompleta y dos medidas negativas. No detectó duplicados exactos ni colisiones de claves completas en esa cobertura. El [informe de calidad](docs/10_informe_calidad.md) presenta resultados, referencias e impacto.

## 3. Data Preparation

La preparación se rige por la preservación de RAW, el linaje técnico, el tratamiento contextual de ausencias y la separación entre anomalía, rechazo técnico y exclusión de un uso analítico. Las anticipaciones conservan su signo; cancelados y desviados permanecen en los análisis pertinentes; los extremos no se eliminan automáticamente.

La [selección de columnas](docs/05_seleccion_columnas.md) conserva el esquema completo para validación y establece un mapeo descriptivo de 51 campos. La lista predictiva exacta de 48 campos y el esquema físico de BI requieren sus especificaciones antes de cerrar la unión curada. Las [reglas de depuración](docs/07_calidad_depuracion.md) distinguen decisiones documentales de transformaciones ejecutadas.

Se define B como población con identidad conciliada, fecha válida y estados consistentes; R añade operación regular y medidas de llegada completas y coherentes. Las tasas, variables derivadas y exclusiones se especifican en el [contrato común](docs/08_poblaciones_kpis_variables.md). Los resultados históricos adjuntos todavía no materializan B/R.

La normalización UTC, festivos y meteorología requieren fuentes, vigencias y reglas de integración. Su ausencia no se sustituye por valores supuestos. El dataset curado completo, las conciliaciones y la publicación efectiva permanecen pendientes de los resultados de ingeniería.

## 4. Modeling

El componente dimensional requiere una tabla de hechos con granularidad explícita y dimensiones de calendario, aerolínea y aeropuertos diferenciados por origen y destino. La administración de datos aporta identidad, diccionario, reglas y criterios de cardinalidad; el diseño físico, los catálogos oficiales y su implementación SQL corresponden a BI e ingeniería.

Para la clasificación de retrasos, la etiqueta positiva representa una llegada evaluable con demora de al menos 15 minutos. Las variables posteriores a la salida no son predictores admisibles para un horizonte anterior a ella. El [contrato analítico](docs/09_contratos_analiticos.md) separa etiqueta, predictores, validación y procedencia, y exige ajuste del preprocesamiento exclusivamente con entrenamiento.

La reproducción y comparación de los modelos requieren código, selección exacta, particiones, configuración y resultados del analista predictivo. Esta entrega no presenta entrenamientos ni métricas de modelos como resultados propios verificados.

## 5. Evaluation

La evaluación del rol se apoya en la estructura documentada, la localización de incidencias, la preservación de fuentes y la integridad registrada en las validaciones históricas. Los quince controles tienen resultados disponibles para 68 meses; la ausencia de fallos en un control se interpreta dentro de su población aplicable.

La aceptación del producto completo requiere Q01–Q15 y controles complementarios sobre 132 meses, conciliación de las capas, verificación de KPIs con SQL y evaluación reproducible de modelos. El [informe de evaluación](docs/12_informe_evaluacion.md) distingue cumplimiento documental, evidencia disponible y límites de aceptación.

## 6. Deployment

El paquete incluye documentación, programas originales, pruebas y resultados existentes. El [manual técnico](docs/13_manual_tecnico.md) permite preparar ejecuciones posteriores sin sobrescribir la evidencia. El [gobierno de datos](docs/06_gobierno_datos.md) establece responsabilidades, versionado, conservación, control de cambios y criterios de acceso.

El despliegue integrado requiere la carga real de base de datos, permisos efectivos, dashboard y documentación de operación de sus responsables. La incorporación de sus artefactos permitirá cerrar la aceptación global y producir el documento conjunto en PDF y la presentación. La [matriz de entregables](docs/14_matriz_entregables.md) y el [registro de dependencias](docs/15_pendientes_dependencias.md) conservan el estado verificable de cada componente.

## Evidencia de la versión

Los [resultados ampliados](resultados/diagnostico_68_meses/resumen.json), sus [manifiestos](resultados/diagnostico_68_meses/manifiesto_ejecucion.json) y la [validación histórica](metadatos/validacion_historica_68_meses.json) respaldan el alcance medido. La consolidación documental no añade diagnósticos, pruebas, cargas ni entrenamientos. Las fechas UTC de los artefactos se conservan; su fecha local corresponde al 10 de diciembre de 2026 en America/Guatemala.
