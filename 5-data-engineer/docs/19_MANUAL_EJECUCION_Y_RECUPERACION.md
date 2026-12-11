# Manual de instalación, ejecución y recuperación

## 1. Requisitos
| Elemento | Versión | Notas |
|---|---|---|
| Windows 11 (o Linux/macOS con Docker) | — | Probado en Windows 11 Home, 8 núcleos, 32 GB RAM |
| Python | 3.13 | Biblioteca estándar para todo el pipeline |
| Entorno del proyecto `.venv` | pyarrow, duckdb, tzdata (`requirements.txt`) | Solo para exportar Parquet y verificarlo |
| PostgreSQL 17 | Docker `postgres:17.4` (definitivo) o instancia local transitoria | Siempre `127.0.0.1:5433`, base `bts_vuelos` |
| Cliente `psql` 17 | `C:/Program Files/PostgreSQL/17/bin/psql.exe` (ruta en `config/pipeline.toml`) | |
| Espacio | ≈ 90 GB para la base completa + 8 GB staging + 5 GB Parquet | Freno automático: margen de 40 GB (`[capacidad]`) |

## 2. Configuración (v3.1: reproducible en cualquier ubicación)
| Archivo / variable | Qué define | Versionado |
|---|---|---|
| `config/pipeline.toml` | Parámetros técnicos y rutas **relativas**. Por defecto, el componente vive en `<repo>/5-data-engineer` (`repo_equipo = ".."`) y las entregas de los demás roles se leen desde `{repo_equipo}/1-data-administrator/...` y `{repo_equipo}/2-bi-analyst/...`, sin copiarlas | Sí |
| `config/local.toml` (copiar de `local.toml.example`) | Rutas de **este** equipo: `raw_csv` (132 CSV), `repo_equipo`, `pgpassfile`, `psql`, `[capacidad] ruta_datos_pg` | **No** |
| `BTS_RAW_CSV`, `BTS_REPO_EQUIPO`, `BTS_PSQL` | Igual que `local.toml`, con prioridad sobre él | — |
| `BTS_SALIDAS`, `BTS_SALIDAS_EXPORT`, `BTS_PG_BASE`, `BTS_PG_PUERTO` | Ejecuciones aisladas (prueba integral en una base y carpetas separadas). El puerto 5432 sigue prohibido | — |
| `config/postgres/proyecto.conf` | Parámetros del servidor PostgreSQL (Docker y transitoria) | Sí |
| `%BTS_DOCKER_ENV%` o `E:\BTS_Grupo3_DE\secretos\docker.env` | Variables de Docker Compose con la contraseña (plantilla `docker/.env.example`) | **No** |
| `config/wslconfig.proyecto` | Copia de referencia de `%UserProfile%\.wslconfig` | Sí |

En otro equipo:
1. Clonar el repositorio.
2. Crear `5-data-engineer/config/local.toml` con `raw_csv` y `pgpassfile`.
3. Crear `.venv` desde `requirements.txt`.
4. Levantar Docker con `herramientas/compose.ps1 up -d` y ejecutar la sección 4.

## 3. Base de datos
**Opción A, definitiva y en uso desde v3.1: Docker.** Iniciar con `powershell -File herramientas\compose.ps1 up -d`; en una base nueva, `python -I -B ejecutar.py bd-inicializar --marcar-instancia-docker`. Requiere WSL2 y Docker Desktop (`docs/08_INSTALACION_WSL2_DOCKER.md`). Ubicar el disco de Docker en `E:\DockerData` antes de cargar datos.
```bat
cd docker && copy .env.example .env   & rem editar POSTGRES_PASSWORD
docker compose up -d && docker compose ps
```
El contenedor ejecuta `sql/ddl/*.sql` al crear el volumen e inserta el marcador `bts-grupo3-docker`.

