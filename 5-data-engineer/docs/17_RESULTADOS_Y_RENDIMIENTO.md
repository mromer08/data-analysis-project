# Resultados reales, rendimiento y estimaciones (132 meses)

**Fecha de ejecución:** 11/12/2026. **Instancia:** PostgreSQL 17.4 local transitoria (127.0.0.1:5433, clúster en E: SSD; configuración `config/postgres/proyecto.conf`). **Equipo:** Windows 11 Home, i7-9700 (8 núcleos), 32 GB RAM.

Todas las cifras provienen de `resultados/evidencias/resultados_v3.json`, que genera `herramientas/generar_resultados.py` desde la base y los registros, y de `calidad.control_global`.

## 1. Conservación y trazabilidad
| Capa | Filas | Evidencia |
|---|---|---|
| RAW (132 CSV, SHA-256 verificados) | 66.794.677 | `manifiestos/manifiesto_raw_132.json` |
| Staging en archivos (leídos = staging + rechazados) | 66.794.677 = 66.794.677 + **0** | `_EXITO.json` × 132 |
| `staging.vuelos` | 66.794.677 | `control.v_carga_vigente` (132 periodos) |
| `curado.vuelo` | 66.794.677 | CG01 |
| `dw.fact_vuelos` | 66.794.677 | CG01; unión con las 9 dimensiones = 66.794.677 (prueba de aceptación) |
| `dw.fact_desvio_aterrizaje` | 165.854 aterrizajes de 164.338 vuelos (secuencia 1: 164.332; 2: 1.508; 3: 14) | CG13 |

## 2. Poblaciones (contrato DA v1.1)
| Población | Registros | Lectura |
|---|---|---|
| N (operaciones reportadas) | 66.794.677 | — |
| **B** | **66.794.655** | N − 22: 8 por identidad no conciliada, 1 por clave incompleta y 13 por estado compuesto. Las 22 filas se excluyen por un único motivo de B; 4 de las 8 acumulan además `cancelado` o `desviado` |
| **R** | **65.347.021** | B menos 1.291.817 cancelados, 155.464 desviados y 353 sin dato de llegada (motivos de R sobre filas de B); 0 llegadas incoherentes |
| S (propuesta BI) | 65.502.198 | Subconjunto de B (CG02) |
| R retrasada (N_T) | 11.875.654 | — |
| Causas evaluables | 11.875.651 | 3 filas con alguna causa ausente; 0 fuera de la tolerancia de 0,5 min (CG10) |

**Contraste con los demás roles** (referencias, no fuentes; ningún valor se ajustó):
- **Data Analyst predictivo.** Su «R según el contrato v1.1» es 65.347.021 y su «R con horario programado completo» es 65.347.019: **coinciden exactamente** con este ETL (`horario_programado_completo` en la salida predictiva). La población de su modelo por año también coincide en 2020 (4.399.575) y 2021 (5.878.219).
- **Data Analyst descriptivo.** Su K02 = 65.347.026 incluye las filas de claves repetidas; la diferencia de 5 filas se explica porque el contrato las excluye de R. Sus K03 (81,83 %), K07 (80,05 %), K08 (12,19), K09 (4,07), K10 (61,14) y K11 (38,0) coinciden con los de este ETL.
- **Data Administrator.**
  - Identidad: 0 copias exactas, 4 claves repetidas con 8 filas, 1 clave incompleta y 13 estados 1/1.
  - Q10 = 1, Q12 = 353, Q14 = 17 (8 CRSElapsedTime y 9 DivActualElapsedTime).
  - Códigos especiales: 238.705 D y 8.761 `DivAirportLandings` = 9.
  - Los cuatro grupos (F9 170 del 21/05/2017, AS 608 del 05/07/2017, OO 4529 del 16/11/2017 y YX 3624 del 21/06/2018) son los mismos.

