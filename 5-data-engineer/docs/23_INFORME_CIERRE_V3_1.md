# Informe técnico de cierre — Data Engineering v3.1 (11/12/2026)

**Alcance de la etapa:** revisión técnica, corrección de hallazgos, control de dependencias entre capas, reproducibilidad, instalación de WSL2 y Docker Desktop, migración de PostgreSQL a Docker y validación integral.
**Código:** 3.1.0 · reglas RD-1.1 · calidad QC-3.0 · esquema de exportación export-1.1.

## 1. Estado inicial (11:52 UTC)
- PostgreSQL nativo 17.4 en 5432, en ejecución.
- Instancia transitoria (Windows, `E:\BTS_Grupo3_DE`, 127.0.0.1:5433) con los 132 meses: 66.794.677 filas por capa, CG01–CG20 cumplían.
- WSL y Docker no instalados.
- Espacio libre: C: 4,9 GB, D: 208,9 GB, E: 115,9 GB. RAM 31,8 GB.

## 2. Hallazgos
| # | Hallazgo | Origen | Estado | Corrección / evidencia |
|---|---|---|---|---|
| 1 | Vigencia de los Parquet solo por existencia, filas y SHA | Revisión | **Confirmado** | Huella de dependencias por archivo (`exportar.esperadas_export`): curado vigente, definición de la vista y versión de esquema. `--verificar-sellar` compara 9 métricas Parquet frente a PostgreSQL. Regresiones `test_zz4` y `test_exportacion_no_vigente_si_cambia_la_huella` |
| 2 | `periodos_hechos`: vigente = «existe una ejecución» | Revisión | **Confirmado** | `dependencias.py`: huellas por capa (staging, identidad por periodo, referencias, curado, dimensiones, hechos, agregados, exportaciones); `estado-capas`. Regresiones `test_zz1` y `test_zz2` |
| 3 | Periodos sin insumo omitidos en silencio; `sin_staging` no fallaba | Revisión | **Confirmado** | `insumo_faltante` y `EjecucionIncompleta` devuelven código ≠ 0. `cargar-todo` rechaza staging con RAW modificado y los agregados exigen todos los hechos vigentes. Regresión `test_zz3` |
| 4 | Rutas `../coordinacion/test/...` | Revisión | **Confirmado** | `repo_equipo = ".."`, plantillas `{repo_equipo}` y `{raw_csv}`, `config/local.toml`, variables `BTS_*`. Copia en un repositorio simulado sin `local.toml`: 76 unitarias OK |
| 5 | Evidencia con 14 pruebas de integración frente a 15 reportadas | Revisión | **Explicado (no es defecto)** | La evidencia v3.0 se generó antes de agregar la 15.ª prueba. Nueva evidencia v3.1: 19/19 |
| 6 | pyarrow convertía textos `#N/A`, `NA`, `NULL`… en NULL | **Nuevo** (verificación de contenido) | **Confirmado** | Solo 2 matrículas `#N/A` en 2020-11 en todo el histórico (consulta sobre todas las columnas de texto exportadas). `null_values=['']`; regenerado solo 2020-11 |
| 7 | Interbloqueo al reemplazar particiones de hechos (`DROP` con FK) | **Nuevo** | **Confirmado** | Renombrar a `_obsoleta` en la sección serializada y borrar en serie después (`limpiar_obsoletas`) |
| 8 | DuckDB 2.0 sin `fetchone()` | **Nuevo** | **Confirmado** | `fetchall()[0]` |
| 9 | `Start-Process -PassThru` devuelve `ExitCode` vacío (PowerShell 5.1) | **Nuevo** (migración) | **Confirmado** | `$null = $p.Handle`; fase `posrestauracion` separada. La restauración había terminado bien: registro de errores vacío y conteos completos |
| 10 | Prueba de persistencia con comparaciones vacías (salida de `Format-List` capturada) | **Nuevo** (autorrevisión) | **Confirmado** | `Out-Host` y verificación de no vacío. Se repitió con valores reales |
| 11 | Configuración versionada con valores del equipo (ruta de `psql`, unidad E:) | **Nuevo** (prueba unitaria) | **Confirmado** | Movidos a `local.toml` |

Hallazgos descartados: ninguno. El n.º 5 era una diferencia de momento de la evidencia, no un defecto del código.

