# Administración de datos del proyecto de vuelos BTS

**Grupo 3 · Manuel, Data Administrator · Versión 1.1 · 10 de diciembre de 2026.**

## Alcance y responsabilidad

La administración de datos establece significado, procedencia, calidad, gobierno y condiciones de consumo para enero de 2011–diciembre de 2021. La documentación integra las seis fases CRISP-DM y distingue evidencia de diagnóstico, definición documental y aplicación efectiva del ETL.

Los programas del rol cuentan con una ejecución externa sobre **132 meses y 66.794.677 registros**, con 109 campos documentados, estructura válida y cobertura mensual completa del extracto recibido. Se conservan los antecedentes de once y 68 meses. Los originales no se modificaron y el diagnóstico no aplicó limpieza.

## 1. Business Understanding

El producto apoya la identificación de diferencias históricas de puntualidad, retrasos e interrupciones entre aerolíneas, aeropuertos, rutas y períodos. Los objetivos O1–O4 cubren puntualidad por aerolínea, concentración de retrasos por aeropuerto/ruta, variaciones temporales y cancelaciones/desvíos.

El [Business Understanding](docs/01_business_understanding.md) y el [Canvas](docs/02_canvas_data_product.md) relacionan problema, usuarios funcionales, preguntas de negocio, requerimientos, medidas y criterios de éxito. Las metas se centran en cobertura, coherencia y trazabilidad del producto; no se atribuye una reducción operacional real a una intervención inexistente.

## 2. Data Understanding

La fuente principal es BTS y su [README original](data/readme.html). El [inventario](docs/03_inventario_procedencia.md) documenta los 132 archivos y los límites de la adquisición; el [diccionario](docs/04_diccionario_datos.md) presenta los 109 campos, unidades, representación y políticas.

Q01–Q15 se ejecutaron sobre todo el histórico recibido. Se observaron una clave incompleta, 353 regulares sin ArrDelay y 17 medidas negativas. No se encontraron duplicados exactos; cuatro claves coincidentes contienen ocho filas diferentes. Existen 13 registros con ambos estados de cancelación y desvío.

El [informe de calidad](docs/10_informe_calidad.md) integra esas cifras y las verificaciones externas. Los 68 archivos comunes conservan hashes, conteos y controles según el contraste recibido. La primera verificación externa fue satisfactoria; la final falló por un enlace documental ausente. Los registros originales se preservan, sin convertir ese fallo en un éxito.

## 3. Data Preparation

Las [reglas definitivas RD01–RD14](docs/07_calidad_depuracion.md) conservan RAW, interpretan nulos por contexto, admiten anticipaciones, separan copia exacta y coincidencia de clave y restringen solo los usos afectados por medidas no válidas. Las 17 medidas negativas se inhabilitan en su representación analítica sin eliminar toda la fila.

La [selección](docs/05_seleccion_columnas.md) conserva 109 campos en staging y excluye de consumo la columna física sin nombre y 16 columnas Div4/Div5 vacías en todo el histórico. Los campos Div3 con información se conservan.

El [contrato común](docs/08_poblaciones_kpis_variables.md) define B/R y K01–K11. Las ocho filas de claves coincidentes, la clave incompleta y los estados compuestos quedan fuera de B/R hasta resolver los motivos pertinentes. La población R exige además operación regular y terna de llegada presente y coherente. Los conteos finales requieren materializar las condiciones y sus solapamientos.

retraso_total utiliza ArrDelayMinutes sobre R. retraso_total_causas solo se calcula en R retrasada con cinco causas válidas y diferencia máxima de 0,5 minutos respecto a la demora de llegada. El calendario conserva fechas nominales/observadas y utiliza observadas para el indicador común. Los códigos D y 9 tienen [significados oficiales documentados](docs/17_codigos_y_referencias.md), incluido el contexto de 2020.

Las definiciones quedan cerradas; las transformaciones efectivamente ejecutadas, los controles complementarios globales y las tablas de calendario/zonas/clima requieren sus propios artefactos.

## 4. Modeling

La administración aporta identidad, diccionario, reglas de cardinalidad y contratos. El modelo dimensional requiere diseño físico de BI, catálogos y ejecución SQL de ingeniería; su existencia no se deduce de una especificación.

El [contrato analítico](docs/09_contratos_analiticos.md) separa predictores disponibles antes de salida, etiqueta ArrDel15, validación y procedencia. Las transformaciones aprendidas utilizan solo entrenamiento. La lista exacta de 48 campos, la antelación de predicción y los artefactos de tres modelos requieren al analista predictivo; no se inventan variables ni métricas verificadas.

## 5. Evaluation

La cobertura y el diagnóstico completo están documentados. La aceptación de una salida exige conteos reconciliados, ausencia de multiplicaciones no explicadas y de errores conocidos sin tratamiento en el uso publicado, además de coherencia entre reglas y ejecución.

El [informe de evaluación](docs/12_informe_evaluacion.md) distingue el cierre documental y diagnóstico de la aceptación del curado, SQL, dashboard y modelos. Las tasas se comparan con las mismas poblaciones, filtros y denominadores; los perfiles históricos no se reinterpretan como KPIs de B/R materializadas.

## 6. Deployment

El paquete conserva programas, pruebas, README y resultados existentes de tres evaluaciones. El [manual técnico](docs/13_manual_tecnico.md) documenta reproducción posterior; el [gobierno](docs/06_gobierno_datos.md) fija responsabilidades, versiones, acceso y mantenimiento.

Los resultados y logs externos se incorporaron sin nuevos diagnósticos, pruebas, cargas ni entrenamientos. Los índices completos de linaje y los originales no se duplican; los manifiestos mantienen su alcance histórico. La publicación efectiva requiere resultados de ingeniería, BI y análisis.

La [matriz de entregables](docs/14_matriz_entregables.md), el [registro de definiciones comunes](docs/18_registro_definiciones_comunes.md) y las [dependencias](docs/15_pendientes_dependencias.md) permiten incorporar los productos restantes al informe conjunto y a la presentación sin mantener como pendientes decisiones ya cerradas.
