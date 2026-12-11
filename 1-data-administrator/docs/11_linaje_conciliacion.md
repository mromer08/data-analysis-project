# Linaje y conciliación de datos

## Recorrido de la información

El recorrido acreditado del rol comprende fuente mensual, lectura del CSV, evaluación de estructura, perfilado y controles, localización de incidencias y generación de resultados. Ese diagnóstico conserva los valores de origen y no produce por sí mismo una base curada.

El recorrido de preparación definido para el producto comprende RAW inmutable, staging tipificado, curado con elegibilidad y motivos, modelo dimensional y salidas analíticas. Las etapas posteriores al diagnóstico necesitan sus propias evidencias de ejecución; no heredan automáticamente una aceptación por disponer de las mismas fuentes.

| Etapa | Identificación y controles | Evidencia necesaria |
| --- | --- | --- |
| RAW | Archivo, período, tamaño, SHA-256 y cabecera. | Inventario y manifiesto de adquisición/versionado. |
| Diagnóstico | Identificador de archivo y ordinal CSV; huella de fila y controles. | Perfiles, cobertura, Q01–Q15, duplicados y casos localizados. Disponible para 132 meses. |
| Staging | Referencia estable de fuente y valores tipificados; separación de rechazos. | Conteos de entrada/salida, tipos, fallos y bitácora por ejecución. |
| Curado | Identidad conciliada, reglas aplicadas, elegibilidad B/R y motivos. | Versiones de reglas, cambios por campo, conteos y reconciliación. |
| Modelo dimensional | Claves técnicas, claves de negocio y vigencias. | DDL, integridad referencial, cobertura de cruces y granularidad. |
| Consumo | Versión común, filtros, población y agregaciones. | SQL de referencia, extractos, indicadores y comparación con consumidores. |

## Diseño de preparación y almacenamiento

La unidad de ingesta y conciliación es el archivo mensual. El período nominal se contrasta con FlightDate antes de publicar una partición; una carpeta con etiqueta mensual no demuestra coherencia interna. El almacenamiento analítico se organiza por año/mes cuando el formato de salida lo permita, sin confundir esa organización lógica con un particionado SQL ya implementado.

Los 109 campos con nombre se mantienen en staging con metadatos técnicos; la tabla de hechos y las salidas de consumo utilizan sus selecciones versionadas. La columna física sin nombre se conserva en el original. El diseño físico de tablas, claves, particiones e índices se cerrará con BI e ingeniería y sus pruebas de carga.

La capacidad debe contemplar originales, staging, índices, salidas curadas, resultados y temporales. Los 30.096.328.380 bytes referidos para el histórico completo representan únicamente las fuentes, no una estimación del espacio total de operación. El diagnóstico utiliza lectura por registros y SQLite auxiliar para frecuencias e identificación, evitando suponer que todas las filas caben en memoria. La concurrencia incrementa las necesidades de almacenamiento temporal y debe ajustarse a los recursos disponibles.

La referencia técnica de ingeniería aporta una prueba de staging de enero de 2011 con 494.400 entradas/salidas, cero rechazos e idempotencia informada. El diagnóstico de 132 meses ya está incorporado; no acredita la carga de staging completo ni una carga real en PostgreSQL. La aceptación de capacidad e infraestructura requiere la bitácora efectiva del procesamiento completo.

## Identidad técnica y de negocio

La referencia estable incluye hash SHA-256 del archivo, período y ordinal CSV dentro de esa versión, acompañada de la huella de fila. Los identificadores Fxxx pertenecen al inventario de cada diagnóstico; no sustituyen un identificador histórico independiente de cada inventario. Un ordinal conserva sentido dentro del archivo y versión que lo originó.

Una modificación del archivo produce una versión nueva. No se presupone que una fila en la misma posición represente la misma operación. La huella de fila identifica contenido interpretado, mientras el hash de archivo identifica los bytes completos de la fuente.

La clave candidata de seis campos permite revisar coincidencias, pero no garantiza unicidad de todas las operaciones del histórico. Una clave repetida con valores diferentes exige resolución de identidad; no se elimina como duplicado exacto. Una referencia técnica distinta tampoco demuestra por sí sola que se trate de vuelos diferentes.

## Reconciliaciones exigibles

Para cada archivo y ejecución, el balance de staging debe cumplir `entrada = persistidos + rechazos_tecnicos`, con referencias únicas y sin solapamientos. Una fila rechazada conserva motivo y procedencia. El informe de diagnóstico distingue también filas de estructura válida e inválida.

El curado que conserva todas las filas debe conciliar su conteo con staging y utilizar banderas de elegibilidad. Si una salida representa una sola vez duplicados exactos verificados, debe conservar la relación entre representante y fuentes y justificar la diferencia. Las exclusiones de un análisis no se registran como pérdidas del origen.

Los conteos de B/R se obtienen de condiciones explícitas. El total de motivos no es un total de filas excluidas cuando existen motivos superpuestos. La reconciliación conserva tanto conteos por motivo como el conjunto de referencias afectadas.

Los cruces con dimensiones deben comprobar unicidad de la clave de unión dentro de su vigencia, no correspondencias, multiplicidad y conteos antes/después. Origen y destino son roles separados del aeropuerto. Un cruce no puede duplicar operaciones para resolver dos roles o varias versiones históricas.

Las salidas de BI y análisis concilian total, segmento y casos límite sobre la misma versión. Las tasas conservan numeradores y denominadores; una tolerancia de presentación por redondeo se distingue de una diferencia en población o filtros.

## Registro de transformaciones

La bitácora de una transformación debe registrar identificador de ejecución, fecha UTC, versión de código, versión de reglas, archivo y hash, período, ordinal, campo afectado, valor original, acción, motivo, resultado y referencia de la salida. Las reglas que no cambian valores pero alteran elegibilidad también deben quedar registradas.

La administración de datos entrega estas condiciones de auditoría; los registros completos de cambios del curado se incorporarán con la ejecución de ingeniería. La lista de pendientes no constituye una bitácora de correcciones ya aplicadas.

## Evidencia conservada y límites del paquete

Los manifiestos de once, 68 y 132 meses conservan hashes, parámetros y rutas históricas. Las validaciones iniciales y la primera verificación externa registran integridad y linaje completos en su entorno. La verificación final externa falló por un enlace documental ausente; ese resultado se conserva. Los índices `linaje_registros.csv.gz` no se duplican en esta entrega por su volumen; los casos seleccionados sí conservan sus referencias en los CSV de incidencias.

Los manifiestos históricos pueden mencionar esos índices y documentos generados previamente, cuyas huellas no corresponden a la nueva redacción de esta entrega. Se preservan como evidencia histórica, sin alterar su significado ni presentarlos como un manifiesto de integridad de toda la carpeta GENERAL. La [descripción del paquete](../metadatos/registro_entrega.json) identifica esta diferencia.

La ausencia de originales e índices impide ejecutar directamente una verificación integral del paquete reducido. Una nueva evaluación debe generarlos en un directorio independiente y registrar sus propios manifiestos; la evidencia histórica permanece intacta.