## 3. KPIs 2011–2021 (detalle = agregados, CG16)
| KPI | Valor | KPI | Valor |
|---|---|---|---|
| K01 Volumen B | 66.794.655 | K12 Puntualidad de salida (prop.) | 82,34 % |
| K02 Llegadas R | 65.347.021 | K13 Demora media de salida (prop.) | 12,04 min |
| K03 Puntualidad de llegada | 81,83 % | K14 Llegadas anticipadas (prop.) | 62,49 % |
| K04 Llegadas retrasadas | 18,17 % | K15 Retrasos ≥ 180 min (prop.) | 0,89 % |
| K05 Cancelaciones | 1,93 % | K16 Cuota por causa (prop.) | avión tardío 39,52 %; aerolínea 32,15 %; NAS 23,22 %; clima 4,96 %; seguridad 0,16 % |
| K06 Desvíos | 0,23 % | K17 Rodaje de salida medio (prop.) | 16,12 min |
| K07 Cumplimiento programado | 80,05 % | K18 Duración real − programada (prop.) | −4,89 min |
| K08 Demora media no negativa | 12,19 min | K19 Recuperación en vuelo (prop.) | 4,89 min |
| K09 Diferencia media con signo | 4,07 min | K20 Cancelaciones por motivo (prop.) | A 25,97 %; B 40,95 %; C 14,61 %; D 18,48 % |
| K10 Severidad media de retrasados | 61,14 min | K21 Retornos a puerta (prop.) | 0,60 % |
| K11 Severidad mediana de retrasados | 38 min | K22 Minutos totales de retraso (prop.) | 796.882.557 |

K18 ≈ −K19 por identidad aritmética (ArrDelay − DepDelay = ActualElapsedTime − CRSElapsedTime); la pequeña diferencia viene de sus poblaciones. Es una verificación cruzada adicional.

## 4. Hallazgos de calidad (CG03–CG14, CG17)
- **Motivos (superpuestos):** cancelado 1.291.819; desviado 155.466; sin dato de llegada 353; identidad no conciliada 8; estado compuesto 13; clave incompleta 1.
- **RD06:** `CRSElapsedTime` negativa 8; `DivActualElapsedTime` negativa 9; `DivActualElapsedTime` = 0, 5. Los originales se conservan.
- **RD05:** 1.020 filas con demora > 1.440 min (870 de llegada, 870 de salida, 93 de desvío); máximos de 3.864 min (llegada) y 3.890 min (salida); 319 con velocidad > 700 mph. Ninguna se recortó.
- **Grupos BTS:** `ArrivalDelayGroups` coincide con piso(ArrDelay/15) en el 100 % de R (CG09).
- **Códigos (RD10):** los 8.761 `DivAirportLandings` = 9 son todos cancelados; el conteo derivado es NULL. CancellationCode D por año: entre 10 y 319 en 2011–2019, **237.189 en 2020** y 850 en 2021, coherente con la orientación COVID-19 de DOT del 17/04/2020.
- **C01–C12:** C01 13; C02 1.833 celdas; C03 62.085 horas 2400; C04 8.761; C05 37.160 cancelados con evidencia de salida; C06 0; C07 4; C08 634; C09 3; C10 13; C11 319; C12 0.
- **Q01–Q15:** todo 0 salvo Q10 = 1, Q12 = 353 y Q14 = 17, igual que el diagnóstico del Data Administrator.
- **CG14 (informativo):** 88.979 vuelos cuyo `OriginAirportSeqID` publicado no está vigente en su FlightDate según Master Coordinate. Se conserva la versión que informa BTS y no se corrige.

## 5. Normalización temporal (CG08)
| Estado | Filas |
|---|---|
| Salida normalizada y llegada resuelta por duración | 66.792.983 |
| Salida ambigua (otoño DST) resuelta por la llegada | 104 |
| **Total de llegadas resueltas** | **66.793.087 (99,998 %)** |
| Llegada incoherente con la duración (NULL) | 1.395 (las rutas con más casos son DVL–JMS 46, STT–BOS 43 y SEA–ANC 36) |
| Sin duración programada válida (NULL) | 192 |
| Hora inexistente (primavera DST) | 1 |
| Sin hora válida / sin salida | 2 |
| Salida real UTC verificada contra DepTime | 65.538.839 de 65.538.985 |
| Llegada real UTC verificada contra ArrTime (R) | 65.345.880 de 65.347.021 |

