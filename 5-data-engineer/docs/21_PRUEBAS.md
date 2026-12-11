# Estrategia y resultados de pruebas

| Nivel | Ubicación | Qué ejecuta | Requiere | Comando |
|---|---|---|---|---|
| Unitarias (heredadas 2A/2A.1) | `tests/test_componentes.py`, `test_pipeline.py`, `test_correcciones_2a1.py` | Esquema, extracción, Q01–Q15/C01–C12, duplicados, idempotencia, publicación atómica, cargador, protección | Python | `python -I -B -m unittest discover -s tests` |
| Unitarias v3 | `tests/test_v3_unitarias.py` | Calendario (móviles, observancia, años adyacentes, ISO, NULL fuera de cobertura), zonas IANA, catálogos (SHA, tramos, codificación), generación de vistas, fórmulas de KPIs, plantillas SQL, protección de destino, parser NOAA y correspondencia de estaciones | Python | ídem |
| Integración | `tests/integracion/test_pg_integracion.py` | DDL real y plantillas reales sobre 25 filas sintéticas en la base aislada `bts_pruebas` | Instancia del proyecto (5433) | `python -I -B -m unittest discover -s tests/integracion -v` |
| Aceptación | `tests/aceptacion/test_aceptacion_datos_reales.py` | Criterios sobre los 66,79 M registros reales cargados en `bts_vuelos` (solo lectura) | Carga completa | `python -I -B -m unittest discover -s tests/aceptacion -v` |

## Casos de integración (todos sobre PostgreSQL real)
| Caso | Regla | Verificación |
|---|---|---|
| Regular válido | B/R, causas | En B y en R; causa principal `nas`; UTC de salida, llegada y salida real exactos |
| Cancelado, desviado | RD07 | En B, fuera de R con el motivo `cancelado` o `desviado`; el desviado entra en S (salió) |
| Estado 1/1 | RD08 | `contradictorio`, fuera de B/R con el motivo `estado_compuesto` |
| Sin `CRSDepTime` | RD09 | `clave_incompleta`, fuera de B/R; no se reconstruye la hora |
| Clave repetida con contenido distinto | RD04 | Ambas filas se conservan y quedan fuera de B con `identidad_no_conciliada` |
| Copia exacta | RD04 | El representante está en B; la copia queda fuera con `copia_exacta_no_representante`; no se marca como clave duplicada |
| Regular sin llegada / terna incoherente | Q12/Q07 | En B, fuera de R (`sin_dato_llegada` / `llegada_incoherente`) |
| `CRSElapsedTime` negativa | RD06 | Original conservado, `_an` NULL; **sigue en R**; la llegada UTC no se inventa (`sin_duracion_valida`) |
| `AirTime` = 0 | RD06 | `air_time:cero`, sin velocidad implícita |
| Demora de 1.500 min | RD05 | `demora_extrema`, sigue en R, severidad `severo_180_mas` |
| Anticipación | RD03 | `anticipado`, puntual, `retraso_total` = 0 |
| `CRSDepTime` 2400 | RD12 | Salida local a las 00:00 del día siguiente; UTC y llegada correctos |
| 02:30 del 12/03/2017 en Nueva York | DST | `hora_inexistente_dst`, salida UTC NULL |
| 01:30 del 05/11/2017 en Nueva York | DST | `ambigua_dst_resuelta` con la interpretación que reproduce `CRSArrTime` |
| Phoenix → Los Ángeles en marzo | Zonas | Arizona sin DST; llegada resuelta |
| Causa ausente / suma fuera de tolerancia | C09 | `causas_evaluables` falso, `retraso_total_causas` NULL; la diferencia se conserva |
| `DivAirportLandings` = 9 | RD10 | Indicador de retorno verdadero, conteo NULL; el 1 se conserva como conteo |
| Fuera de periodo | Q03 | Fuera de B con el motivo `fuera_de_periodo` |
| Juneteenth 2021 | Calendario | 18/06 observado, 19/06 nominal |
| Hechos y dimensiones | BI | Claves resueltas, cancelado B → estado 3, grupo -99 fuera de R, franja «mañana», desvío 1:0..3 |
| Agregados y KPIs | K01–K22 | Detalle = agregados; `SUM(minutos)` de causas = `SUM(retraso_total_causas)` |
| Controles globales | CG01–CG20 | Ningún control de clase error incumple |
| Idempotencia y reanudación | Control | Repetir no duplica; sin `--forzar` se omite; una medida no entera aborta y deja intacta la partición vigente |
| Protección | Entorno | El puerto 5432 se rechaza antes de conectar; una base sin marcador aborta antes de escribir |

## Resultados de esta entrega
Detalle en `resultados/evidencias/pruebas_v3.txt`:
- unitarias: **71/71 OK** (53 heredadas, ajustadas a la v3, + 18 nuevas);
- integración: **15/15 OK** (incluye la estabilidad de claves de dimensiones y la regresión del grupo −1);
- aceptación sobre datos reales: **8/8 OK** (cobertura, conservación, identidad, RD06, poblaciones, causas y KPIs, controles, cardinalidad, Parquet).

Una prueba de regresión cubre el defecto latente de la fase 2A que apareció en la primera carga real: hallazgos de reglas de registro con columna vacía que COPY convertía en NULL, corregido con `FORCE_NOT_NULL`.

## Versión 3.1 (11/12/2026)
| Suite | Instancia transitoria (Windows) | **Docker (Linux, definitiva)** | Evidencia |
|---|---|---|---|
| Unitarias (`.venv`) | 76/76 | 76/76 | `pruebas_v3.1_*.txt` |
| Unitarias (Python base, sin pyarrow) | 74 aprobadas, 2 omitidas (requieren pyarrow) | — | ídem |
| Integración (`bts_pruebas`) | 19/19 | 19/19 (el 1.er intento lo bloqueó el freno de capacidad; ver docs/17 §11.4) | ídem |
| Aceptación (132 meses) | 8/8 | 8/8 | ídem |
| Prueba integral desde CSV (enero de 2011, base aislada) | — | 21/21 pasos e idempotencia | `resultados/logs/prueba_integral_docker_*` |
| Persistencia (stop/start, restart, down/up sin -v) | — | Aprobada | `resultados/logs/persistencia_docker_*.log` |
| Reproducibilidad (copia en un repositorio simulado, sin `local.toml`) | 76 unitarias OK | — | `pruebas_v3.1_instancia_transitoria.txt` |
| Validación cruzada de la migración (12 comparaciones) | — | 12/12 iguales | `resultados/logs/migracion/validar_*.log` |

**Regresiones nuevas de v3.1:**
- `test_zz1`: un cambio de valor con las mismas filas invalida en cascada solo el periodo afectado; los agregados se niegan con hechos desactualizados.
- `test_zz2`: la identidad invalida solo su periodo; las dimensiones invalidan todos los hechos y no el curado.
- `test_zz3`: los insumos faltantes nunca se declaran completos.
- `test_zz4`: una exportación se invalida y se regenera al cambiar el curado; el contenido del Parquet se verifica contra PostgreSQL.
- Unitarias: huellas, versiones lógicas, rutas por variables de entorno, vigencia de exportaciones y conservación de `#N/A` y `NA` (RD02).

**Conciliación 14 frente a 15 de v3.0:** `pruebas_v3.txt` se generó antes de añadir la prueba de estabilidad de claves de dimensiones. Ese archivo se conserva sin modificar como evidencia histórica.
