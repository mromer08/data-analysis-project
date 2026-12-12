# Manual técnico de la administración de datos

## Contenido y entorno

El paquete conserva los programas originales de diagnóstico y documentación, una prueba unitaria con cinco casos históricos y los resultados de tres evaluaciones: once, 68 y 132 meses. El diagnóstico de 68 meses registró Python 3.13.5; el completo externo utilizó Python 3.13.2. Los programas utilizan la biblioteca estándar, incluidos CSV, gzip, hashlib, SQLite y multiprocessing; no requieren una instalación de pandas para ese diagnóstico.

La actualización documental incorporó la ejecución externa ya existente y no ejecutó diagnósticos, pruebas ni cargas. Los comandos de esta sección documentan una reproducción posterior por parte del operador y no representan ejecuciones realizadas en esta versión.

El entorno debe disponer de la zona IANA America/Guatemala. En Windows, la ejecución externa utilizó tzdata 2026.6, PYTHONUTF8=1 y un directorio temporal con espacio suficiente. Se trata de adaptaciones del entorno, no de reglas de depuración. La configuración efectiva de cada reproducción debe acompañar sus metadatos; no se presume una medición completa del pico de memoria, porque el monitor continuo externo no obtuvo muestras.

## Programas incluidos

| Archivo | Función |
| --- | --- |
| catalogo.py | Clasificación de campos, definiciones y lectura del README de BTS. |
| diagnostico.py | Lectura secuencial, perfiles, Q01–Q15, cobertura, duplicados, diccionario y manifiesto. |
| diagnostico_paralelo.py | Lectura concurrente con consolidación de los mismos resultados. |
| generar_documentacion.py | Generación de documentación histórica desde un diagnóstico. |
| localizar_incidencias.py | Localización de medidas negativas y evidencia vinculada al origen. |
| verificar_entrega.py | Integridad de fuentes, resultados, documentos históricos e índice completo de linaje. |
| comparar_evaluaciones.py | Comparación de controles, cobertura, perfiles y archivos comunes. |
| actualizar_documentacion.py | Informe documental de comparación entre dos evaluaciones. |
| validar_actualizacion.py | Verificación de integridad de la comparación. |
| detallar_claves_incompletas.py | Localización de claves incompletas y evidencia de identificación. |

## Entradas y salidas

La entrada es un directorio de CSV mensuales originales con `readme.html`. El [README preservado](../data/readme.html) puede acompañar esa entrada. Los nombres de archivo deben conservar el patrón mensual BTS utilizado por los programas. La salida debe estar vacía, separada del origen y disponer de espacio para resultados, índice de linaje y archivos temporales SQLite. El número de procesos se ajusta a CPU, memoria y almacenamiento; la implementación permite entre uno y ocho.

Los valores por defecto de algunos programas corresponden a la estructura original del proyecto. En el paquete autónomo se utilizan rutas explícitas. Los siguientes ejemplos parten del directorio `GENERAL`, un intérprete Python disponible y un directorio de entrada externo; la ruta `/ruta/a/csv_bts` representa la ubicación que debe configurar el operador.

```bash
python3 -B scripts/diagnostico_paralelo.py \
  --data-dir /ruta/a/csv_bts \
  --output-dir ejecuciones/nueva/resultados \
  --start-year 2011 --end-year 2021 --workers 4

python3 -B scripts/generar_documentacion.py \
  --results-dir ejecuciones/nueva/resultados \
  --docs-dir ejecuciones/nueva/docs

python3 -B scripts/localizar_incidencias.py \
  --results-dir ejecuciones/nueva/resultados \
  --docs-dir ejecuciones/nueva/docs

python3 -B scripts/comparar_evaluaciones.py \
  --before-dir resultados/diagnostico_11_meses \
  --after-dir ejecuciones/nueva/resultados \
  --docs-dir ejecuciones/nueva/docs

python3 -B scripts/actualizar_documentacion.py \
  --before-dir resultados/diagnostico_11_meses \
  --after-dir ejecuciones/nueva/resultados \
  --docs-dir ejecuciones/nueva/docs --workers 4

python3 -B scripts/detallar_claves_incompletas.py \
  --results-dir ejecuciones/nueva/resultados \
  --docs-dir ejecuciones/nueva/docs

python3 -B scripts/verificar_entrega.py \
  --results-dir ejecuciones/nueva/resultados \
  --docs-dir ejecuciones/nueva/docs

python3 -B scripts/validar_actualizacion.py \
  --before-dir resultados/diagnostico_11_meses \
  --after-dir ejecuciones/nueva/resultados \
  --docs-dir ejecuciones/nueva/docs
```

