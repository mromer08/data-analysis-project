# Registro consolidado de definiciones comunes

**Contrato del Data Administrator, versión 1.1.** La entrega establece las siguientes definiciones para los consumidores de datos. La tabla registra decisiones documentales y evidencia disponible; la aceptación de una implementación se acredita con sus resultados y no se deduce de esta redacción.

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
| DC10 | B exige identidad/fecha/estado válidos; R añade operación regular y terna de llegada completa y coherente. | Cerrada. | Fórmulas y motivos definidos; conteos B/R pendientes de materialización. |
| DC11 | retraso_total=ArrDelayMinutes en R; categorías, severidad, calendario ISO y puntualidad tienen fórmulas comunes. | Cerrada. | [Variables comunes](08_poblaciones_kpis_variables.md) y diccionario CSV de derivados. |
| DC12 | retraso_total_causas solo en R retrasada, con cinco causas presentes, finitas y no negativas y diferencia <=0,5 minutos respecto a ArrDelayMinutes. | Cerrada. | Sin COALESCE ni sumas parciales; fuera de condiciones devuelve NULL. |
| DC13 | CancellationCode D significa seguridad con contexto COVID-19 documentado; DivAirportLandings 9 significa retorno aéreo al origen y cancelación final. | Cerrada. | [Referencias oficiales](17_codigos_y_referencias.md). |
| DC14 | Staging conserva 109 campos; consumo excluye columna física vacía y 16 Div4/Div5 vacías. Selección por necesidad, semántica y disponibilidad. | Criterio cerrado. | Evidencia global de vacío. Lista exacta predictiva y diseño de BI requieren sus especificaciones. |
| DC15 | Se conservan fechas nominales y observadas; indicador común utiliza observadas y contempla cambios de año y Juneteenth desde 2021. | Cerrada. | Reglas tabulares; catálogo materializado y unión pendientes de ejecución. |
| DC16 | Diccionario actualizado con cobertura completa, significado de códigos, tratamiento por campo, usos y variables comunes. | Entregado. | [Diccionario MD](04_diccionario_datos.md), CSV definitivo de 109 campos y CSV de derivados. |
| DC17 | KPIs K01–K11 conservan poblaciones, denominadores nulos y agregación por numeradores/denominadores. | Fórmulas cerradas. | Materialización y conciliación de consumidores pendientes; mínimos de ranking a definir por BI. |
| DC18 | Etiqueta ArrDel15 coherente en R; predicción anterior a salida; transformaciones aprendidas solo en entrenamiento. | Criterios comunes cerrados. | Lista exacta, antelación, filtros, particiones materializadas y parámetros efectivos requieren al analista predictivo. |

## Correspondencia entre productores y consumidores

El Data Administrator mantiene las definiciones y clasificaciones; Data Engineering las representa en el ETL y aporta conteos, banderas y bitácoras. BI implementa el modelo y las métricas con los mismos denominadores. El análisis descriptivo utiliza esas poblaciones para homologar sus resultados y el predictivo distingue etiqueta, validación, procedencia y predictores disponibles.

El [registro tabular](../metadatos/registro_definiciones_comunes.csv) permite mantener ID, versión, responsable documental y estado de aplicación. Los cierres documentales no sustituyen el diagrama físico de BI, la selección predictiva ni sus evidencias técnicas.

## Componentes que permanecen abiertos

Se mantienen abiertos los resultados globales C01–C12, la ejecución del curado y conteos B/R, la conciliación de identidad de los casos conservados, los artefactos de BI, las especificaciones predictivas todavía ausentes, la integración efectiva de calendarios/zonas/clima y la aceptación conjunta de las salidas. Los códigos D/9, las políticas de nulos y duraciones, las condiciones de causas, el criterio de columnas vacías y la modalidad de festivos ya no constituyen decisiones pendientes.
