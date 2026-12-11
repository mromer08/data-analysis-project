<#
Migración de `bts_vuelos` desde la instancia local transitoria (127.0.0.1:5433) a PostgreSQL en Docker.
Estrategia A (seleccionada): respaldo lógico pg_dump -Fd (formato directorio, comprimido, paralelo) en D: y
pg_restore -j 4 en el contenedor. La instancia transitoria NO se modifica ni se elimina.

Fases (PowerShell normal, sin administrador; Docker Desktop debe estar en ejecución):
  respaldo     pg_dump de la instancia transitoria a D:\BTS_Respaldo\bts_vuelos_<fecha>  (solo lectura)
  preparar     crea el archivo de variables fuera del repo y levanta el contenedor en 127.0.0.1:5434 (modo restauracion)
  restaurar    pg_restore -j 4 + marcador bts-grupo3-docker + ANALYZE
  validar      compara conteos y huellas entre 5433 (transitoria) y 5434 (Docker)
  cambiar      detiene ORDENADAMENTE la transitoria (sin borrar datos) y publica el contenedor en 127.0.0.1:5433
  revertir     detiene el contenedor (sin borrar el volumen) y vuelve a iniciar la transitoria en 5433
Registro: resultados\logs\migracion\*.log
#>
param([Parameter(Mandatory)][ValidateSet('respaldo', 'preparar', 'restaurar', 'posrestauracion', 'validar', 'cambiar', 'revertir')][string]$Fase,
      [string]$Respaldo = '')
$ErrorActionPreference = 'Stop'
$raiz = Resolve-Path (Join-Path $PSScriptRoot '..')
$bin = 'C:\Program Files\PostgreSQL\17\bin'                     # solo herramientas cliente (pg_dump/pg_restore/psql)
$sec = 'E:\BTS_Grupo3_DE\secretos'
$envFile = if ($env:BTS_DOCKER_ENV) { $env:BTS_DOCKER_ENV } else { "$sec\docker.env" }
$logDir = Join-Path $raiz 'resultados\logs\migracion'; New-Item -ItemType Directory -Force $logDir | Out-Null
Start-Transcript -Path (Join-Path $logDir ("{0}_{1:yyyyMMdd_HHmmss}.log" -f $Fase, (Get-Date))) | Out-Null
$env:PGPASSFILE = "$sec\pgpass.conf"; $env:PGHOST = $null; $env:PGPORT = $null; $env:PGUSER = $null; $env:PGDATABASE = $null
function Paso($t) { "`n=== $t  ($((Get-Date).ToUniversalTime().ToString('s'))Z)" }
function Psql($puerto, $sql, $db = 'bts_vuelos') { & "$bin\psql.exe" -X -w -h 127.0.0.1 -p $puerto -U bts_etl -d $db -At -v ON_ERROR_STOP=1 -c $sql }
function Libre($u) { [math]::Round((Get-PSDrive $u).Free / 1GB, 1) }
"Nativo: $((Get-Service postgresql-x64-17).Status); C:$(Libre C) D:$(Libre D) E:$(Libre E) GB libres"
$sw = [Diagnostics.Stopwatch]::StartNew()

