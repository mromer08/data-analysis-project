# Registro consolidado de definiciones comunes

**Contrato del Data Administrator, revisión documental 1.2.** La tabla registra las definiciones, las decisiones y la evidencia disponible para los consumidores. La aceptación técnica se acredita mediante los resultados de cada implementación.

| ID | Definición consolidada | Estado documental | Evidencia o aplicación |
| --- | --- | --- | --- |
| DC01 | Histórico completo de enero de 2011 a diciembre de 2021, incluidos 2020 y 2021. | Cerrada. | 132 archivos y 66.794.677 registros evaluados con los programas del rol. |
| DC02 | RD01–RD14 conservan fuente, separan anomalía y exclusión y fijan tratamiento por uso. | Cerrada. | [Reglas definitivas](07_calidad_depuracion.md); aplicación del curado pendiente de su bitácora. |
| DC03 | Duplicado exacto: un representante después de verificar contenido, con todos los vínculos al origen. Clave repetida distinta: no se elimina. | Cerrada. | Cero duplicados exactos y cuatro grupos con ocho filas distintas. |
| DC04 | Ocho filas de claves repetidas y una clave incompleta permanecen fuera de B/R hasta conciliar identidad. | Cerrada; conciliación de casos pendiente. | [Contrato B/R](08_poblaciones_kpis_variables.md) e incidencias con referencia estable. |
| DC05 | Nulos contextuales sin imputación general; salida ausente no invalida automáticamente llegada. | Cerrada. | Matriz por estado y condición de llegada; 353 regulares sin ArrDelay. |
| DC06 | Duración negativa: valor analítico NULL y exclusión de ese cálculo; demoras negativas válidas; extremos sin recorte. | Cerrada. | 17 medidas negativas localizadas; banderas del curado pendientes de materialización. |
| DC07 | Estado 1/1 conservado y separado, sin prioridad automática, fuera de B/R. | Cerrada. | 13 casos; advertencia de estado compuesto, no prueba de imposibilidad física. |
| DC08 | Calidad: reconciliación total, cero error no tratado en el uso publicado, trazabilidad y condiciones de población cumplidas. | Cerrada. | [Criterios de aceptación](07_calidad_depuracion.md); aceptación del curado requiere resultados. |
| DC09 | Errores, advertencias e informativos se distinguen de severidades históricas. | Cerrada. | [Clasificación por control](../metadatos/clasificacion_incidencias.csv). |
| DC10 | B exige identidad/fecha/estado válidos; R añade operación regular y terna de llegada completa y coherente. | Cerrada. | R v1.1 verificada en 65.347.021 llegadas. Conciliación de B/R contra el SQL del tablero pendiente. |
| DC11 | retraso_total=ArrDelayMinutes en R; categorías, severidad, calendario ISO y puntualidad tienen fórmulas comunes. | Cerrada. | [Variables comunes](08_poblaciones_kpis_variables.md) y diccionario CSV de derivados. |
| DC12 | retraso_total_causas solo en R retrasada, con cinco causas presentes, finitas y no negativas y diferencia <=0,5 minutos respecto a ArrDelayMinutes. | Cerrada. | Sin COALESCE ni sumas parciales; fuera de condiciones devuelve NULL. |
| DC13 | CancellationCode D significa seguridad con contexto COVID-19 documentado; DivAirportLandings 9 significa retorno aéreo al origen y cancelación final. | Cerrada. | [Referencias oficiales](17_codigos_y_referencias.md). |
| DC14 | Staging conserva 109 campos; consumo excluye columna física vacía y 16 Div4/Div5 vacías. Selección por necesidad, semántica y disponibilidad. | Criterio cerrado. | Evidencia global de vacío y especificaciones disponibles en [selección](05_seleccion_columnas.md). |
| DC15 | Se conservan fechas nominales y observadas; indicador común utiliza observadas y contempla cambios de año y Juneteenth desde 2021. | Cerrada. | Reglas tabulares; catálogo materializado y unión pendientes de ejecución. |
| DC16 | Diccionario actualizado con cobertura completa, significado de códigos, tratamiento por campo, usos y variables comunes. | Entregado. | [Diccionario MD](04_diccionario_datos.md), CSV definitivo de 109 campos y CSV de derivados. |
| DC17 | KPIs K01–K11 conservan poblaciones, denominadores nulos y agregación por numeradores/denominadores. | Fórmulas revisadas con BI. | K01 se concilia contra SQL, K02 usa la referencia de R v1.1 y K11 se muestra en los niveles precalculados. [Revisión BI](../../2-bi-analyst/docs/03_kpis_y_variables.md#1-validación-de-k01k11-documentados-por-manuel). |
| DC18 | Etiqueta ArrDel15 coherente en R con horario programado completo; predicción el día del vuelo antes de la salida programada; transformaciones aprendidas solo en entrenamiento. | Especificado. | [Contrato predictivo](09_contratos_analiticos.md#análisis-predictivo) e insumos de P12–P13 incorporados. |
| DC19 | P14 exige recall de al menos 60 % y pondera cada FN con 3 y cada FP con 1. | Definido por el Data Administrator. | Ajuste del umbral en 2019 y evaluación en 2021 según el [criterio P14](09_contratos_analiticos.md#criterio-operativo-p14). |
| DC20 | S identifica salidas evaluables. K12–K22 incorporan puntualidad de salida, severidad, causas, duración, cancelación y retorno, entre otras medidas. | Definiciones aceptadas para validación técnica. | [Población S](08_poblaciones_kpis_variables.md#definición-de-s), [K12–K22](../../2-bi-analyst/docs/03_kpis_y_variables.md#2-kpis-adicionales) y [observaciones de BI](../../2-bi-analyst/docs/06_registro_validacion.md#2-observaciones). Valores y tablero pendientes de aceptación contra SQL. |

## Correspondencia entre productores y consumidores

El Data Administrator mantiene las definiciones y clasificaciones; Data Engineering las representa en el ETL y aporta conteos, banderas y bitácoras. BI implementa el modelo y las métricas con los mismos denominadores. El análisis descriptivo utiliza esas poblaciones para homologar sus resultados y el predictivo distingue etiqueta, validación, procedencia y predictores disponibles.

El [registro tabular](../metadatos/registro_definiciones_comunes.csv) mantiene ID, versión, responsable documental y estado de aplicación. El [registro de validación con stakeholders](../../2-bi-analyst/docs/06_registro_validacion.md) recoge las observaciones de coordinación y su resolución.

## Componentes que permanecen abiertos

Se mantienen abiertos C01–C12, el curado y la conciliación de B/R/S en SQL, la resolución de los casos de identidad, el modelo dimensional implementado y las pruebas del dashboard, la evaluación del umbral de P14 y la integración efectiva de calendarios, zonas horarias y clima. Los responsables y las condiciones de aceptación están en el [registro de dependencias](15_pendientes_dependencias.md).