## 3. Reprocesos justificados (sin repetir lo innecesario)
| Capa | ¿Reprocesada? | Justificación |
|---|---|---|
| Staging (archivos y BD) | No | Claves de idempotencia y SHA de artefactos válidos; RAW sin cambios (132/132 SHA) |
| Curado | **No** (sellado de 132 periodos) | Posterior a sus insumos y contenido verificado (filas, B, R, S, causas). Los cambios de plantilla posteriores eran de concurrencia |
| Hechos, agregados, CG, BI | Sí | No tenían huella; la versión lógica de los hechos cambió con el miembro −98 |
| Parquet | Solo 2020-11 | Los otros 131 + 131 coinciden con PostgreSQL en 9 métricas por periodo |
| Migración a Docker | Restauración lógica, no reconstrucción | Ver §5 |

## 4. Infraestructura instalada
| Componente | Versión | Ubicación efectiva |
|---|---|---|
| WSL | 3.0.5.0 (kernel 6.18.58.1), sin distribución propia | Plataforma en `C:\Program Files\WSL` (1,14 GB, no reubicable); `.wslconfig` con 12 GB, 6 CPU y swap en `E:\WSLData\swap.vhdx` |
| Docker Desktop | 4.102.0 (instalador oficial firmado) | `E:\Programs\Docker` (3,22 GB) |
| Docker Engine / Compose | 29.10.1 / 5.8.1, contexto `desktop-linux`, backend WSL2 | Datos en `E:\DockerData` (`disk\docker_data.vhdx` 83,6 GB) |
| PostgreSQL del proyecto | `postgres:17.4`, contenedor `bts_postgres` | Volumen `bts_pgdata` (86,4 GB); solo 127.0.0.1:5433 |
| Daemon Docker por TCP | No expuesto (2375 cerrado) | — |

Incidencia de instalación: la primera instalación de Docker se lanzó antes de activar WSL y falló con código 8 (faltaba la plataforma de máquina virtual). Tras el reinicio se instaló correctamente.

## 5. Migración
**Estrategia seleccionada: A**, respaldo lógico paralelo (`pg_dump -Fd -j 4 --compress=zstd:3`, 16,4 GB en 9,1 min) y `pg_restore -j 4` (≈ 45 min, 0 errores).
- **Descartadas:** B (`pg_dump | psql`, de un hilo y sin punto de recuperación), C para el histórico (≈ 3 h; se usó como prueba integral sobre una base aislada) y la copia del PGDATA de Windows (prohibida).
- **Capacidad:** la configuración normal habría dejado unos 10 GB en E: en el pico. Por eso se bajaron temporalmente `max_wal_size` a 2 GB y el paralelismo de mantenimiento, solo en el contenedor y revertidos después, con un freno de 15 GB. Resultado: E: libre mínimo de 31,4 GB. Alternativa documentada: mover el disco de Docker a D: (HDD, 193 GB).
- **Reconciliación 5433 frente a 5434 (12/12 iguales):** staging, curado y hechos de 66.794.677 filas; desvíos 165.854; B 66.794.655, R 65.347.021, S 65.502.198; `agg_ruta_mensual` 972.177 filas / 66.794.655 / 266.256.753; huella MD5 de las huellas de control; dimensiones; KPIs (K03 81,8267859525 %, K11 38); 1.313 relaciones, 2.739 restricciones, 719 índices; clima 9.166; 80 registros de controles.
- **Cambio de puerto:** instancia transitoria detenida ordenadamente (84 GB conservados) y Docker publicado en 5433.

## 6. Validación en Docker
| Prueba | Resultado |
|---|---|
| Unitarias | 76/76 |
| Integración (`bts_pruebas` en el contenedor) | 19/19 (el 1.er intento lo detuvo el freno de capacidad, comportamiento correcto; margen ajustado a 15 GB en `local.toml` mientras coexistan las instancias) |
| Aceptación (132 meses) | 8/8: cobertura, conservación, identidad (0 copias exactas, 4 claves repetidas / 8 filas, 1 clave incompleta, 13 estados compuestos), RD06 (8 + 9), poblaciones, causas y KPIs, controles, cardinalidad, Parquet |
| CG01–CG20 | Todos los de clase error cumplen |
| Prueba integral del ETL (CSV de enero de 2011 hasta las exportaciones, base `bts_poc_docker`) | 21/21 pasos; 494.400 filas, R 474.302, 20 controles OK; idempotencia completa al repetir |
| Persistencia | Iguales tras stop/start, restart y down/up sin `-v` (contenedor recreado) |
| Exportaciones | Descriptiva 132, predictiva 132 y BI vigentes contra Docker: no fue necesario regenerarlas |
| RAW | 132/132 SHA-256 iguales al manifiesto (`verificacion_raw_v3.1.json`) |