switch ($Fase) {
  'respaldo' {
    if ((Libre D) -lt 40) { throw 'D: con menos de 40 GB libres: no se genera el respaldo' }
    Psql 5433 "SELECT control.afirmar(EXISTS (SELECT 1 FROM control.instancia WHERE id = 'bts-grupo3-local-transitorio'), 'origen = transitoria')" | Out-Null
    $dest = "D:\BTS_Respaldo\bts_vuelos_{0:yyyyMMdd_HHmm}" -f (Get-Date)
    New-Item -ItemType Directory -Force (Split-Path $dest) | Out-Null
    Paso "pg_dump -Fd -j 4 --compress=zstd:3 -> $dest"
    & "$bin\pg_dump.exe" -w -h 127.0.0.1 -p 5433 -U bts_etl -d bts_vuelos -Fd -j 4 --compress=zstd:3 -f $dest
    if ($LASTEXITCODE -ne 0) { throw "pg_dump terminó con código $LASTEXITCODE" }
    $mb = [math]::Round((Get-ChildItem $dest -Recurse | Measure-Object Length -Sum).Sum / 1MB, 1)
    "Respaldo: $dest  $mb MB  en $([math]::Round($sw.Elapsed.TotalMinutes,1)) min"
    & "$bin\pg_restore.exe" -l $dest | Measure-Object -Line | ForEach-Object { "Entradas en el índice del respaldo: $($_.Lines)" }
    Set-Content (Join-Path $logDir 'ultimo_respaldo.txt') $dest
  }
  'preparar' {
    docker version --format '{{.Server.Version}}' | ForEach-Object { "Docker Engine $_" }
    if (Get-NetTCPConnection -State Listen -LocalPort 5434 -ErrorAction SilentlyContinue) { throw 'El puerto 5434 está ocupado' }
    if ((Libre E) -lt 95) { throw "E: con $(Libre E) GB libres; la restauración necesita ≈ 90 GB (datos + índices + WAL)" }
    if (-not (Test-Path $envFile)) {
      # Misma contraseña local de bts_etl que la transitoria: el pgpass existente sirve para 5433 y 5434.
      $pw = (Get-Content "$sec\pw_bts_etl.txt" -Raw).Trim()
      @("POSTGRES_IMAGE_TAG=17.4", "POSTGRES_DB=bts_vuelos", "POSTGRES_USER=bts_etl", "POSTGRES_PASSWORD=$pw",
        "PG_HOST_PORT=5434", "BTS_INIT_MODO=restauracion") | Set-Content -Path $envFile -Encoding ascii
      Add-Content "$sec\pgpass.conf" "127.0.0.1:5434:*:bts_etl:$pw" -Encoding ascii
      "Archivo de variables creado fuera del repositorio: $envFile"
    }
    Paso 'docker compose up -d (puerto temporal 5434, modo restauracion)'
    & powershell -NoProfile -File (Join-Path $PSScriptRoot 'compose.ps1') up -d
    for ($i = 0; $i -lt 60; $i++) {
      $s = docker inspect -f '{{.State.Health.Status}}' bts_postgres 2>$null
      if ($s -eq 'healthy') { break }; Start-Sleep 5
    }
    "Estado del contenedor: $s"; if ($s -ne 'healthy') { throw 'El contenedor no quedó saludable' }
    docker volume inspect bts_pgdata --format '{{.Mountpoint}} {{.Driver}}'
    Psql 5434 'SELECT version()'
  }
  'restaurar' {
    if (-not $Respaldo) { $Respaldo = (Get-Content (Join-Path $logDir 'ultimo_respaldo.txt')).Trim() }
    $n = Psql 5434 "SELECT count(*) FROM pg_namespace WHERE nspname IN ('staging','curado','dw')"
    if ([int]$n -ne 0) { throw 'La base del contenedor ya tiene esquemas del proyecto: no se restaura encima' }
    # Parámetros SOLO para la restauración y SOLO en el contenedor (postgresql.auto.conf del volumen): acotan WAL y
    # temporales para que el disco virtual de Docker (que no se encoge) no crezca de más. Se revierten al terminar.
    Paso 'Ajustes temporales de restauración (ALTER SYSTEM en el contenedor)'
    Psql 5434 "ALTER SYSTEM SET max_wal_size = '2GB'" | Out-Null
    Psql 5434 "ALTER SYSTEM SET maintenance_work_mem = '2GB'" | Out-Null
    Psql 5434 "ALTER SYSTEM SET max_parallel_maintenance_workers = 2" | Out-Null
    Psql 5434 "SELECT pg_reload_conf()" | Out-Null
    Psql 5434 "SELECT name || '=' || setting || coalesce(unit,'') FROM pg_settings WHERE name IN ('max_wal_size','maintenance_work_mem','max_parallel_maintenance_workers','wal_level')"
    Paso "pg_restore -j 4 desde $Respaldo (freno: E: >= 15 GB)"
    $p = Start-Process -FilePath "$bin\pg_restore.exe" -NoNewWindow -PassThru -RedirectStandardError (Join-Path $logDir 'pg_restore_stderr.log') -ArgumentList @(
      '-w', '-h', '127.0.0.1', '-p', '5434', '-U', 'bts_etl', '-d', 'bts_vuelos', '-j', '4', '--exit-on-error', $Respaldo)
    $null = $p.Handle      # retener el handle: sin esto PowerShell 5.1 devuelve ExitCode vacío (defecto corregido)
    $muestras = Join-Path $logDir 'restauracion_recursos.csv'
    'utc,e_libre_gb,vhdx_gb,contenedor_mem' | Set-Content $muestras -Encoding ascii
    while (-not $p.HasExited) {
      $vhdx = [math]::Round((Get-Item 'E:\DockerData\disk\docker_data.vhdx').Length / 1GB, 2)
      $mem = (docker stats --no-stream --format '{{.MemUsage}}' bts_postgres) -replace ',', ';'
      "$((Get-Date).ToUniversalTime().ToString('s')),$(Libre E),$vhdx,$mem" | Add-Content $muestras -Encoding ascii
      if ((Libre E) -lt 15) { Stop-Process -Id $p.Id -Force; throw 'E: por debajo de 15 GB: restauración detenida (la base del contenedor queda incompleta; la transitoria y el respaldo siguen intactos)' }
      Start-Sleep 30
    }
    $p.WaitForExit()
    if ($p.ExitCode -ne 0) { throw "pg_restore terminó con código $($p.ExitCode) (ver pg_restore_stderr.log; la base del contenedor queda incompleta)" }
    & $PSCommandPath -Fase posrestauracion
  }
  'posrestauracion' {
    if ((Get-Item (Join-Path $logDir 'pg_restore_stderr.log')).Length -gt 0) { throw 'pg_restore_stderr.log no está vacío: revisar antes de continuar' }
    if ([int](Psql 5434 "SELECT count(*) FROM pg_stat_activity WHERE datname = 'bts_vuelos' AND backend_type = 'client backend' AND pid <> pg_backend_pid()") -ne 0) { throw 'Hay sesiones activas: ¿pg_restore sigue en curso?' }
    Paso 'Revertir ajustes temporales'
    foreach ($g in 'max_wal_size', 'maintenance_work_mem', 'max_parallel_maintenance_workers') { Psql 5434 "ALTER SYSTEM RESET $g" | Out-Null }
    Psql 5434 "SELECT pg_reload_conf()" | Out-Null
    "pg_restore: $([math]::Round($sw.Elapsed.TotalMinutes,1)) min"
    Paso 'Marcador de instancia: la copia restaurada pasa a identificarse como el contenedor'
    Psql 5434 "BEGIN; DELETE FROM control.instancia WHERE id = 'bts-grupo3-local-transitorio';
      INSERT INTO control.instancia (id, descripcion) VALUES ('bts-grupo3-docker', 'PostgreSQL en Docker del proyecto (restaurado desde la instancia transitoria con pg_restore)') ON CONFLICT DO NOTHING; COMMIT;"
    Psql 5434 'SELECT id FROM control.instancia'
    Paso 'ANALYZE'
    & "$bin\vacuumdb.exe" -w -h 127.0.0.1 -p 5434 -U bts_etl -d bts_vuelos --analyze-only -j 4
    "Total: $([math]::Round($sw.Elapsed.TotalMinutes,1)) min; E: libre $(Libre E) GB"
  }
  'validar' {
    $consultas = [ordered]@{
      'staging' = 'SELECT count(*) FROM staging.vuelos'; 'curado' = 'SELECT count(*) FROM curado.vuelo'
      'fact' = 'SELECT count(*) FROM dw.fact_vuelos'; 'desvio' = 'SELECT count(*) FROM dw.fact_desvio_aterrizaje'
      'B_R_S' = "SELECT count(*) FILTER (WHERE elegible_b) || '/' || count(*) FILTER (WHERE elegible_r) || '/' || count(*) FILTER (WHERE elegible_s) FROM curado.vuelo"
      'agg_ruta' = 'SELECT count(*) || '':'' || sum(n_b) || '':'' || sum(sum_retraso_llegada) FROM dw.agg_ruta_mensual'
      'control_huellas' = "SELECT md5(string_agg(capa || periodo || coalesce(huella_dependencias,''), ',' ORDER BY capa, periodo)) FROM control.v_transformacion_vigente"
      'dims' = 'SELECT md5(string_agg(t::text, ''|'' ORDER BY aerolinea_key)) FROM dw.dim_aerolinea t'
      'kpi' = 'SELECT k01 || ''/'' || k02 || ''/'' || round(k03, 10) || ''/'' || k11 FROM publica.v_kpi_global_detalle'
      'objetos' = "SELECT (SELECT count(*) FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace WHERE n.nspname IN ('control','calidad','staging','ref','curado','dw','publica','clima')) || ' rel / ' || (SELECT count(*) FROM pg_constraint k JOIN pg_namespace n ON n.oid = k.connamespace WHERE n.nspname IN ('control','calidad','staging','ref','curado','dw','publica','clima')) || ' restricciones / ' || (SELECT count(*) FROM pg_indexes WHERE schemaname IN ('control','calidad','staging','ref','curado','dw','publica','clima')) || ' índices'"
      'clima' = 'SELECT count(*) FROM clima.observacion'
      'calidad_cg' = "SELECT count(*) FROM calidad.control_global"
    }
    $ok = $true
    foreach ($k in $consultas.Keys) {
      $a = Psql 5433 $consultas[$k]; $b = Psql 5434 $consultas[$k]
      $igual = ($a -eq $b); if (-not $igual) { $ok = $false }
      "{0,-16} transitoria={1}  docker={2}  {3}" -f $k, $a, $b, ($(if ($igual) { 'IGUAL' } else { 'DISTINTO' }))
    }
    "Instancia 5434: $(Psql 5434 'SELECT string_agg(id, '','') FROM control.instancia')"
    if (-not $ok) { throw 'La validación encontró diferencias' } else { 'VALIDACIÓN: todas las comparaciones son iguales' }
  }
  'cambiar' {
    Paso 'Detención ordenada de la instancia transitoria (los datos se conservan en E:\BTS_Grupo3_DE)'
    & powershell -NoProfile -File (Join-Path $PSScriptRoot 'pg_local_transitorio.ps1') detener
    (Get-Content $envFile) -replace '^PG_HOST_PORT=.*', 'PG_HOST_PORT=5433' -replace '^BTS_INIT_MODO=.*', 'BTS_INIT_MODO=ddl' | Set-Content $envFile -Encoding ascii
    Paso 'Republicar el contenedor en 127.0.0.1:5433 (down SIN -v conserva el volumen)'
    & powershell -NoProfile -File (Join-Path $PSScriptRoot 'compose.ps1') down
    & powershell -NoProfile -File (Join-Path $PSScriptRoot 'compose.ps1') up -d
    for ($i = 0; $i -lt 60; $i++) { if ((docker inspect -f '{{.State.Health.Status}}' bts_postgres) -eq 'healthy') { break }; Start-Sleep 5 }
    Get-NetTCPConnection -State Listen -LocalPort 5432, 5433 | Format-Table LocalAddress, LocalPort, OwningProcess
    "Marcador en 5433: $(Psql 5433 'SELECT string_agg(id, '','') FROM control.instancia')"
  }
  'revertir' {
    & powershell -NoProfile -File (Join-Path $PSScriptRoot 'compose.ps1') stop
    & powershell -NoProfile -File (Join-Path $PSScriptRoot 'pg_local_transitorio.ps1') iniciar
  }
}
"Nativo al terminar: $((Get-Service postgresql-x64-17).Status)"
Stop-Transcript | Out-Null
