# Seguimiento de la implementación de Data Engineering (versión 3)

Documento vivo para recuperar el trabajo si la sesión se interrumpe. Se actualiza en cada etapa.

## Objetivo
Implementación integral de Data Engineering (Grupo 3, BTS On-Time 2011–2021): RAW → inventario → staging (109 campos) → curado común (RD01–RD14, B/R, derivadas, calendario, zonas horarias, catálogos) → modelo dimensional PostgreSQL → agregados/KPIs → salidas descriptiva, predictiva y BI, con pruebas, documentación y guía de defensa.

## Versiones de referencia
| Insumo | Versión | Ubicación |
|---|---|---|
| Contrato DA | 1.1 (`contrato_documental_v1.json → version_documental=1.1`) | `coordinacion/test/data-analysis-project/1-data-administrator` |
| Diseño BI | 1.0 (11/12/2026) | `.../2-bi-analyst` (ZIP = checkout, 65/65 archivos idénticos) |
| Predictivo | `columnas_seleccionadas.csv` con `clasificacion_checklist` (48 filas) | `.../4-data-analyst-predictivo/docs` |
| Descriptivo | `mapeo_descriptivo.csv` (51 campos) del DA | `.../1-data-administrator/metadatos` |
| Repositorio del equipo (clonado) | `github.com/mromer08/data-analysis-project`, rama `main`, commit `e383f45` | `coordinacion/test/data-analysis-project` |
| Código DE | 3.0.0 (`src/bts_etl/__init__.py`), configuración 3.0, reglas de calidad QC-3.0, reglas de negocio RD-1.1 | esta carpeta |

## Decisiones técnicas (resumen; detalle en docs/)
- Se conserva `fase2a_data_engineering/` intacta como evidencia histórica; la versión 3 vive en `data_engineering/` (copia evolucionada, mismas pruebas).
- PostgreSQL 17, base `bts_vuelos`, `127.0.0.1:5433`; el nativo (5432) nunca se usa.
- WSL2/Docker no están instalados (verificado 11/12/2026): requieren administrador y reinicio → bloqueo registrado.

## Estado (actualizado 11/12/2026 ~10:50 UTC)
| Etapa | Estado | Evidencia |
|---|---|---|
| Recuperación de contexto y entregas (DA v1.1, BI 1.0, predictivo, descriptivo) | Hecho | este documento; ZIP = checkout (121/121 y 65/65) |
| Instancia PostgreSQL 17.4 local transitoria (E:\BTS_Grupo3_DE, 127.0.0.1:5433, marcador `bts-grupo3-local-transitorio`) | Hecho | `herramientas/pg_local_transitorio.ps1`; servicio nativo 5432 sin cambios |
| DDL v3 (01-10) | Hecho | `ejecutar.py bd-inicializar` |
| Referencias: 20 catálogos (SHA verificado), calendario (112 eventos), 452 zonas IANA verificadas | Hecho | `referencias`, `zonas` |
| Staging 132 meses: 66.794.677 = 66.794.677 + 0 rechazos | Hecho (42 min 27 s, 6 procesos) | `resultados/staging/`, `staging_g*.log` |
| Carga a `staging.vuelos` (132 meses) | Hecho | `control.v_carga_vigente` |
| Identidad global: 0 copias exactas; 4 grupos / 8 filas | Hecho | `curado.clave_repetida` |
| Curado 132 meses: B 66.794.655, R 65.347.021, S 65.502.198 | Hecho (1.762 s, 5 procesos) | CG02 |
| Dimensiones, hechos (132), desvíos, agregados | Hecho | CG12-CG16 |
| Controles CG01-CG20 (todos los de clase error cumplen) | Hecho | `calidad.control_global` |
| Parquet descriptivo (3,46 GB) y predictivo (2,20 GB), exportación BI (23 objetos) | Hecho | `salidas/`, manifiestos |
| Clima: correspondencia 398/453 aeropuertos (98,2 % de salidas); piloto de 10 aeropuertos en enero de 2011 | Hecho (piloto) | `clima.*`, docs/16 |
| Pruebas: 71 unitarias, 15 integración, 8 aceptación | Todas OK | `resultados/evidencias/pruebas_v3.txt` |
| Documentación v3 (docs/10-21), README, guía de defensa | Hecho | `docs/` |
| Carpeta para el repositorio (sin commit ni push) | Hecho | `../entrega_repositorio/5-data-engineer` |