Zonas: **452 aeropuertos con zona IANA**, todos con offset estándar igual al de Master Coordinate (CG19).

## 6. Modelo dimensional y agregados
| Tabla | Filas | Tamaño |
|---|---|---|
| `dim_fecha` | 4.019 (4.018 días + miembro desconocido) | — |
| `dim_aerolinea` | 32 versiones (3 años de transición) | — |
| `dim_aeropuerto` | 1.813 versiones de 453 aeropuertos, sin solapes | — |
| `dim_ruta` | 9.023 rutas dirigidas | — |
| `agg_ruta_mensual` | 972.177 | 343 MB |
| `agg_distribucion_mensual` | 6.857.712 | 950 MB |
| `agg_causas_mensual` | 4.421.230 | 698 MB |
| `agg_mediana` | 7.616 | — |
| `agg_segmentos_mensual` (extensión DE) | 4.659.261 | 1,24 GB |

Los miembros desconocidos (CG12) están en 0 para fecha, aerolínea, origen, destino, ruta, estado y distancia. Hay 1 bloque de salida y 2 de llegada no resueltos, y 1 aeropuerto de desvío desconocido. Corrección v3.0.1: el código BTS de grupo −1 (−15 a −1 min) se distingue del miembro desconocido, que en esa dimensión pasa a ser −98.

## 7. Tiempos medidos
| Paso | Paralelismo | Tiempo |
|---|---|---|
| Staging RAW → archivos (132 meses) | 6 procesos | **42 min 27 s** (112,5 s/mes por proceso; pico 478 MB por proceso) |
| COPY a `staging.vuelos` | 2–3 procesos | ≈ 8–22 s por mes (PoC: 7,8 s por 494.400 filas); última tanda 184 s |
| Zonas IANA | — | 245 s |
| Identidad global | — | 623 s (versión inicial; plantilla optimizada para siguientes ejecuciones) |
| Curado (132 meses) | 5 procesos | **1.762 s** (≈ 68 s/mes por proceso) |
| Dimensiones (reconstrucción) | — | 300 s |
| Hechos (132 meses) | 4 procesos | ≈ 6 min de construcción (2 reanudaciones tras interbloqueos corregidos; ver §9) |
| Agregados | — | 1.493 s |
| Controles globales CG01–CG20 | — | 1.077 s (versión optimizada con proyección única) |
| Parquet descriptivo / predictivo | 1 proceso | 1.279 s / 974 s |
| Exportación BI | — | 200 s |
| Total del curado en adelante | — | ≈ 2 h |

## 8. Espacio, memoria y WAL
| Objeto | Tabla | Índices | Total |
|---|---|---|---|
| `curado.vuelo` | 35,9 GB | 1,43 GB | 37,4 GB |
| `staging.vuelos` | 22,6 GB | 1,43 GB | 24,0 GB |
| `dw.fact_vuelos` | 11,9 GB | 1,43 GB | 13,3 GB |
| Agregados | 2,3 GB | 0,9 GB | 3,2 GB |
| **Base `bts_vuelos`** | | | **78,1 GB** |
| Staging en archivos (D:) | | | 7,6 GB |
| Parquet descriptivo / predictivo / BI (D:) | | | 3,46 GB / 2,20 GB / 0,54 GB |

- **Monitor** (379 muestras cada 30 s, `resultados/logs/recursos.csv`):
  - procesos Python: máximo 1,8 GB en total;
  - procesos PostgreSQL: máximo 21,5 GB como suma de *working sets*. Es una cota superior, porque cada proceso cuenta las páginas compartidas (`shared_buffers` = 2 GB) que tocó;
  - WAL: máximo 8,0 GB (= `max_wal_size`); `pgsql_tmp`: máximo 1,0 GB.
- **Espacio libre mínimo:** E: 105,2 GB; D: 209,8 GB; **C: sin cambios (4,63–4,66 GB)**.
- **Por fila:** staging ≈ 360 B, curado ≈ 560 B y hechos ≈ 200 B, incluidos los índices.

