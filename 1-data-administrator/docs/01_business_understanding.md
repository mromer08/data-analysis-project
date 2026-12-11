# Business Understanding

**Grupo:** 3. **Período:** enero de 2011–diciembre de 2021. **Revisión documental:** 1.2.

## Problema y decisión que se apoya

El desempeño operacional de los vuelos presenta diferencias entre aerolíneas, aeropuertos, rutas y períodos. Para identificar los segmentos que requieren investigación se necesita una base comparable que distinga vuelos programados, cancelaciones, desvíos y llegadas evaluables. La mezcla de estas poblaciones o el tratamiento de faltantes como puntualidad puede producir conclusiones incorrectas.

El producto académico apoya la priorización de segmentos y períodos con mayor incidencia o severidad de demoras, cancelaciones y desvíos. Los usuarios funcionales corresponden a responsables de planificación y desempeño operacional y a analistas de operaciones. El equipo de BI y análisis actúa como consumidor técnico de la base y como evaluador del producto en el contexto académico.

El resultado esperado es un dashboard histórico respaldado por datos trazables y definiciones reproducibles. El estudio permite investigar y orientar mejoras; no mide una reducción operacional causada por una intervención que no forma parte del proyecto.

## Objetivos y requerimientos analíticos

| ID | Objetivo de negocio | Interrogante | Requerimiento de información |
| --- | --- | --- | --- |
| O1 | Comparar puntualidad entre aerolíneas. | ¿Qué diferencias presentan las aerolíneas durante períodos comparables? | Volumen, población R, puntualidad, demora no negativa y diferencia con signo por aerolínea y período. |
| O2 | Identificar aeropuertos y rutas con mayor incidencia de retrasos. | ¿Qué segmentos concentran mayor proporción y cantidad de demoras? | Origen y destino diferenciados, ruta dirigida, denominadores, severidad y criterio visible de ranking. |
| O3 | Examinar variaciones mensuales y anuales. | ¿Cómo cambia el desempeño entre meses y años? | Calendario, series mensuales, cobertura, volumen y comparación de 2011–2019 con 2020–2021. |
| O4 | Comparar cancelaciones y desvíos. | ¿Qué diferencias existen por aerolínea y aeropuerto? | Población B, estados, motivos, tasas y cantidades excluidas o pendientes de resolución. |

El análisis de causas reportadas complementa estos objetivos. La clasificación de llegada con demora de al menos 15 minutos incorpora una tarea predictiva diferenciada, con población y disponibilidad temporal documentadas.

## Indicadores, referencia y criterios de éxito

Se utilizan volumen B, llegadas evaluables R, puntualidad sobre R, retraso de al menos 15 minutos sobre R, cancelaciones y desvíos sobre B, demora media no negativa, diferencia media con signo y severidad entre retrasados. Las fórmulas y reglas de agregación se establecen en el [contrato de indicadores](08_poblaciones_kpis_variables.md).

La referencia de comparación es la misma población, definición y período, desagregada por segmentos. No existe una línea base de mejora operacional validada que permita establecer una meta empresarial de reducción de retrasos. Las metas de esta entrega corresponden a la verificabilidad del producto:

| Criterio | Condición de aceptación |
| --- | --- |
| Cobertura | Los 132 períodos se encuentran inventariados y conciliados en la versión final; cualquier ausencia queda explícita. |
| Relevancia | Los cuatro objetivos disponen de indicadores y salidas que permiten responder sus interrogantes o declarar una limitación sustentada. |
| Coherencia | SQL de referencia, agregados analíticos y dashboard utilizan las mismas poblaciones, filtros, numeradores y denominadores. |
| Trazabilidad | Cada versión identifica fuentes, código, reglas y resultados; las incidencias conservan referencia al origen. |
| Calidad | No hay pérdidas o multiplicaciones de filas sin explicación y cada incumplimiento tiene tratamiento o limitación documentada. |
| Comunicación | Las tasas muestran población, volumen y período; las cifras desconocidas no se representan como cero. |
| Priorización predictiva | Detectar al menos el 60 % de los retrasos de llegada en la prueba principal de 2021. Al elegir el umbral con la validación de 2019, cada retraso omitido pesa como tres falsas alertas. [Criterio P14](09_contratos_analiticos.md#criterio-operativo-p14). |

Los programas del Data Administrator cuentan con una ejecución externa sobre 132 meses y 66.794.677 registros. La cobertura y Q01–Q15 globales quedan documentados. La aceptación del curado y de los indicadores publicados requiere evidencia de integración y consumo. La evaluación predictiva con el criterio P14 está pendiente.

## Situación, recursos y restricciones

La fuente principal es Reporting Carrier On-Time Performance de BTS TranStats. El inventario general de referencia contiene 132 CSV y 66.794.677 registros, sin filtros de exclusión sobre los originales según el estado técnico disponible. La fecha y parámetros exactos de la extracción original no se encuentran acreditados.

El diagnóstico del rol utiliza Python y biblioteca estándar. La infraestructura general corresponde a PostgreSQL 17 y Docker Compose, con capas de control, calidad, staging, curado, modelo dimensional y publicación. La carga completa y su aceptación permanecen pendientes de los resultados de ingeniería. El dashboard y su diseño físico corresponden a BI.

Las restricciones principales son el volumen de datos, la heterogeneidad de aplicación de campos, la disponibilidad histórica de atributos, las zonas horarias, los cambios de distribución de 2020–2021 y la ausencia de observaciones meteorológicas externas incorporadas. `WeatherDelay` registra demora atribuida al clima; no permite reconstruir por sí solo el fenómeno meteorológico.

## Organización y hitos

| Hito | Responsable principal | Estado y evidencia |
| --- | --- | --- |
| Inventario, diccionario y diagnóstico propio | Data Administrator | Ejecutado sobre 132 meses en entorno externo; resultados y logs adjuntos. |
| Contrato documental y gobierno | Data Administrator | Entregado en esta versión; las modificaciones posteriores conservarán historial. |
| Integración, curado y controles de los 132 meses | Data Engineering, con revisión del Data Administrator | Q01–Q15 completos incorporados; curado, controles complementarios, reconciliación y artefactos finales pendientes. |
| Modelo dimensional y dashboard | BI Analyst y Data Engineering | Diseño, catálogos y criterios documentados. Pendientes la carga, el tablero y la aceptación con SQL. |
| EDA y análisis predictivo sobre la base común | Data Analysts | EDA disponible como contraste y experimento predictivo publicado. Pendientes la homologación del EDA con el curado y la evaluación del criterio P14. |
| Informe CRISP-DM integrado y presentación | Equipo; integración documental del Data Administrator | Estructura disponible; cierre condicionado a los resultados anteriores. |

El esfuerzo restante se concentra en la integración y aceptación de resultados, no en repetir el diagnóstico histórico ya realizado. La documentación incorpora nuevas versiones conforme se acreditan los componentes pendientes.