## Pendientes (requieren intervención o decisión ajena a DE)
1. Autorizar e instalar WSL2 + Docker Desktop (administrador y reinicio); migrar a Docker con `docker compose up` y repetir la cadena. Después, con autorización, eliminar la instancia transitoria.
2. Commit y push del componente al repositorio del equipo (requiere autorización y credenciales).
3. Cobertura climatológica completa (≈ 30 GB) solo si algún consumidor la necesita.
4. Aceptación de K12-K22 y S por el equipo (hoy son «propuestas»); conciliación de identidad P02.

## Incidencias y decisiones registradas
- La huella de código de idempotencia del staging pasó a cubrir solo los módulos de staging (`control.MODULOS_STAGING`). Durante la corrida de 132 meses se editaron otros módulos, por lo que las claves de idempotencia de esos `_EXITO.json` difieren entre meses; el contenido del staging no depende de esos módulos. Una nueva ejecución de `staging` re-procesará una vez; la idempotencia se demuestra después sobre un mes.
- Ajustes físicos tras la PoC: `codigo_ruta` varchar(20), `franja`/`rango_distancia` varchar(12), `agg_mediana.periodo` varchar(9).
- `dim_aerolinea.nombre_actual`: último tramo del código iniciado ≤ 2021 (evita rotular XE como JSX, reasignado en 2024).

## Bloqueos
Ninguno. WSL2 y Docker quedaron instalados tras el reinicio; la base está migrada y validada en Docker (ver «Docker: INSTALADO, MIGRADO Y VALIDADO»).

## Etapa v3.1 (11/12/2026): revisión, correcciones y Docker
### Estado inicial (11:52 UTC)
PostgreSQL nativo en marcha (PID 7396, 5432); instancia transitoria en 5433 con los 132 meses; C: 4,9 GB / D: 208,9 GB / E: 115,9 GB libres; RAM 31,8 GB (9,3 GB libres); virtualización activa; WSL y Docker no instalados.

### Hallazgos de la revisión y correcciones
| Hallazgo | Estado | Corrección |
|---|---|---|
| Vigencia de exportaciones por filas + SHA | Confirmado | Huella de dependencias por archivo (curado vigente + vista + esquema); `--verificar-sellar` compara 9 métricas Parquet vs PostgreSQL |
| `periodos_hechos`: vigencia = "existe una ejecución" | Confirmado | `dependencias.py`: huellas por capa; `estado-capas`; cascada RAW→staging→curado→hechos→agregados→exportaciones |
| Periodos sin insumo omitidos en silencio / `sin_staging` sin fallo | Confirmado | `insumo_faltante` → código ≠ 0; `cargar-todo` rechaza staging con RAW modificado |
| Rutas `../coordinacion/test/...` | Confirmado | `repo_equipo` (por defecto `..`), `{repo_equipo}` en rutas, `config/local.toml` y variables BTS_* |
| 14 vs 15 pruebas de integración | Explicado | La evidencia se generó a las 07:5x; la prueba 15 (estabilidad de dimensiones) se agregó a las 08:33. Nueva evidencia v3.1 |
| NUEVO: pyarrow convertía '#N/A' en NULL | Confirmado (2 filas, 2020-11) | `null_values=['']`; regenerado solo 2020-11 |
| NUEVO: interbloqueo al reemplazar particiones de hechos (DROP con FK) | Confirmado | renombrar a `_obsoleta` y borrar en serie |
| NUEVO: DuckDB 2.0 sin `fetchone()` | Confirmado | `fetchall()[0]` |

### Reprocesos justificados
- Curado: **no** se reprocesa. 132 periodos sellados (orden temporal y contenido verificados).
- Hechos (132), agregados, controles globales y BI: sí, porque no tenían huella y cambió la versión lógica de los hechos (miembro −98).
- Parquet: 131 + 132 sellados por verificación de contenido; se regenera 2020-11 en ambos.

