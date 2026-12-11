# Instalación de WSL2 y Docker Desktop y migración de PostgreSQL a Docker (versión 3.1)

**Componente:** `D:\Downloads\BTS_Vuelos_2011_2021\data_engineer\data_engineering` (la antigua carpeta `fase2a_data_engineering` es solo histórica).
**Estado (11/12/2026): EJECUTADO.** WSL 3.0.5, Docker Desktop 4.102.0 (Engine 29.10.1, Compose 5.8.1) instalados. Base migrada a `bts_postgres` (127.0.0.1:5433) y validada (12/12). Resultados: `docs/17` §11 y `docs/23`. Este documento reemplaza la versión 2A.1.

## 0. Hechos verificados (11/12/2026)
| Elemento | Valor | Consecuencia |
|---|---|---|
| Windows | 11 Home, compilación 26300 | Docker Desktop solo admite contenedores **Linux** en Home; es lo que usamos. La lista oficial de requisitos nombra Pro/Enterprise/Education 23H2+, así que Home es un riesgo documentado, no un bloqueo. |
| Virtualización | Hipervisor activo (VBS en ejecución) | Habilitada en el firmware |
| WSL | No instalado | Se instala sin distribución |
| Servicio *Server* (LanmanServer) | Automático | Requisito de Docker cumplido |
| CPU / RAM | 8 núcleos / 31,8 GB | WSL2 limitado a 6 núcleos y 12 GB |
| C: | ≈ 4,9 GB libres | Solo los componentes que Windows exige en C: |
| D: (HDD) | ≈ 209 GB libres | Respaldo lógico intermedio (`D:\BTS_Respaldo`) |
| E: (SSD) | ≈ 115 GB libres | `E:\Programs\Docker`, `E:\DockerData`, `E:\WSLData` |
| PostgreSQL nativo | 17.4, servicio `postgresql-x64-17`, 0.0.0.0:5432, datos en `E:\Programs\PostgreSQL\17\data` | **Nunca se modifica** |
| Instancia transitoria | `E:\BTS_Grupo3_DE\pg_local_5433` (≈ 78 GB) | Se conserva hasta que la base en Docker se valide **y el usuario autorice eliminarla** |

## 1. Ubicaciones
| Componente | Ubicación | Mecanismo oficial |
|---|---|---|
| Docker Desktop (programa) | `E:\Programs\Docker` | `--installation-dir=E:\Programs\Docker` |
| Imágenes, contenedores y volúmenes (disco de la distribución `docker-desktop`) | `E:\DockerData` | `--wsl-default-data-root=E:\DockerData` (antes de crear cualquier imagen o volumen) |
| Swap de WSL2 | `E:\WSLData\swap.vhdx` | `swapFile` en `%UserProfile%\.wslconfig` |
| Instaladores descargados | `E:\Programs\_instaladores` | Descarga oficial; SHA-256 y firma Authenticode verificados |
| WSL (plataforma) | `C:\Program Files\WSL` y componentes de Windows | **Permanece en C:** (paquete del sistema, no reubicable oficialmente; ≈ 0,5 GB) |
| Volumen PostgreSQL `bts_pgdata` | Dentro del disco de `E:\DockerData` | Volumen con nombre de Docker |
| Respaldo lógico | `D:\BTS_Respaldo\bts_vuelos_<fecha>` | `pg_dump -Fd` |
| Contraseñas y variables de Docker | `E:\BTS_Grupo3_DE\secretos\docker.env` y `pgpass.conf` | Fuera del repositorio; `herramientas\compose.ps1` las usa |

No se usan enlaces simbólicos ni modificaciones del registro.

## 2. Recursos de WSL2 (`%UserProfile%\.wslconfig`; copia en `config/wslconfig.proyecto`)
```ini
[wsl2]
memory=12GB          # PostgreSQL: shared_buffers 2 GB + maintenance_work_mem 1 GB × 4 trabajadores de restauración + caché
processors=6         # deja 2 núcleos a Windows, al PostgreSQL nativo y a la instancia transitoria
swap=8GB
swapFile=E:\\WSLData\\swap.vhdx
[experimental]
autoMemoryReclaim=gradual
```
No existía un `.wslconfig` previo; si existiera, se guarda una copia `.wslconfig.respaldo_<fecha>`.

## 3. Instalación (requiere administrador; el usuario reinicia)
**Fase 1, WSL sin distribución.** En PowerShell **como administrador**:
```powershell
cd D:\Downloads\BTS_Vuelos_2011_2021\data_engineer\data_engineering
powershell -ExecutionPolicy Bypass -File herramientas\instalar_wsl_docker.ps1 -Fase wsl
```
- Ejecuta `wsl --install --no-distribution`: habilita la plataforma de máquina virtual y WSL, sin Ubuntu.
- Resultado esperado: mensaje de éxito y solicitud de reinicio. **Reinicie Windows usted mismo.**
- Antes de reiniciar, detenga la instancia transitoria: `powershell -File herramientas\pg_local_transitorio.ps1 detener`.

**Fase 2, Docker Desktop.** Después del reinicio, de nuevo como administrador:
```powershell
powershell -ExecutionPolicy Bypass -File herramientas\instalar_wsl_docker.ps1 -Fase docker
```
- Ejecuta `wsl --update` y verifica la firma del instalador.
- Instala con `install --quiet --accept-license --backend=wsl-2 --no-windows-containers --installation-dir=E:\Programs\Docker --wsl-default-data-root=E:\DockerData`.
- Agrega al usuario al grupo `docker-users`.
- Si el instalador lo pide, cierre sesión. Abra Docker Desktop una vez (acepte la ventana inicial) y deje desactivada la opción «Expose daemon on tcp://localhost:2375».

