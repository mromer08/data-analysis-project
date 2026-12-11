# Evaluación de la administración de datos

## Resultado del rol

La entrega establece el significado, las unidades, la procedencia y las condiciones de consumo de los datos de vuelos. El diagnóstico propio acredita una evaluación sobre 68 meses y 34.128.132 registros. El inventario de fuentes, el diccionario MD/CSV, Q01–Q15, los perfiles y los manifiestos permiten relacionar hallazgos con archivos y casos concretos.

La verificación histórica registra conservación de fuentes, integridad de artefactos y linaje completo, además de cinco pruebas controladas sin fallos. Esos registros corresponden a ejecuciones anteriores; no constituyen una nueva certificación de la carpeta consolidada ni de los 132 meses.

## Correspondencia con los objetivos

| Objetivo | Aporte de la administración | Condición para aceptación del resultado analítico |
| --- | --- | --- |
| O1 — puntualidad por aerolínea | Identificadores, medidas de llegada, R y fórmulas. | Tasas conciliadas por aerolínea/período, cobertura y volumen visibles. |
| O2 — aeropuertos y rutas | Roles de origen/destino, ruta dirigida y reglas de cardinalidad. | Ranking con mínimo documentado y ausencia de doble conteo. |
| O3 — variación temporal | Cobertura mensual, calendario ISO y conservación de 2020. | Serie completa y comparaciones sobre definiciones equivalentes. |
| O4 — cancelaciones y desvíos | Estados, población B, motivo y nulabilidad contextual. | Conteos y tasas conciliados, códigos especiales sin traducciones inferidas. |

Los objetivos cuentan con una especificación documental y soporte de variables. Su respuesta estadística definitiva requiere el análisis sobre la versión común y su publicación; el diagnóstico de calidad no sustituye esas conclusiones.

## Límites y riesgos materiales

El diagnóstico propio no cubre 64 meses del histórico. La cobertura desigual modifica la composición temporal y limita las extrapolaciones. La identidad incompleta y las claves coincidentes requieren resolución antes de certificar sus poblaciones. Los faltantes operacionales no pueden convertirse en puntualidad ni las anticipaciones en errores.

Los horarios locales no son instantes UTC y las causas atribuidas al clima no equivalen a observaciones meteorológicas. Los códigos D y 9 requieren interpretación histórica respaldada. Los cruces con catálogos pueden introducir pérdida o multiplicación de filas si no se verifica su vigencia.

La evaluación predictiva depende de una lista exacta de variables, horizonte, particiones, preprocesamiento y resultados reproducibles. No se certifica la selección de un modelo con métricas comunicadas sin sus artefactos. La evaluación del dashboard requiere consultas y casos de prueba sobre la misma versión.

## Criterio de cierre

La documentación del rol y su evidencia local quedan entregadas. La aceptación integral permanece condicionada a la auditoría global, las conciliaciones del curado, el diseño e implementación dimensional, la homologación del EDA y las evaluaciones de BI y modelos. El [registro de dependencias](15_pendientes_dependencias.md) identifica responsables y evidencia de cierre.

Las siguientes versiones incorporarán resultados acreditados y sus efectos sobre las definiciones. Cada cambio conservará fecha, motivo, responsable, alcance y versión. No se atribuye al producto una mejora operacional medida ni una aceptación técnica de componentes cuya ejecución todavía no está documentada.