### Resultados v3.1 en la instancia transitoria (13:20 UTC)
- Capas vigentes: curado 132/132 (sellado), hechos 132/132 (454 s), agregados (1.366 s), CG01–CG20 cumplen (1.157 s), BI regenerado (vigente al repetir).
- Parquet: 132 + 132 coinciden con PostgreSQL en 9 métricas; regenerado solo 2020-11.
- Pruebas: unitarias 76/76 (.venv), integración 19/19, aceptación 8/8; repositorio simulado sin local.toml: 76 OK. Evidencia: `resultados/evidencias/pruebas_v3.1_instancia_transitoria.txt`.
- Respaldo lógico para la migración: `D:\BTS_Respaldots_vuelos_20261211_0719` (16,4 GB, 3.259 entradas, 9,1 min, pg_dump -Fd -j 4 zstd:3).
- WSL: `%UserProfile%\.wslconfig` creado (12 GB, 6 CPU, swap 8 GB en E:\WSLData). Instalador Docker Desktop 4.102.0 en `E:\Programs\_instaladores` (firma Docker Inc válida; SHA-256 2316010b…2862).
- Ningún proceso de carga en ejecución; la instancia transitoria puede detenerse y reiniciarse sin pérdida.

### Estado al REINICIO de Windows (11/12/2026, ≈ 13:40 UTC; registrado antes de reiniciar)
| Elemento | Estado verificado (solo lectura) |
|---|---|
| PostgreSQL nativo (`postgresql-x64-17`, 5432, PID 7396) | En ejecución, sin cambios |
| Instancia transitoria (`E:\BTS_Grupo3_DE\pg_local_5433`) | **Detenida ordenadamente** por el usuario (5433 libre). Datos íntegros; no arranca sola tras el reinicio |
| Base `bts_vuelos` (en la transitoria) | 132 meses; curado/hechos/agregados vigentes; CG01–CG20 cumplen; sin transacciones en curso |
| Respaldo lógico | `D:\BTS_Respaldo\bts_vuelos_20261211_0719` (16,4 GB, pg_dump -Fd, 3.259 entradas). Corresponde al estado actual (no hubo cambios posteriores) |
| Exportaciones | `salidas/parquet/descriptivo` (132), `salidas/parquet/predictivo` (132), `salidas/bi` (23 objetos); vigentes por huella |
| WSL (fase `wsl`, log `E:\Programs\_instaladores\logs\instalacion_wsl_20261211_073855.log`) | `wsl --install --no-distribution` → «operación correcta; los cambios surten efecto al reiniciar». WSL 3.0.5.0, kernel 6.18.58.1-1 ya presente |
| Docker Desktop (log `instalacion_docker_20261211_073643.log`) | **NO instalado.** La fase `docker` se ejecutó ANTES que la fase `wsl`: el instalador terminó con código 8 («Docker Desktop requires the Virtual Machine Platform Windows feature, which is not enabled», `%LOCALAPPDATA%\Docker\install-log.txt`) y el grupo `docker-users` no existe. `E:\Programs\Docker\Docker` y `E:\DockerData` vacíos. Se repite tras el reinicio |
| `.wslconfig` | `%UserProfile%\.wslconfig`: 12 GB, 6 CPU, swap 8 GB en `E:\WSLData\swap.vhdx` (copia en `config/wslconfig.proyecto`) |
| Espacio libre | **C: 2,6 GB** (bajó desde 4,9 GB por la habilitación de WSL / Plataforma de VM), D: ≈ 188 GB (tras el respaldo de 16,4 GB), E: 114,6 GB |
| Procesos de Claude | Ninguno en ejecución |

**Riesgo de espacio en C:** el instalador de Docker descomprime archivos temporales en `%TEMP%` (C:). Con 2,6 GB libres puede fallar. Por eso, en el paso 2 se redirige `TEMP`/`TMP` a `E:\Programs\_instaladores\tmp` dentro de la misma consola de administrador. No se toca ninguna configuración global.