**Estimación para Docker:** el volumen `bts_pgdata` necesitará ≈ 80 GB de datos, más 8 GB de WAL y temporales; se recomiendan ≥ 120 GB en `E:\DockerData`. La estimación de la PoC de enero de 2011 (≈ 77 GB) quedó a 1 GB del valor real.

## 9. Incidencias de ejecución (todas resueltas y con pruebas de regresión)
1. **Defecto latente de la fase 2A:** los hallazgos de reglas de registro tienen la columna vacía y COPY los convertía en NULL (violaba NOT NULL). La transacción del mes se revirtió completa. Corregido con `FORCE_NOT_NULL (columna)`.
2. **Claves de `dim_ruta` no estables entre la PoC y el histórico.** Corregido: los pares existentes conservan su clave y los nuevos se agregan; `dim_aerolinea` aborta si una clave cambiaría de significado. Se añadió un modo `--reconstruir` auditado.
3. **Interbloqueos al adjuntar particiones en paralelo** (la clonación de FK y los `LIKE` del padre). Corregido con tablas plantilla y una publicación serializada con un candado consultivo transaccional. Los 31 meses confirmados no se repitieron: la reanudación funcionó.
4. **Controles globales lentos** (subconsultas correlacionadas que no podan particiones y recorridos repetidos de 37 GB). Optimizado con conteos agrupados y una proyección única. Las consultas canceladas eran de solo lectura.
5. **Colisión del código BTS de grupo −1 con el miembro desconocido −1.** Corregido (el desconocido pasa a −98); los hechos no cambiaron porque no había claves realmente sin resolver.

## 10. Clima (piloto)
- **Correspondencia:** 398 de 453 aeropuertos tienen estación NOAA propia (ICAO a ≤ 15 km; 392 activas en todo 2011–2021). Cubren el **98,2 %** de las salidas.
- **Piloto** (10 aeropuertos con más salidas en enero de 2011):
  - 10 archivos de NOAA Global Hourly (77 MB, SHA-256 registrado) y 9.166 observaciones METAR/SPECI cargadas;
  - **177.924 de 177.924 vuelos** con observación en el origen en las 3 horas previas a la salida programada, con una antigüedad media de 29,1 min;
  - integración 1:1 verificada.

---
## 11. Etapa v3.1: correcciones y migración a PostgreSQL en Docker (11/12/2026)

### 11.1 Reprocesos de la etapa (con huellas de dependencias)
| Capa | Acción | Tiempo | Motivo |
|---|---|---|---|
| Curado (132) | **Sellado sin reprocesar** | 66 s | Orden temporal respecto de sus insumos y contenido verificados |
| Dimensiones | Recalculadas (contenido idéntico) | 399 s | Registrar la huella |
| Hechos (132) | Reconstruidos con 4 procesos | 350 s + 454 s | Sin huella previa; versión lógica `hechos-1.0.1` (miembro −98). El primer intento sufrió interbloqueo por `DROP` con FK, ya corregido |
| Agregados | Reconstruidos | 1.366 s | Dependen de todos los hechos |
| CG01–CG20 | Todos los de clase error cumplen | 1.157 s | — |
| Parquet descriptivo / predictivo | 131 + 131 sellados por verificación de contenido; **2020-11 regenerado** | 31 s / 21 s | 2 `Tail_Number` = `#N/A` convertidos en NULL por pyarrow (corregido) |
| BI | Regenerado (23 objetos) | ≈ 200 s | Agregados nuevos |