Los registros quedan en `E:\Programs\_instaladores\logs\`.

**Verificación** (PowerShell normal):
```powershell
wsl --version; docker version; docker info --format '{{.OperatingSystem}} {{.DockerRootDir}}'; docker compose version
docker run --rm hello-world
Get-ChildItem E:\DockerData -Recurse -Filter *.vhdx | Select FullName, @{n='GB';e={[math]::Round($_.Length/1GB,2)}}
```

## 4. Docker Compose del proyecto
- `docker/docker-compose.yml`:
  - imagen `postgres:17.4`, la misma versión que la instancia transitoria y el cliente nativo;
  - publicada **solo en 127.0.0.1**;
  - volumen con nombre `bts_pgdata`;
  - `config/postgres/proyecto.conf` montado en solo lectura;
  - comprobación de salud con `pg_isready` y una consulta real.
- `docker/initdb/00_inicializar.sh` corre solo la primera vez, con el volumen vacío:
  - `BTS_INIT_MODO=ddl` crea el esquema desde `sql/ddl` y el marcador `bts-grupo3-docker`;
  - `BTS_INIT_MODO=restauracion` deja la base vacía para `pg_restore`.
- **Envoltorio obligatorio:** `powershell -File herramientas\compose.ps1 <up -d | ps | stop | start | restart | logs | down>`. Lee las variables de `E:\BTS_Grupo3_DE\secretos\docker.env` y **rechaza `down -v`**.
- **Marcador:** el ETL solo escribe si la base tiene `bts-grupo3-docker` (o el de la transitoria). `bd-inicializar --marcar-instancia-docker` verifica antes que el servidor sea Linux con `data_directory` en `/var/lib/postgresql`. El nativo (Windows, 5432) está prohibido por configuración y por código.

## 5. Migración (estrategia A: respaldo y restauración lógica)
| Alternativa | Evaluación | Decisión |
|---|---|---|
| **A. `pg_dump -Fd -j 4 --compress=zstd:3` → `pg_restore -j 4`** | Paralela en el volcado y en la restauración, con los índices reconstruidos en paralelo. Deja un respaldo verificable en D: (el HDD tiene espacio de sobra) y es reanudable: el respaldo se reutiliza si la restauración falla. La transitoria solo se lee. | **Seleccionada** |
| B. Transferencia directa `pg_dump \| psql` | No guarda archivo intermedio, pero es de un solo hilo (índices en serie), y un corte obliga a empezar de nuevo sin respaldo. | Descartada: más lenta y sin punto de recuperación |
| C. Reconstrucción del pipeline en Docker | Unas 3 h de cómputo para 132 meses y regeneración de las exportaciones; demuestra reproducibilidad. | Descartada para el histórico (A es más rápida y conserva exactamente los datos validados). Se usa **para la prueba integral del ETL en Docker** sobre una base aislada. |
| Copiar los archivos físicos del PGDATA de Windows | Formato dependiente de la plataforma | **Prohibido** |

Comandos (PowerShell normal; Docker Desktop iniciado):
```powershell
powershell -File herramientas\migrar_a_docker.ps1 -Fase respaldo    # pg_dump de la transitoria (5433) a D:\BTS_Respaldo
powershell -File herramientas\migrar_a_docker.ps1 -Fase preparar    # contenedor en 127.0.0.1:5434, modo restauracion
powershell -File herramientas\migrar_a_docker.ps1 -Fase restaurar   # pg_restore -j 4 + marcador Docker + ANALYZE
powershell -File herramientas\migrar_a_docker.ps1 -Fase validar     # conteos, B/R/S, agregados, huellas, KPIs: 5433 = 5434
powershell -File herramientas\migrar_a_docker.ps1 -Fase cambiar     # detiene la transitoria (sin borrar) y publica Docker en 5433
```
- **Capacidad.** `preparar` exige ≥ 95 GB libres en E: y `respaldo` ≥ 40 GB en D:. Tras la restauración, E: queda con ≈ 25 GB libres mientras se conserve la transitoria. Al eliminarla, con autorización, se recuperan ≈ 78 GB.
- **Recuperación.** Si algo falla, `-Fase revertir` detiene el contenedor (el volumen se conserva) y vuelve a iniciar la transitoria en 5433. Un `pg_restore` fallido deja la base del contenedor incompleta y la fase siguiente se niega a continuar. Para rehacerla hay que borrar el volumen, lo cual requiere autorización explícita.

## 6. Operación
| Acción | Comando |
|---|---|
| Iniciar | `powershell -File herramientas\compose.ps1 up -d` |
| Estado | `powershell -File herramientas\compose.ps1 ps` |
| Detener / iniciar / reiniciar | `… compose.ps1 stop` / `start` / `restart` |
| Registros | `… compose.ps1 logs --tail 100` |
| Respaldo | `pg_dump -Fd -j 4 --compress=zstd:3 -h 127.0.0.1 -p 5433 -U bts_etl -d bts_vuelos -f D:\BTS_Respaldo\<nombre>` |
| Restauración | Volumen nuevo (modo restauracion) + `pg_restore -j 4 -d bts_vuelos <respaldo>` + marcador |
| Diagnóstico | `docker inspect bts_postgres`, `docker system df`, `python -I ejecutar.py estado-capas` |

`docker compose down` (sin `-v`) conserva el volumen. **Nunca** se usa `down -v` ni `docker volume rm bts_pgdata` sin autorización.
