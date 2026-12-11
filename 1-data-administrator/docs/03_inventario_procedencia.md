# Inventario de fuentes y documentación de procedencia

## Identificación de fuentes

| ID | Fuente | Contenido y alcance | Evidencia disponible |
| --- | --- | --- | --- |
| F01 | BTS TranStats, Reporting Carrier On-Time Performance | Operaciones, calendario, aerolíneas, aeropuertos, programación, demoras, cancelaciones, desvíos y causas. | [README original](../data/readme.html), CSV de inventario, esquemas y hashes de las ejecuciones propias. |
| F02 | Inventario general de ingeniería | Referencia de 132 meses, 66.794.677 registros y 30.096.328.380 bytes. | Información técnica del histórico; incorporación de su manifiesto completo y controles globales pendiente. |
| F03 | Catálogos de referencia BTS | Identidades y etiquetas de aerolíneas, aeropuertos y códigos operacionales. | Catálogos concretos, vigencias, archivos y correspondencias pendientes de incorporación. |
| F04 | Fuentes complementarias | Zonas IANA, coordenadas, festivos y eventual meteorología externa. | Fuente, versión, cobertura y resultados de integración pendientes. |

## Inventarios verificables de esta entrega

| Evaluación | Archivos | Registros | Cobertura |
| --- | --- | --- | --- |
| Inicial | 11 | 5.529.259 | Diciembre de cada año de 2011 a 2021. |
| Ampliada | 68 | 34.128.132 | 2011–2015 completos; enero, febrero y diciembre de 2016; diciembre de 2017–2021. |

Los inventarios [de 11 meses](../resultados/diagnostico_11_meses/inventario_archivos.csv) y [de 68 meses](../resultados/diagnostico_68_meses/inventario_archivos.csv) registran identificador de archivo, nombre, SHA-256, tamaño, registros, esquema, fechas observadas y período nominal. La [matriz de cobertura](../resultados/diagnostico_68_meses/cobertura_mensual.csv) contiene los 132 períodos esperados y distingue los 64 sin registros en la evaluación propia ampliada.

Los 68 períodos constituyen el alcance de evidencia procesada por el Data Administrator, no una restricción del conjunto final del proyecto. La disponibilidad del histórico completo en ingeniería no equivale a una comprobación propia ya ejecutada sobre los 132 meses.

## Método y límites de procedencia

Los datos se recibieron como archivos CSV locales asociados a BTS. El nombre del archivo informa año y mes; Q03 contrasta ese dato con `FlightDate`. El inventario conserva la fecha de modificación del archivo, que no se interpreta como fecha de descarga.

La fecha exacta de extracción, los parámetros de la interfaz y los filtros originales no se encuentran acreditados. No se reconstruyen por inferencia. El inventario general indica conservación de los archivos originales sin exclusiones; la verificación propia acredita las versiones identificadas por sus hashes.

La lectura utilizó coma como delimitador, comillas dobles y UTF-8-sig. Esa decodificación admite BOM sin demostrar que todos los archivos lo contengan. Se observaron 109 campos con nombre y una columna final sin nombre. `FlightDate` utiliza representación `AAAA-MM-DD`, aunque el README describe `yyyymmdd`.

La periodicidad nominal de la fuente recibida es mensual. La actualización de la entrega se realiza por incorporación o cambio de una versión histórica, con preservación del inventario anterior. La frecuencia de publicación oficial no se certifica mediante esta documentación local.

## Identificadores, unidades y enriquecimiento

Los Airport ID y códigos únicos de aerolínea permiten seguimiento multianual. Los Sequence ID conservan la referencia temporal de atributos. Los códigos IATA pueden reutilizarse y los códigos FIPS conservan ceros iniciales; la interpretación debe respetar el contexto de cada identificador.

Las demoras y duraciones se expresan en minutos y las distancias en millas. Las horas HHMM son locales. Una conversión de zona horaria requiere aeropuerto, fecha y una correspondencia IANA vigente, además de resolver el cambio de día y las ambigüedades del horario estacional.

Cada fuente añadida deberá disponer de organismo, tabla, URL o ubicación, versión, fecha de adquisición, cobertura, hash, claves y condiciones de uso registradas. La integración deberá acreditar cardinalidad y conteos antes y después del cruce. La falta de catálogos incorporados mantiene pendiente la certificación de integridad referencial contra dimensiones externas.
