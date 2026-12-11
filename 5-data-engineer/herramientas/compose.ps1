<#
Envoltorio de `docker compose` del proyecto: usa SIEMPRE el archivo de variables con la contraseña FUERA del
repositorio (variable BTS_DOCKER_ENV o, por defecto, E:\BTS_Grupo3_DE\secretos\docker.env).
Ejemplos:  powershell -File herramientas\compose.ps1 up -d
           powershell -File herramientas\compose.ps1 ps
           powershell -File herramientas\compose.ps1 stop | start | restart | logs --tail 50
Se rechaza `down -v` / `--volumes` (borraría el volumen con los datos del proyecto).
#>
$envFile = if ($env:BTS_DOCKER_ENV) { $env:BTS_DOCKER_ENV } else { 'E:\BTS_Grupo3_DE\secretos\docker.env' }
if (-not (Test-Path $envFile)) { throw "No existe el archivo de variables $envFile (copiar docker/.env.example y completar)" }
if ($args -contains '-v' -or $args -contains '--volumes') { throw 'Prohibido: down -v borraría el volumen bts_pgdata con los datos del proyecto.' }
$compose = Join-Path $PSScriptRoot '..\docker\docker-compose.yml'
docker compose --env-file $envFile -f $compose @args
exit $LASTEXITCODE