### Decisiones vigentes de esta etapa
- **Infraestructura definitiva:** PostgreSQL 17.4 en Docker (`postgres:17.4`).
  - Puerto definitivo `127.0.0.1:5433`; `5434` solo durante la migración.
  - Volumen con nombre `bts_pgdata`, con los datos de Docker en `E:\DockerData` y el programa en `E:\Programs\Docker`.
- **Migración por estrategia A** (`pg_dump -Fd` → `pg_restore -j 4`).
  - Descartadas: B (tubería directa: un hilo, sin punto de recuperación), C para el histórico (≈ 3 h; se usará solo como prueba integral del ETL en una base aislada) y copiar el PGDATA de Windows (prohibido).
- **Credenciales de Docker** en `E:\BTS_Grupo3_DE\secretos\docker.env`, fuera del repositorio. Se usa siempre `herramientas\compose.ps1`, que rechaza `down -v`.
- **Instancia transitoria:** se conserva intacta hasta que Docker esté validado **y** el usuario autorice eliminarla.
- **Control de dependencias:** huellas por capa (`docs/22`). Curado sellado sin reprocesar; hechos, agregados y BI reconstruidos con justificación.

### Pasos EXACTOS para continuar después del reinicio
**Usuario.** Paso 1: comprobar WSL en una PowerShell normal.
```powershell
wsl --version          # debe mostrar WSL >= 2.1.5 (había 3.0.5.0)
wsl --status
```
**Usuario.** Paso 2: instalar Docker Desktop en PowerShell **COMO ADMINISTRADOR**.
```powershell
cd D:\Downloads\BTS_Vuelos_2011_2021\data_engineer\data_engineering
New-Item -ItemType Directory -Force E:\Programs\_instaladores\tmp | Out-Null
$env:TEMP = 'E:\Programs\_instaladores\tmp'; $env:TMP = 'E:\Programs\_instaladores\tmp'   # solo esta consola (C: casi lleno)
powershell -ExecutionPolicy Bypass -File herramientas\instalar_wsl_docker.ps1 -Fase docker
```
- **Resultado esperado:** «Código de salida del instalador: 0» y el usuario agregado a `docker-users`.
- Si el instalador lo pide, cerrar sesión y volver a entrar.
- Abrir **Docker Desktop** una vez, aceptar la ventana inicial y dejar **desactivado** «Expose daemon on tcp://localhost:2375».
- Si el código no es 0, revisar `E:\Programs\_instaladores\logs\` y `%LOCALAPPDATA%\Docker\install-log.txt`, y avisar a Claude.

**Usuario.** Paso 3: avisar a Claude que Docker Desktop está abierto. No hace falta iniciar la instancia transitoria; Claude la inicia.

**Claude**, en este orden y en PowerShell normal (sin administrador):
1. `docker version`, `docker info`, `docker compose version`, `docker run --rm hello-world`. Verificar que los `.vhdx` están en `E:\DockerData` y medir C: y E:.
2. `powershell -File herramientas\pg_local_transitorio.ps1 iniciar` (la transitoria vuelve a 5433, sin cambios).
3. `powershell -File herramientas\migrar_a_docker.ps1 -Fase preparar`: contenedor en 127.0.0.1:5434, modo `restauracion`. Exige ≥ 95 GB libres en E:.
4. `... -Fase restaurar` (pg_restore -j 4 + marcador `bts-grupo3-docker` + ANALYZE). Usa el respaldo de `D:\BTS_Respaldo\bts_vuelos_20261211_0719` (registrado en `resultados\logs\migracion\ultimo_respaldo.txt`).
5. `... -Fase validar`: conteos de cada capa, B/R/S, agregados, huellas de control y KPIs; 5433 debe ser igual a 5434.
6. `... -Fase cambiar`: detiene la transitoria sin borrar y publica Docker en 127.0.0.1:5433.
7. Pruebas contra Docker:
   - unitarias;
   - integración (`bts_pruebas` en el contenedor; detección automática de Linux);
   - aceptación;
   - `estado-capas` y `calidad-global`;
   - prueba integral desde los CSV de enero de 2011 en una base aislada (`BTS_PG_BASE=bts_poc_docker`, `BTS_SALIDAS` y `BTS_SALIDAS_EXPORT` en carpetas separadas).
8. Persistencia: `compose.ps1 stop/start`, `restart`, `down` (sin `-v`) / `up -d`. Tras cada paso, verificar conteos y marcador.
9. Exportaciones: comprobar su vigencia contra Docker; si las huellas coinciden, no se regeneran.
10. Documentación final (`README`, `docs/08`, `10`, `17`, `19`, `20`, `21`), repositorio preparado e informe de cierre.

**Recuperación** si algo falla en Docker: `powershell -File herramientas\migrar_a_docker.ps1 -Fase revertir` detiene el contenedor, conserva el volumen y vuelve a iniciar la transitoria en 5433. Sin autorización del usuario no se borran volúmenes, la transitoria ni el respaldo.

### Docker: INSTALADO, MIGRADO Y VALIDADO (11/12/2026, 14:15–16:30 UTC)
| Paso | Resultado |
|---|---|
| Verificación | Docker Desktop 4.102.0, Engine 29.10.1, Compose 5.8.1, WSL 3.0.5 (6 CPU / 11,7 GiB). Datos en `E:\DockerData\disk\docker_data.vhdx`; daemon no expuesto (2375 cerrado) |
| Capacidad | Normal: pico ≈ 10 GB libres en E: (insuficiente). Ajuste temporal en el contenedor (`max_wal_size` 2 GB, 2 trabajadores de mantenimiento) + freno de 15 GB → mínimo real 31,4 GB. Alternativa D: documentada |
| `preparar` | Contenedor `bts_postgres` (`postgres:17.4`) saludable en 127.0.0.1:5434, modo restauración |
| `restaurar` + `posrestauracion` | pg_restore -j 4 en ≈ 45 min, 0 errores; ajustes revertidos; marcador `bts-grupo3-docker`; ANALYZE 3,3 min. (El script informó un falso error por ExitCode vacío de PowerShell: corregido) |
| `validar` | **12/12 comparaciones iguales** entre 5433 y 5434 |
| `cambiar` | Transitoria detenida (84 GB conservados); Docker en **127.0.0.1:5433** |
| Pruebas en Docker | Unitarias 76/76, integración 19/19, aceptación 8/8, CG01–CG20 cumplen, prueba integral desde CSV 21/21 + idempotencia, persistencia (stop/start, restart, down/up) aprobada |
| Exportaciones | Descriptiva, predictiva y BI vigentes contra Docker (huellas); no se regeneraron |
| RAW | 132/132 SHA iguales al manifiesto |
| Documentación | `docs/08`, `17` §11, `19`, `20`, `21`, `22`, `23_INFORME_CIERRE_V3_1.md`, README |
| Repositorio | `../entrega_repositorio/5-data-engineer` regenerado (sin commit ni push) |

### Estado final
- **PostgreSQL del proyecto: Docker** (`bts_postgres`, volumen `bts_pgdata`, 127.0.0.1:5433).
  - Iniciar: `powershell -File herramientas\compose.ps1 up -d`.
- **Instancia transitoria:** detenida y conservada en `E:\BTS_Grupo3_DE`.
  - Volver a ella: `powershell -File herramientas\migrar_a_docker.ps1 -Fase revertir`.
- **Respaldo lógico** conservado en `D:\BTS_Respaldo\bts_vuelos_20261211_0719`.
- **PostgreSQL nativo** sin cambios.
- **Espacio libre:** C: 3,0 GB, D: 193,3 GB, E: 30,5 GB. `config/local.toml` tiene `margen_minimo_gb = 15` mientras coexistan las dos instancias.

### Pendientes que requieren al usuario
1. Autorizar, si lo desea, la eliminación de la instancia transitoria (libera 84 GB en E:). Después, devolver el margen a 40 GB en `local.toml`.
2. Confirmar el repositorio definitivo y autorizar el commit y el push de `5-data-engineer`.
3. Pendientes del equipo, sin resolución atribuida: aceptación de K12–K22 y S; conciliación de identidad P02; ampliación climatológica (el piloto sigue siendo piloto).

## Siguiente acción concreta
Ninguna acción técnica pendiente de Data Engineering. Esperando las decisiones del usuario indicadas en «Pendientes que requieren al usuario».
