# Síntesis para la presentación del Data Administrator

## Lámina 1. Aporte del rol

La administración de datos proporciona un significado común y verificable para los análisis del proyecto. El aporte comprende inventario, diccionario, metadatos, calidad, depuración documentada, gobierno, versionado e integración CRISP-DM. Los cuatro objetivos se relacionan con puntualidad, aeropuertos y rutas, evolución temporal e interrupciones operacionales.

## Lámina 2. Fuente y alcance acreditado

La fuente es BTS y el período del Grupo 3 abarca todos los meses de 2011–2021. El diagnóstico propio contiene 68 meses y 34.128.132 registros; el histórico completo de referencia contiene 132 meses y 66.794.677. La presentación diferencia estas dos coberturas y no atribuye los resultados parciales al histórico completo. Los 109 campos se documentan en MD y CSV, con README e inventario de origen.

## Lámina 3. Evidencia de calidad

Q01–Q15 evalúan estructura, calendario, períodos, indicadores, horarios, demoras, estados, identificación y medidas. La evaluación propia localizó una clave incompleta y dos duraciones negativas; no detectó duplicados exactos ni colisiones de claves completas. Cada hallazgo mantiene referencia al archivo y ordinal. Los perfiles y las ausencias se interpretan según contexto.

## Lámina 4. Criterios de tratamiento

Las anticipaciones conservan sus valores negativos. Los nulos no se convierten en cero por defecto; los cancelados y desviados permanecen disponibles para sus indicadores. Las coincidencias de clave no se eliminan automáticamente y las demoras extremas son señales de revisión. El diagnóstico no modificó los originales ni ejecutó un curado.

## Lámina 5. Comparabilidad y reproducción

B distingue operaciones con identidad y estados conciliados; R incorpora llegadas regulares con medidas completas y coherentes. La puntualidad se calcula sobre R y las cancelaciones sobre B. Los contratos separan indicadores, predictores, etiquetas y procedencia. Scripts, resultados y manifiestos permiten revisar el trabajo; las verificaciones adjuntas pertenecen a ejecuciones históricas.

## Lámina 6. Integración y cierre

La entrega contiene los documentos finales del rol y la evidencia disponible. La aceptación del histórico completo, el curado, el modelo dimensional, el dashboard y los modelos predictivos se completa con los resultados de sus responsables. Festivos, zonas horarias y clima requieren fuentes y reglas verificables. La exposición evita presentar configuraciones preparadas o resultados comunicados como implementaciones acreditadas.

## Evidencia para la defensa

El [informe de calidad](10_informe_calidad.md) sustenta los conteos y casos; el [contrato común](08_poblaciones_kpis_variables.md) sustenta denominadores y reglas; el [manual técnico](13_manual_tecnico.md) explica reproducción y límites. El [registro de dependencias](15_pendientes_dependencias.md) permite explicar el alcance de cierre sin atribuir resultados ajenos como propios.