La localización de incidencias y de claves vuelve a leer los archivos afectados; requiere las fuentes indicadas en el inventario de la nueva ejecución. El generador produce documentos históricos de diagnóstico; los documentos finales de `GENERAL/docs` tienen una organización distinta y no se utilizan como destino de esa generación. La comparación tampoco certifica por sí misma que el nuevo corte contenga los 132 meses.

## Pruebas y registros históricos

La prueba incluida puede reproducirse posteriormente con `python3 -B -m unittest discover -s pruebas -v`. Sus cinco casos controlados verifican comportamiento del diagnóstico con datos construidos para ese propósito. La [validación de 68 meses](../metadatos/validacion_historica_68_meses.json) registra cinco pruebas sin fallos e integridad en el entorno original. La ejecución externa también registra cinco pruebas satisfactorias y una primera verificación completa; su verificación final falló por un enlace documental ausente, según los logs de metadatos/verificacion_132_meses. No se ejecutaron de nuevo al actualizar esta entrega.

Los manifiestos históricos contienen rutas absolutas y referencias a artefactos omitidos en el paquete reducido. El verificador exige originales, índice de linaje y documentos con sus hashes originales; no debe esperarse una verificación integral satisfactoria apuntándolo directamente a esta carpeta reducida. Las nuevas ejecuciones conservan sus propios originales accesibles y generan sus manifiestos documentales.

## Operación y mantenimiento

Una nueva evaluación utiliza un directorio nuevo; no sobrescribe las tres evaluaciones archivadas. Su aceptación comprueba estado completado, cobertura, reconciliación, huellas y resultados de controles. Un fallo de ejecución se conserva con su estado y se reinicia en otra salida vacía; la reanudación parcial no se presume implementada.

La actualización de contratos o catálogos genera una versión documental y un registro de impacto. Los cambios de fuente, esquema, código o reglas requieren evaluar qué resultados deben recalcularse. Los scripts incluidos realizan diagnóstico y documentación; el pipeline SQL, los contenedores y la carga del modelo dimensional pertenecen a los entregables de ingeniería y no se presentan como implementados por estos programas.

Los generadores históricos se conservan sin cambios. Sus textos genéricos no certifican cobertura ni ausencia de colisiones: la interpretación debe contrastarse con resumen, cobertura y CSV. GENERAL utiliza la redacción revisada de la versión 1.1 y los diccionarios contractuales; no sobrescribe los manifiestos históricos ni presenta el fallo de enlace externo como una verificación final satisfactoria.

La política de monitoreo exige revisar cobertura, estructura, estados, ausencias, identidad y reconciliaciones en cada publicación. Esta política no equivale a una automatización programada, alertas desplegadas o permisos de base de datos ya configurados.

## Tablero BI

El tablero de Looker Studio (BI) lee los agregados de Data Engineering cargados en BigQuery sandbox. Las tablas vencen a los 60 días: la próxima recarga es antes del 2 de febrero de 2027. La recarga, los controles por publicación, las señales de problema y la vuelta atrás están en el [manual de operación del tablero](../../2-bi-analyst/looker/04_operacion.md).
