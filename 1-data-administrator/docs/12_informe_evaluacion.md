# Evaluación de la administración de datos

**Versión documental:** 1.1.

## Resultado del rol

La entrega documenta significado, procedencia, unidades, calidad y condiciones de consumo del histórico BTS 2011–2021. La ejecución externa de los programas del rol abarca 132 meses y 66.794.677 registros, con todos los períodos esperados y cero filas de estructura inválida.

Se dispone de inventario, diccionario MD/CSV, perfiles, Q01–Q15, cobertura, frecuencias, duplicados, claves e incidencias. Los resultados localizan una clave incompleta, 353 regulares sin ArrDelay y 17 medidas negativas; existen cuatro grupos de claves coincidentes y 13 estados compuestos.

Las reglas RD01–RD14, B/R, las variables comunes y sus condiciones quedan definidas. La selección excluye campos completamente vacíos de consumo y conserva las fuentes. Los códigos D/9 cuentan con interpretación oficial; el calendario conserva ambas fechas y utiliza la observada como indicador común.

## Verificación y límites

Los logs externos registran cinco pruebas originales satisfactorias y una primera verificación completa de integridad y linaje. La verificación final falló por un enlace documental ausente. Su resultado se conserva y no se presenta como verificación final exitosa ni como una nueva comprobación local de índices omitidos.

El contraste recibido registra igualdad de hashes, conteos y controles en los 68 archivos comunes. El diagnóstico completo amplía la evidencia, pero no equivale a una limpieza ni a una aceptación del curado. Los conteos B/R, los motivos superpuestos y los efectos por medida requieren sus resultados materializados.

## Correspondencia con objetivos

| Objetivo | Aporte de la administración | Aceptación del resultado consumidor |
| --- | --- | --- |
| O1 — puntualidad por aerolínea | Identidad, medidas de llegada, R y fórmulas. | Tasas conciliadas por aerolínea/período, con volumen visible. |
| O2 — aeropuertos y rutas | Roles diferenciados, ruta dirigida y cardinalidad. | Ranking con mínimo documentado y sin doble conteo. |
| O3 — evolución temporal | 132 meses, calendario ISO y conservación de 2020. | Series con población equivalente y contexto temporal. |
| O4 — cancelaciones/desvíos | B, estados, códigos y faltantes contextuales. | Conteos y tasas conciliados; estado compuesto separado. |

## Riesgos y cierre

La identidad de las ocho filas coincidentes y de la clave incompleta no se presume resuelta: su exclusión de B/R sí está definida. El estado compuesto se conserva sin declararlo físicamente imposible. Los nulos de llegada no son puntualidad y las anticipaciones no son duraciones negativas.

La normalización UTC y la meteorología necesitan fuentes y cruces verificables. La lista predictiva, su horizonte y la evaluación reproducible permanecen a cargo de sus productores. La calidad de datos no acredita por sí sola la exactitud de un modelo ni el cumplimiento del dashboard.

La administración entrega su documentación y diagnóstico completo. La aceptación integrada requiere controles complementarios globales, curado, persistencia y conciliación de consumidores. El [registro de dependencias](15_pendientes_dependencias.md) identifica únicamente esos componentes efectivos. Los cambios posteriores conservarán versión, responsable, evidencia e impacto.
