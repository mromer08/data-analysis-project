# Contexto recuperado y documentos revisados

## Fuentes revisadas
| Grupo | Documentos | Uso |
|---|---|---|
| Oficiales | `01_Proyecto_Final_PDF_Original.md` (prioritario), `02_Descripcion_Moodle_Actualizada.md` | Requisitos [REQ] |
| Orales | 10 transcripciones (las `01–04_*` son copias de las clases 7–10); extractos en `03_Aclaraciones_Transcripciones.md` | Pautas citadas con clase y marca de tiempo |
| Fase 1 DE | `../diagnostico_fase1/` (informe, scripts, 132 perfiles JSON) | Evidencia propia |
| Data Administrator | `coordinacion/respuestas-data-engineer.md` (3 copias: solo difieren en las rutas de los enlaces); ZIP del repositorio (README, `catalogo.py`, `diagnostico.py`, `diagnostico_paralelo.py`, `localizar_incidencias.py`, `test_diagnostico.py`, docs); ZIP de resultados (ESTADO_DOCUMENTACION, VALIDACION_COMPARTIDA, LEEME_ENTREGA, diccionario, controles Q01–Q15, inventario, ausencias por contexto, perfiles, informe de calidad, hallazgos, identificación, manifiestos) | Decisiones [CONF], propuestas [PROP], controles reutilizados |
| BTS | `readme.html` (idéntico en las 3 copias, SHA `0ba795b8…`) | Semántica de los campos |

Los ZIP se extrajeron en `coordinacion/extraido/` (carpetas separadas). Los ZIP originales no se modificaron.

## Requisitos oficiales relevantes para DE [REQ]
- Construir el modelo en estrella en SQL; gestionar contenedores Docker para la base de datos; pipelines ETL en Python o SQL (PDF p.2).
- Limpieza, estandarización de zonas horarias, columnas derivadas (retraso_total, categoría de retraso, semana, trimestre, festivo), tablas externas opcionales, datos climatológicos (PDF p.5).
- `fact_flights` + `dim_airline`, `dim_airport`, `dim_fecha`; diagrama físico; script SQL; carga con INSERT o COPY (PDF p.6).
- Repositorio GitHub, manual técnico, uso de contenedores (PDF p.8).

## Lo que el DA confirma [CONF] y lo que solo propone [PROP]
Ver `06_DECISIONES_Y_DEPENDENCIAS.md §1`. El DA declara explícitamente que sus propuestas "no equivalen a tratamientos ya implementados ni a decisiones definitivas", y que la validación compartida con BI y los Data Analysts "todavía no consta como realizada" (ESTADO_DOCUMENTACION.md).