**Opción B, transitoria (histórica; usada en v3.0, hoy detenida y conservada).**
```bat
powershell -File herramientas\pg_local_transitorio.ps1 iniciar
python -I -B ejecutar.py bd-inicializar --marcar-instancia-local
```
Antes de crear el marcador, el comando verifica con el superusuario local que el `data_directory` sea `E:/BTS_Grupo3_DE/pg_local_5433/data` y que el puerto sea 5433. **Nunca opera sobre el servicio nativo.**

## 4. Ejecución completa (orden y tiempos medidos en `docs/17`)
```bat
python -I -B -m unittest discover -s tests                    :: pruebas unitarias
python -I -B -m unittest discover -s tests\integracion        :: integración con PostgreSQL (base bts_pruebas)
python -I -B ejecutar.py limpiar
python -I -B ejecutar.py staging --omitir-limpieza --periodos 201101 ... 202112   :: o lanzador en paralelo
python -I -B ejecutar.py bd-inicializar
python -I -B ejecutar.py referencias
python -I -B ejecutar.py cargar-todo --todos --procesos 3
python -I -B ejecutar.py zonas
python -I -B ejecutar.py identidad
python -I -B ejecutar.py curar --todos --procesos 5
python -I -B ejecutar.py dimensiones
python -I -B ejecutar.py hechos --todos --procesos 4
python -I -B ejecutar.py agregados
python -I -B ejecutar.py calidad-global
.venv\Scripts\python -I -B ejecutar_exportar.py descriptivo
.venv\Scripts\python -I -B ejecutar_exportar.py predictivo
.venv\Scripts\python -I -B ejecutar_exportar.py bi
python -I -B ejecutar.py clima-estaciones
python -I -B ejecutar.py clima-piloto --anio 2011 --mes 1 --aeropuertos 10
python -I -B -m unittest discover -s tests\aceptacion         :: aceptación sobre datos reales
```
Para una prueba de concepto de un mes, se reemplaza `--todos` por `--periodos 201101`.

## 5. Idempotencia y recuperación
| Situación | Qué ocurre | Qué hacer |
|---|---|---|
| Se interrumpe el `staging` | El mes en curso queda en `periodo=AAAAMM.tmp-*`; los meses publicados tienen `_EXITO.json` con SHA de sus artefactos. | `ejecutar.py limpiar` y relanzar: los meses vigentes se omiten (`omitido_idempotente`). |
| Se interrumpe `cargar-todo` | Cada mes es una transacción `psql -1`: o queda completo o no queda nada. | Relanzar: compara la clave de idempotencia de `_EXITO.json` con `control.carga_periodo` y carga solo lo pendiente. |
| Se interrumpe `curar` o `hechos` | La partición nueva se construye aparte y sustituye a la anterior en la misma transacción. | Relanzar sin `--forzar`: omite los periodos ya registrados en `control.transformacion_periodo`. |
| Se cambia una regla | Subir `VERSION_REGLAS_NEGOCIO` y ejecutar `curar --todos --forzar`, `dimensiones`, `hechos --todos --forzar`, `agregados`, `calidad-global`. | El historial conserva cada versión. |
| Falla un control de error | `calidad-global` termina con código ≠ 0; la evidencia queda en `calidad.control_global`. | Revisar el control, corregir y repetir. |
| Disco por debajo del margen | `CapacidadInsuficiente` antes de empezar. | Liberar espacio o ajustar `[capacidad]`. |
| Restaurar la base | `pg_dump -Fc` de `bts_vuelos` + `pg_restore`, o reconstrucción determinista desde RAW con los comandos anteriores. | Las claves y los resultados son reproducibles. |

## 6. Protección del entorno
- El cargador y `bd.psql` rechazan el puerto 5432 y cualquier host no local **antes** de conectar, ignoran `PGHOST`/`PGPORT` y empiezan cada sesión de escritura afirmando el marcador de instancia.
- Los CSV originales solo se leen; el staging comprueba que tamaño y fecha de modificación no cambien durante la lectura.
- Las contraseñas están fuera del repositorio (`config/local.toml`, `E:\BTS_Grupo3_DE\secretos`).
- Detener la instancia transitoria: `powershell -File herramientas\pg_local_transitorio.ps1 detener`. No afecta al servicio nativo.