### 11.2 Migración (estrategia A)
| Fase | Resultado | Tiempo |
|---|---|---|
| Respaldo `pg_dump -Fd -j 4 --compress=zstd:3` | `D:\BTS_Respaldo\bts_vuelos_20261211_0719`: 16,4 GB, 3.259 entradas | 9,1 min |
| Contenedor `postgres:17.4` en 127.0.0.1:5434 (modo restauración) | Saludable; imagen de 627 MB | ≈ 1 min (con descarga) |
| `pg_restore -j 4` (`max_wal_size` 2 GB, `maintenance_work_mem` 2 GB y 2 trabajadores de mantenimiento, solo durante la restauración) | 0 errores (registro de errores vacío) | ≈ 45 min (14:29–15:15 UTC) |
| Reversión de ajustes, marcador `bts-grupo3-docker` y `ANALYZE` | — | 3,3 min |
| Validación cruzada 5433 (transitoria) = 5434 (Docker) | **12/12 iguales**: staging, curado y hechos (66.794.677 cada uno), desvíos 165.854, B/R/S, `agg_ruta_mensual` (972.177 / 66.794.655 / 266.256.753), huellas de control, `dim_aerolinea`, KPIs (K03 81,8267859525; K11 38), 1.313 relaciones, 2.739 restricciones, 719 índices, clima 9.166 y 80 registros de controles | 3,3 min |
| Cambio al puerto definitivo | Instancia transitoria detenida **sin borrar** (84 GB conservados); Docker en 127.0.0.1:5433 | 10 s |

Espacio y memoria durante la restauración (muestras cada 30 s en `resultados/logs/migracion/restauracion_recursos.csv`):
- disco virtual de Docker de 1,4 a 82,7 GB;
- E: libre mínimo 31,4 GB; el freno estaba en 15 GB;
- contenedor con un máximo de 9,5 GiB de los 11,7 GiB asignados a WSL2.

### 11.3 Estado final de la infraestructura
| Elemento | Valor medido |
|---|---|
| Docker Desktop / Engine / Compose / WSL | 4.102.0 / 29.10.1 / 5.8.1 / 3.0.5 (kernel 6.18.58.1-microsoft-standard-WSL2) |
| Recursos de WSL2 | 6 CPU, 11,7 GiB |
| Programa Docker | `E:\Programs\Docker` (3,22 GB) |
| Datos de Docker | `E:\DockerData\disk\docker_data.vhdx` = 83,6 GB; `E:\DockerData\main\ext4.vhdx` = 0,09 GB |
| Volumen `bts_pgdata` | 86,4 GB (base `bts_vuelos` 76 GB + WAL 3,8 GB + catálogos) |
| Swap WSL2 | `E:\WSLData\swap.vhdx` |
| En C: | `C:\Program Files\WSL` 1,14 GB y `%LOCALAPPDATA%\Docker` 0,02 GB (componentes no reubicables) |
| Espacio libre | C: 3,04 GB; D: 193,3 GB; **E: 30,5 GB** mientras se conserve la instancia transitoria (84 GB) |
| Memoria del contenedor en reposo | 2,3 GiB |
| PostgreSQL nativo | En ejecución en 5432, sin cambios |

### 11.4 Pruebas contra Docker
Evidencia en `resultados/evidencias/pruebas_v3.1_docker.txt`:
- **Unitarias 76/76.**
- **Integración 19/19** en la base `bts_pruebas` del contenedor. El primer intento lo detuvo, correctamente, el freno de capacidad (E: 31 GB < 40 GB); se ajustó el margen a 15 GB en `config/local.toml` mientras coexistan las dos instancias.
- **Aceptación 8/8** sobre los 132 meses restaurados.
- **CG01–CG20** sobre el histórico completo en Docker.
- **Prueba integral del ETL en Docker** (`herramientas/prueba_integral_docker.sh`, base aislada `bts_poc_docker`): 21/21 pasos, de los CSV de enero de 2011 hasta las exportaciones.
  - Resultados: staging, curado y hechos de 494.400 filas; B 494.400; R 474.302; los 20 controles cumplen.
  - Idempotencia al repetir: staging `omitido_idempotente`, carga sin pendientes, curado y hechos vigentes, agregados `omitido_vigente`, exportación vigente.
- **Persistencia** (`herramientas/prueba_persistencia_docker.ps1`): `stop`/`start`, `restart` y `down` sin `-v` con `up -d`, que recrea el contenedor (`0113f1dc4307` → `382ec777fdf9`). Volumen, marcador, filas, huella de control, configuración y acceso del ETL quedaron iguales.
- **Exportaciones:** las descriptivas, predictivas y BI son **vigentes contra Docker** (las huellas coinciden), así que no se regeneraron por el cambio de infraestructura.
