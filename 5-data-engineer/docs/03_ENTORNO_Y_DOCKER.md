# Entorno verificado (2026-12-10, solo lectura) y propuesta de PostgreSQL en Docker

## 1. Estado medido
| Elemento | Resultado |
|---|---|
| SO | Windows 11 **Home** 10.0.26300, 64 bits |
| CPU / RAM | Intel i7-9700, 8 núcleos / 8 hilos; 31,8 GiB (34.176.655.360 bytes) |
| Virtualización | Hipervisor presente (VBS en ejecución) → virtualización habilitada en firmware. WMI informa `VirtualizationFirmwareEnabled=False`, valor habitual cuando ya hay un hipervisor activo |
| Python | 3.13.2 en `C:\Users\Maria\AppData\Local\Programs\Python\Python313\python.exe` (por defecto); 3.10 también instalado (`py -0p`) |
| Paquetes (3.13) | numpy 2.5.0, scipy 1.18.0, h5py 3.16.0, pip 24.3.1. **Sin** pandas, pyarrow, duckdb, psycopg, tzdata |
| `zoneinfo` | **Sin base IANA** (`ZoneInfo('America/Guatemala')` falla) |
| Entornos virtuales | Ninguno en el proyecto (`pyvenv.cfg` no encontrado); conda no instalado |
| PostgreSQL nativo | 17.4, servicio `postgresql-x64-17` (Running, Automatic), datos en `E:\Programs\PostgreSQL\17\data`, **escucha en 0.0.0.0:5432 y [::]:5432** |
| Cliente `psql` | 17.4 en `C:\Program Files\PostgreSQL\17\bin\psql.exe` (lo usará el cargador) |
| Docker / Podman / Compose | **No instalados** |
| WSL | **No instalado** (`wsl.exe`: "The Windows Subsystem for Linux is not installed") |
| Discos | C: **4,7 GB libres**; D: 228,4 GB libres; E: 201,2 GB libres |
| Datos | RAW en `D:\Downloads\BTS_Vuelos_2011_2021\data_engineer\Descomprimidos` (132 CSV, 28,03 GiB) + ZIP originales en `D:\Downloads\BTS_Vuelos_2011_2021\2011…2021` |

**Compatibilidad con Docker Desktop:** en Windows 11 Home solo existe el backend **WSL2** (Hyper-V no está disponible en Home). Requisitos: WSL2 + Virtual Machine Platform (no instalados; se instalan con `wsl --install`, que requiere administrador y reinicio) y virtualización habilitada (sí). Instalar Docker Desktop en C: ocupa unos 2–3 GB de programa; **sus datos (disco virtual `docker_data.vhdx`) deben moverse a D:** antes de crear volúmenes.

## 2. Propuesta (preparada en `docker/`, no iniciada)
| Requisito | Solución |
|---|---|
| No interferir con el PostgreSQL nativo | Puerto publicado `127.0.0.1:5433` → 5432 interno. El nativo sigue en 5432 sin cambios |
| No llenar C: | Docker Desktop → *Settings › Resources › Advanced › Disk image location* = `D:\DockerData` **antes** del primer `docker compose up` |
| Persistencia | Volumen con nombre `bts_pgdata` (sobrevive a `docker compose down`; solo `down -v` lo borra) |
| Reproducible | `docker/docker-compose.yml` con imagen fijada (`postgres:17.4`) + DDL montado en `docker-entrypoint-initdb.d` |
| Variables de entorno | `.env` (ignorado por Git) a partir de `.env.example`; `:?` hace fallar Compose si falta una variable |
| Sin contraseñas reales | Solo marcadores en `.env.example`; el cliente usa `pgpass.conf` |
| 66,8 M filas | Estimación a partir de ene-2011: staging ≈ **24 GB** de tabla + ≈ 1,7 GB de PK; WAL transitorio hasta 8 GB (`max_wal_size`); capas curada/dimensional por definir. **Reservar 60–80 GB en D:** para el disco de Docker |
| Memoria | `shared_buffers=2GB`, `maintenance_work_mem=1GB`. Opcional: limitar WSL2 con `%UserProfile%\.wslconfig` (`memory=12GB`), solo con autorización (es configuración del sistema) |

**Por qué un volumen con nombre y no una carpeta de D: montada:** PGDATA necesita permisos y `fsync` POSIX. Los *bind mounts* de NTFS a través de WSL2 son lentos y PostgreSQL suele rechazar sus permisos. El volumen vive en el disco virtual de Docker, que se ubica en D:.

**Alternativas consideradas:** (a) usar el PostgreSQL nativo: no cumple "contenedores Docker" del PDF y obligaría a modificar un servicio existente; (b) Podman Desktop: el profesor lo admite (Clase 3 ~2:32) y también requiere WSL2, pero hay menos documentación para el equipo; (c) PostgreSQL en una VM: más pesado y sin ventaja.

> **Actualización 2A.1:** D: es un disco **HDD** (C: y E: están en el mismo SSD). El procedimiento exacto, con las fuentes oficiales y el riesgo de Windows Home, está en `08_INSTALACION_WSL2_DOCKER.md`, que sustituye a la lista siguiente.

## 3. Acciones que requieren autorización (no ejecutadas)
1. `wsl --install` (administrador + reinicio).
2. Instalar Docker Desktop y mover *Disk image location* a D:.
3. Copiar `docker/.env.example` → `docker/.env` con una contraseña local; crear `%APPDATA%\postgresql\pgpass.conf`.
4. Opcional: `.wslconfig` con un límite de memoria.
5. Opcional: `pip install tzdata` (solo si se van a ejecutar los scripts del DA en este equipo; el pipeline DE no lo necesita).
