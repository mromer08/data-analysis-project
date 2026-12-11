# Inventario de fuentes y procedencia

**Versión documental:** 1.1. **Alcance:** todos los meses de 2011–2021.

## Fuentes y evidencias

| Fuente | Contenido | Evidencia |
| --- | --- | --- |
| BTS TranStats, Reporting Carrier On-Time Performance | Calendario, aerolíneas, aeropuertos, programación, operación, demoras, cancelaciones, desvíos y causas. | [README original](../data/readme.html), inventario, esquemas y manifiestos de cada ejecución. |
| Ejecución externa de los programas del Data Administrator | Diagnóstico de 132 meses, sin limpieza ni cambios de código declarados. | [Resultados globales](../resultados/diagnostico_132_meses/resumen.json) y registros externos de ejecución/verificación. |
| Referencias oficiales BTS y DOT | Códigos especiales y contexto de reporte histórico. | [Referencias documentadas](17_codigos_y_referencias.md). Su consulta no implica una carga dimensional. |
| OPM y fuentes complementarias | Festivos federales; zonas, coordenadas y meteorología según integración. | Definición de calendario cerrada; archivos materializados y cruces aún requieren evidencia. |

## Evolución de cobertura

| Evaluación | Archivos | Registros | Cobertura |
| --- | ---: | ---: | --- |
| Inicial | 11 | 5.529.259 | Diciembre de cada año. |
| Ampliada | 68 | 34.128.132 | 2011–2015 completos; enero, febrero y diciembre de 2016; diciembre de 2017–2021. |
| Completa, ejecución externa | 132 | 66.794.677 | Enero de 2011–diciembre de 2021; cero períodos ausentes. |

El [inventario completo](../resultados/diagnostico_132_meses/inventario_archivos.csv) registra nombre, ruta original, SHA-256, tamaño, registros, esquema y fechas. La fuente total ocupa 30.096.328.380 bytes. La [cobertura](../resultados/diagnostico_132_meses/cobertura_mensual.csv) contiene los 132 períodos observados y Q03 confirma correspondencia entre fechas y período nominal.

El contraste externo registra igualdad de hashes, filas y resultados por control de los 68 archivos comunes. Los alias Fxxx pueden cambiar entre inventarios: F068 de diciembre de 2021 en la evaluación anterior corresponde a F124 en la completa. La referencia estable utiliza hash de archivo y ordinal, con período y huella de fila.

## Método y límites de adquisición

Los datos se recibieron como CSV locales asociados a BTS. No se encuentra acreditada la fecha exacta de descarga ni el conjunto de parámetros de la extracción original. La modificación de un archivo no sustituye su fecha de adquisición; si no se recupera un registro auténtico, esa limitación se conserva.

La lectura utiliza coma, comillas dobles y UTF-8-sig; esta decodificación admite BOM sin afirmar que todos los archivos lo contengan. El esquema observado mantiene 109 campos con nombre y una columna física final vacía. FlightDate se presenta como AAAA-MM-DD, frente a yyyymmdd descrito en el README.

La periodicidad nominal de los archivos es mensual. La cobertura certificada se refiere al extracto recibido, no a todas las operaciones aéreas de Estados Unidos ni a una comprobación independiente de exhaustividad de la fuente oficial.

## Versiones y procedencia externa

La ejecución completa registró Python 3.13.2 en Windows, cuatro procesos y los programas originales del rol. Las adaptaciones declaradas fueron UTF-8, base IANA mediante tzdata y ubicación de temporales; no representan nuevas reglas de negocio. Los logs y los manifiestos se preservan sin corregir sus resultados.

La primera verificación externa fue satisfactoria. La final encontró un enlace a un informe de comparación no generado. GENERAL documenta la comparación disponible y utiliza sus propios enlaces, sin alterar el log fallido ni atribuirle una nueva verificación.

Los originales, los índices completos de linaje y los documentos históricos generados del paquete externo no se duplican aquí. El manifiesto externo conserva referencias a esos componentes; no es un inventario exclusivo de GENERAL.

## Identificadores y unidades

Los identificadores DOT y Airport ID se distinguen de códigos IATA reutilizables y de Sequence ID con referencia temporal. Los códigos FIPS preservan ceros iniciales. Demoras y duraciones utilizan minutos, distancias millas y horarios HHMM locales.

Cada nueva fuente materializada registra organismo, ubicación, versión, fecha, cobertura, hash, claves y condiciones de uso. Sus cruces requieren validación de cardinalidad y conteos. La interpretación oficial de D/9 queda resuelta; la carga de catálogos, zonas y calendario se acredita por separado.
