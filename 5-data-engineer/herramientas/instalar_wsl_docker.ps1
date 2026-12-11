<#
Instalación de WSL2 y Docker Desktop para el proyecto BTS (Grupo 3). EJECUTAR EN POWERSHELL COMO ADMINISTRADOR.

  Fase 1:  powershell -ExecutionPolicy Bypass -File herramientas\instalar_wsl_docker.ps1 -Fase wsl
           -> instala la plataforma WSL SIN distribución Linux; Windows pedirá REINICIAR (hágalo usted).
  Fase 2:  (después del reinicio, de nuevo como administrador)
           powershell -ExecutionPolicy Bypass -File herramientas\instalar_wsl_docker.ps1 -Fase docker
           -> actualiza WSL e instala Docker Desktop (oficial, firmado) con programa en E:\Programs\Docker y
              datos (imágenes, contenedores, volúmenes) en E:\DockerData. Puede requerir cerrar sesión.

No toca el servicio PostgreSQL nativo, no reinicia Windows automáticamente y registra todo en
E:\Programs\_instaladores\logs\.
#>
param([Parameter(Mandatory)][ValidateSet('wsl', 'docker')][string]$Fase)
$ErrorActionPreference = 'Stop'
$logDir = 'E:\Programs\_instaladores\logs'
New-Item -ItemType Directory -Force $logDir | Out-Null
$log = Join-Path $logDir ("instalacion_{0}_{1:yyyyMMdd_HHmmss}.log" -f $Fase, (Get-Date))
Start-Transcript -Path $log | Out-Null

$admin = ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
if (-not $admin) { Stop-Transcript | Out-Null; throw 'Debe ejecutarse en PowerShell COMO ADMINISTRADOR.' }

"PostgreSQL nativo antes: $((Get-Service postgresql-x64-17).Status)"
Get-PSDrive C, E | Format-Table Name, @{n = 'LibreGB'; e = { [math]::Round($_.Free / 1GB, 1) } }

if ($Fase -eq 'wsl') {
  # Mecanismo oficial: habilita "Plataforma de máquina virtual" + WSL sin instalar Ubuntu u otra distribución.
  wsl.exe --install --no-distribution
  "Código de salida: $LASTEXITCODE"
  ''
  'SIGUIENTE PASO: reinicie Windows usted mismo cuando le convenga. Después ejecute la fase docker como administrador.'
}
else {
  # 1) WSL actualizado (Docker exige WSL >= 2.1.5)
  wsl.exe --update
  wsl.exe --version
  # 2) Docker Desktop: instalador oficial firmado, ya descargado en E:\Programs\_instaladores
  $inst = 'E:\Programs\_instaladores\Docker Desktop Installer.exe'
  $firma = Get-AuthenticodeSignature $inst
  if ($firma.Status -ne 'Valid' -or $firma.SignerCertificate.Subject -notmatch 'CN=Docker Inc') { throw "Firma del instalador no válida: $($firma.Status)" }
  New-Item -ItemType Directory -Force 'E:\Programs\Docker', 'E:\DockerData' | Out-Null
  $args_ = @('install', '--quiet', '--accept-license', '--backend=wsl-2', '--no-windows-containers',
             '--installation-dir=E:\Programs\Docker', '--wsl-default-data-root=E:\DockerData')
  "Ejecutando: `"$inst`" $($args_ -join ' ')"
  $p = Start-Process -FilePath $inst -ArgumentList $args_ -Wait -PassThru
  "Código de salida del instalador: $($p.ExitCode)"
  # Acceso del usuario al motor sin elevar (grupo creado por el instalador)
  try { net localgroup docker-users "$env:USERDOMAIN\$env:USERNAME" /add } catch { 'Aviso: ' + $_ }
  ''
  'SIGUIENTE PASO: cierre sesión y vuelva a entrar (o reinicie) si el instalador lo indica; luego abra Docker Desktop una vez.'
}
"PostgreSQL nativo después: $((Get-Service postgresql-x64-17).Status)"
Stop-Transcript | Out-Null