Ninguna cifra cambió respecto de la etapa anterior. Las poblaciones y los conteos se obtuvieron por consulta.

## 7. Estado final
| Elemento | Estado |
|---|---|
| PostgreSQL nativo (5432) | En ejecución, sin cambios (nunca se usó ni se modificó) |
| PostgreSQL del proyecto | **Docker, 127.0.0.1:5433**, marcador `bts-grupo3-docker` |
| Instancia transitoria | **Conservada, detenida** (`E:\BTS_Grupo3_DE`, 84 GB); recuperable con `migrar_a_docker.ps1 -Fase revertir` |
| Respaldo lógico | Conservado: `D:\BTS_Respaldo\bts_vuelos_20261211_0719` (16,4 GB) |
| Espacio libre | C: 3,0 GB · D: 193,3 GB · E: 30,5 GB |
| Memoria | Contenedor: 2,3 GiB en reposo y 9,5 GiB de máximo en la restauración (límite de WSL2: 11,7 GiB) |
| Repositorio | `entrega_repositorio/5-data-engineer` regenerado; sin commit ni push |

## 8. Archivos principales modificados o creados
- **Código:** `src/bts_etl/dependencias.py` y `sellado.py` (nuevos); `transformar.py`, `exportar.py`, `orquestador.py`, `cli.py`, `config.py` y `__init__.py` (3.1.0).
- **SQL:** `sql/ddl/07_curado.sql` (huella), `08_dw.sql` y las plantillas `20`, `30`, `40` y `50` (`VERSION_LOGICA`, huella, partición `_obsoleta`).
- **Configuración:** `config/pipeline.toml` (rutas relativas), `config/local.toml.example`, `config/wslconfig.proyecto`.
- **Docker y herramientas:** `docker/docker-compose.yml`, `docker/initdb/00_inicializar.sh`, `docker/.env.example`; `herramientas/compose.ps1`, `instalar_wsl_docker.ps1`, `migrar_a_docker.ps1`, `prueba_integral_docker.sh`, `prueba_persistencia_docker.ps1`.
- **Pruebas:** `tests/test_v3_unitarias.py` y `tests/integracion/test_pg_integracion.py` (regresiones).
- **Documentación:** `docs/08`, `17`, `19`, `20`, `21`, `22` (nuevo) y `23` (este), `README.md`, `SEGUIMIENTO.md`.

## 9. Limitaciones y pendientes
1. **Eliminar la instancia transitoria (84 GB en E:) requiere tu autorización.** Mientras exista, E: queda con unos 30 GB libres, y el margen de capacidad está en 15 GB en `local.toml`. Tras eliminarla conviene volver a 40 GB.
2. **Commit y push** del componente: pendiente de autorización y de confirmar el repositorio definitivo (la copia local apunta a `mromer08/data-analysis-project`).
3. **Pendientes del equipo, sin resolución atribuida:**
   - aceptación formal de K12–K22 y de la población S (siguen como propuestas);
   - conciliación de identidad P02 (4 claves repetidas y 1 incompleta, excluidas de B/R);
   - ampliación climatológica (el piloto cubre 10 aeropuertos en enero de 2011; la cobertura completa, unos 30 GB, no se descargó).
4. **Windows 11 Home** no figura en la lista oficial de ediciones de Docker Desktop, aunque admite contenedores Linux. Funciona y está documentado como riesgo.
5. Las huellas de staging en la base dependen de la clave de idempotencia de la carga. Una modificación manual de `staging.vuelos` que salte el control de cargas no la cambiaría; está prohibida por diseño.

## 10. Acciones que requieren tu intervención
- Autorizar, si lo deseas, la eliminación de la instancia transitoria y, después, del respaldo lógico.
- Confirmar el repositorio definitivo y autorizar el commit y el push de `5-data-engineer`.
