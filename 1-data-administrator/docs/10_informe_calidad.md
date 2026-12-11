# Informe de calidad de datos

**Versión documental:** 1.1. **Diagnóstico:** 1.0.0. **Fecha de evaluación:** 10 de diciembre de 2026, America/Guatemala.

## Alcance acreditado

La ejecución externa de los programas del Data Administrator comprende **132 archivos, 66.794.677 registros, 30.096.328.380 bytes y 109 campos documentados**. Todos los registros tienen estructura válida. Los 132 meses de enero de 2011 a diciembre de 2021 están presentes; no hay períodos ausentes ni fuera del alcance.

La evaluación no modificó fuentes ni aplicó limpieza. El [resumen](../resultados/diagnostico_132_meses/resumen.json), el [inventario](../resultados/diagnostico_132_meses/inventario_archivos.csv), los [esquemas](../resultados/diagnostico_132_meses/esquemas.json) y la [cobertura](../resultados/diagnostico_132_meses/cobertura_mensual.csv) delimitan los datos medidos. La presencia de todos los meses acredita cobertura del extracto recibido, sin afirmar exhaustividad respecto a todas las operaciones del país.

## Q01–Q15

| Control | Evaluaciones | Incumplimientos |
| --- | ---: | ---: |
| Q01 | 66.794.677 | 0 |
| Q02 | 66.794.677 | 0 |
| Q03 | 66.794.677 | 0 |
| Q04 | 264.630.844 | 0 |
| Q05 | 396.300.575 | 0 |
| Q06 | 65.538.985 | 0 |
| Q07 | 65.347.026 | 0 |
| Q08 | 155.479 | 0 |
| Q09 | 1.291.832 | 0 |
| Q10 | 66.794.677 | 1 |
| Q11 | 66.794.677 | 0 |
| Q12 | 65.347.379 | 353 |
| Q13 | 2.051.501.335 | 0 |
| Q14 | 586.961.584 | 17 |
| Q15 | 66.794.677 | 0 |

Las evaluaciones corresponden a filas, celdas o ternas según el control; no se suman como un denominador común. El [detalle](../resultados/diagnostico_132_meses/controles_calidad.csv) conserva las severidades históricas. La clasificación funcional y su acción se establecen en [RD01–RD14](07_calidad_depuracion.md).

## Estados y ausencias

| Contexto | Registros |
| --- | ---: |
| Regular 0/0 | 65.347.379 |
| Cancelado 1/0 | 1.291.819 |
| Desviado 0/1 | 155.466 |
| Cancelado y desviado 1/1 | 13 |

No se registraron estados indeterminados. Q08 y Q09 incluyen respectivamente a todos los indicadores Diverted=1 y Cancelled=1, por lo que incluyen también los 13 registros compuestos. No se interpreta esa diferencia como doble conteo del inventario.

Q12 localizó 353 regulares sin ArrDelay. Estos registros no se clasifican como puntuales ni pertenecen a R sin las tres medidas coherentes. Las [ausencias por contexto](../resultados/diagnostico_132_meses/ausencias_por_contexto.csv) permiten distinguir aplicación y completitud. La pertenencia final a B/R requiere las banderas del curado y conciliación de motivos.

## Duplicados e identificación

No se detectaron duplicados exactos en el diagnóstico global. Se registraron 66.794.676 claves completas y 66.794.672 combinaciones completas distintas: cuatro grupos, ocho filas de contenido diferente.

| Clave coincidente | Referencias en inventario completo |
| --- | --- |
| 2017-05-21, F9 170, 11292–14100, 1855 | F080:57164 y F080:57178 |
| 2017-07-05, AS 608, 14747–12889, 2150 | F082:2513 y F082:2514 |
| 2017-11-16, OO 4529, 13487–11337, 1945 | F075:277107 y F075:277108 |
| 2018-06-21, YX 3624, 11292–15919, 2007 | F093:310191 y F093:310192 |

Los grupos se conservan y sus ocho filas quedan fuera de B/R hasta conciliar identidad. No se elimina una fila por orden de aparición ni se considera que una huella distinta pruebe un vuelo distinto. El [CSV de claves](../resultados/diagnostico_132_meses/colisiones_clave.csv) y el [contraste externo](../metadatos/verificacion_132_meses/05_contraste_68_vs_132_y_validaciones.json) respaldan los grupos.

La única clave incompleta corresponde a F022:326398, 2012-07-12, WN 935, CRSDepTime ausente. Se conserva y queda fuera de B/R con motivo específico, sin reconstruir la hora. Su [evidencia](../resultados/diagnostico_132_meses/incidencias_clave_incompleta.csv) contiene referencia estable y huella.

## Duraciones, extremos y campos especiales

Q14 localizó **8 CRSElapsedTime negativos y 9 DivActualElapsedTime negativos**. Los mínimos son -292 y -978 minutos respectivamente. Los [17 casos](../resultados/diagnostico_132_meses/incidencias_medidas_negativas.csv) tienen tratamiento definitivo: original preservado, medida analítica NULL y exclusión de cálculos que la requieren. No se excluye toda la operación por un único campo.

Los máximos de DepDelay y ArrDelay aumentaron de 3.072/3.069 en la evaluación de 68 meses a **3.890/3.864 minutos**. Los mínimos permanecieron en -251/-411. Las medianas pasaron de -1/-4 a -2/-5. Los extremos se conservan con advertencias; los negativos de estas demoras son anticipaciones válidas.

La columna física adicional y las 16 columnas Div4/Div5 carecen de valores en todo el histórico. Se excluyen de consumo, manteniendo conservación y registro. Los campos Div3 contienen información y no se retiran por un porcentaje redondeado de ausencia.

Se registran 238.705 códigos D y 8.761 valores DivAirportLandings=9. Sus significados oficiales y el contexto de 2020 se documentan en [códigos y referencias](17_codigos_y_referencias.md). Estos datos no constituyen errores por su frecuencia.

## Comparación y verificación externa

El [contraste recibido](../metadatos/verificacion_132_meses/05_contraste_68_vs_132_y_validaciones.json) registra 68 archivos comunes con hashes, conteos y controles idénticos. La ampliación añade los 64 meses restantes y nuevos hallazgos; no es evidencia de deterioro de los mismos archivos.

Los logs registran cinco pruebas originales satisfactorias y una primera verificación de integridad, fuentes, documentos y linaje completa. La verificación final posterior falló por un enlace desde la revisión de identidad a un informe comparativo no generado. El [log fallido](../metadatos/verificacion_132_meses/04_verificar_entrega_final.log) se conserva. Los textos generados automáticamente contienen además frases genéricas que aluden a meses ausentes o ausencia de colisiones; prevalecen los resultados tabulares y el resumen global. La redacción de GENERAL corrige esas afirmaciones, sin alterar artefactos históricos.

El índice completo de linaje de 2.798.457.775 bytes no está incluido en el paquete reducido. Su hash declarado y su exclusión se conservan en el manifiesto externo. La integridad externa registrada no constituye una nueva verificación local de ese índice omitido.

## Dictamen por etapa

La cobertura y el diagnóstico Q01–Q15 del extracto completo quedan documentados. Las reglas de depuración, elegibilidad, causas y columnas quedan definidas. Permanecen pendientes la evidencia global C01–C12, los conteos de B/R materializados, las conciliaciones de curado/carga y la aceptación de consumidores. La existencia de advertencias o medidas inhabilitadas no invalida todos los usos de RAW; la publicación exige que cada error conocido esté contenido en el uso afectado.
