<#
Instancia PostgreSQL 17 LOCAL Y TRANSITORIA del proyecto (mientras WSL2/Docker no estén autorizados).

- Usa los binarios ya instalados (C:\Program Files\PostgreSQL\17\bin) SIN tocar el servicio nativo
  `postgresql-x64-17`, su configuración, su puerto 5432 ni su directorio de datos (E:\Programs\PostgreSQL\17\data).
- Clúster propio en E:\BTS_Grupo3_DE\pg_local_5433\data, escucha SOLO en 127.0.0.1:5433.
- Se ejecuta como proceso del usuario (no es un servicio de Windows ni requiere administrador).

Uso:  powershell -File herramientas\pg_local_transitorio.ps1 iniciar|detener|estado
#>
param([Parameter(Mandatory)][ValidateSet('iniciar','detener','estado')][string]$accion)
$ErrorActionPreference = 'Stop'
$bin   = 'C:\Program Files\PostgreSQL\17\bin'
$data  = 'E:\BTS_Grupo3_DE\pg_local_5433\data'
$log   = 'E:\BTS_Grupo3_DE\pg_local_5433\logs\pg_ctl.log'
$nativo = 'E:\Programs\PostgreSQL\17\data'

# Salvaguardas: nunca operar sobre el directorio del servicio nativo ni sobre el puerto 5432.
if ((Resolve-Path $data).Path.TrimEnd('\') -ieq $nativo) { throw 'Directorio de datos = PostgreSQL nativo. Abortado.' }
$conf = Get-Content "$data\postgresql.conf" -Raw
if ($conf -notmatch "include '.+proyecto\.conf'") { throw 'El clúster no incluye config/postgres/proyecto.conf. Abortado.' }
$env:PGDATA = $null; $env:PGPORT = $null

switch ($accion) {
  'iniciar' {
    if (Get-NetTCPConnection -State Listen -LocalPort 5433 -ErrorAction SilentlyContinue) {
      Write-Output 'El puerto 5433 ya está en uso (¿instancia ya iniciada o contenedor Docker?).'; & "$bin\pg_ctl.exe" status -D $data; break }
    & "$bin\pg_ctl.exe" start -D $data -l $log -w -t 120
  }
  'detener' { & "$bin\pg_ctl.exe" stop -D $data -m fast -w -t 300 }
  'estado'  { & "$bin\pg_ctl.exe" status -D $data }
}
