# Entrega del Data Administrator

**Proyecto:** vuelos BTS — Grupo 3.  
**Responsable documental:** Manuel. **Revisión:** 1.2. **Fecha:** 11 de diciembre de 2026.

La entrega reúne negocio, gobierno, diccionario, metadatos, calidad, depuración, contratos analíticos y documentación CRISP-DM del período enero de 2011–diciembre de 2021.

La evidencia principal comprende **132 meses, 66.794.677 registros y 109 campos documentados**, evaluados mediante los programas del Data Administrator en una ejecución externa. Los 132 períodos esperados están presentes; no se modificaron originales ni se aplicó limpieza. Las evaluaciones previas de once y 68 meses se conservan como antecedentes.

La revisión incorpora los checklists de los roles predictivo y BI, la definición de S y los KPIs K12–K22 para validación con SQL. Para P14 se exige detectar al menos el 60 % de los retrasos de llegada y se pondera un retraso omitido como tres falsas alertas. El ajuste del umbral está pendiente. [Criterio P14](docs/09_contratos_analiticos.md#criterio-operativo-p14) y [registro de validación](../2-bi-analyst/docs/06_registro_validacion.md).

## Documentos

| Documento | Contenido |
| --- | --- |
| [CRISP-DM integrado](DOCUMENTO_CRISP_DM.md) | Las seis fases desde la responsabilidad del rol. |
| [Business Understanding](docs/01_business_understanding.md) | Problema, O1–O4, requerimientos, criterios de éxito e hitos. |
| [Canvas](docs/02_canvas_data_product.md) | Usuarios, valor, datos y producto. |
| [Inventario y procedencia](docs/03_inventario_procedencia.md) | Fuente, 132 meses, versiones y límites de adquisición. |
| [Diccionario MD](docs/04_diccionario_datos.md) | Cobertura completa y políticas definitivas por campo. |
| [Selección de columnas](docs/05_seleccion_columnas.md) | Conservación, exclusiones y usos. |
| [Gobierno y versiones](docs/06_gobierno_datos.md) | Responsabilidades, metadatos, cambios y acceso. |
| [RD01–RD14 y aceptación](docs/07_calidad_depuracion.md) | Tratamientos definitivos y clasificación de incidencias. |
| [B/R/S, KPIs y variables](docs/08_poblaciones_kpis_variables.md) | Elegibilidad, causas, fórmulas y calendario de festivos. |
| [Contratos analíticos](docs/09_contratos_analiticos.md) | Consumo descriptivo, predictivo y BI. |
| [Informe de calidad](docs/10_informe_calidad.md) | Mediciones de 132 meses y límites de verificación. |
| [Linaje y conciliación](docs/11_linaje_conciliacion.md) | Recorrido, identidad, ingesta y balances. |
| [Evaluación](docs/12_informe_evaluacion.md) | Cumplimiento y aceptación por etapa. |
| [Manual técnico](docs/13_manual_tecnico.md) | Programas y reproducción posterior. |
| [Matriz de entregables](docs/14_matriz_entregables.md) | Responsabilidades, documentos y evidencia. |
| [Dependencias pendientes](docs/15_pendientes_dependencias.md) | Solo artefactos, implementaciones y decisiones aún no disponibles. |
| [Síntesis de presentación](docs/16_sintesis_presentacion.md) | Contenido del rol para exposición. |
| [Códigos y referencias oficiales](docs/17_codigos_y_referencias.md) | D, 9 y contexto histórico. |
| [Registro consolidado](docs/18_registro_definiciones_comunes.md) | Definiciones cerradas y estado de aplicación. |

## Datos documentales y evidencia

El [diccionario definitivo CSV](metadatos/diccionario_datos_definitivo.csv) amplía las definiciones de los 109 campos con políticas y usos. El [diccionario de derivados](metadatos/diccionario_variables_derivadas.csv) fija fórmulas y nulabilidad. Se incluyen [mapeo descriptivo](metadatos/mapeo_descriptivo.csv), [selección por uso](metadatos/seleccion_campos_por_uso.csv), [clasificación de incidencias](metadatos/clasificacion_incidencias.csv), [registro de incidencias localizadas](metadatos/registro_incidencias.csv), [definiciones tabulares](metadatos/registro_definiciones_comunes.csv), [contrato documental](metadatos/contrato_documental_v1.json) e [historial](metadatos/historial_documental.csv).

Los resultados inalterados de la ejecución completa se encuentran en resultados/diagnostico_132_meses; los antecedentes permanecen en resultados/diagnostico_11_meses y resultados/diagnostico_68_meses. El [resumen global](resultados/diagnostico_132_meses/resumen.json) acredita cuatro grupos de claves coincidentes, una clave incompleta, 353 regulares sin ArrDelay y 17 medidas negativas. Los programas y pruebas originales permanecen en scripts/ y pruebas/. El [README de BTS](data/readme.html) conserva las definiciones de origen.

La [evidencia de verificación externa](metadatos/verificacion_132_meses/03_verificar_entrega.log) registra una primera verificación satisfactoria. La [verificación final externa](metadatos/verificacion_132_meses/04_verificar_entrega_final.log) falló por un enlace documental ausente, después de añadir la revisión de identidad; ese resultado se conserva y no se presenta como éxito final. El [contraste externo](metadatos/verificacion_132_meses/05_contraste_68_vs_132_y_validaciones.json) registra coincidencia de hashes, conteos y controles de los 68 archivos comunes.

Los CSV originales de vuelos y los índices completos de linaje no se duplican. Las rutas y hashes de los manifiestos pertenecen a las ejecuciones originales y pueden referenciar artefactos omitidos. La [descripción del paquete 1.1](metadatos/registro_entrega.json) conserva el alcance de esa entrega histórica.

## Estado de cierre

Las reglas RD01–RD14, B/R, el tratamiento de incidencias, las condiciones de causas y la modalidad de festivos quedan definidos. Las ocho filas de claves repetidas permanecen fuera de B/R hasta conciliar identidad. Las 16 columnas Div4/Div5 y la columna física vacía se excluyen de las salidas analíticas de esta versión, conservadas en origen.

El diseño de BI, los catálogos, la maqueta, la especificación predictiva y los resultados del experimento están disponibles en sus carpetas. La aceptación requiere la carga real, la conciliación de B/R/S y de los KPIs con SQL, las pruebas del dashboard y la evaluación del umbral P14. El [registro de dependencias](docs/15_pendientes_dependencias.md) detalla los entregables pendientes.
