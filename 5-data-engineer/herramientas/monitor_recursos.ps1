<#
Monitor de recursos durante las cargas: cada N segundos registra memoria de los procesos postgres (instancia del
proyecto) y python, espacio libre en C:, D:, E:, y el tamaño del WAL y de los temporales del clúster local.
Uso: powershell -File herramientas\monitor_recursos.ps1 -Salida resultados\logs\recursos.csv -Segundos 30 -Horas 6
#>
param([string]$Salida = 'resultados\logs\recursos.csv', [int]$Segundos = 30, [double]$Horas = 6)
$datos = 'E:\BTS_Grupo3_DE\pg_local_5433\data'
$fin = (Get-Date).AddHours($Horas)
if (-not (Test-Path $Salida)) {
  'utc,pg_proyecto_mb,pg_procesos,python_mb,python_procesos,c_libre_gb,d_libre_gb,e_libre_gb,wal_mb,pgsql_tmp_mb,base_datos_mb' | Out-File -FilePath $Salida -Encoding ascii
}
while ((Get-Date) -lt $fin) {
  try {
    # Solo procesos postgres cuyo ejecutable es el de la instalación y que pertenecen a la instancia local (puerto 5433):
    # el postmaster del proyecto se identifica por postmaster.pid; sus hijos por ParentProcessId.
    $pidMaster = [int]((Get-Content "$datos\postmaster.pid" -TotalCount 1))
    $todos = Get-CimInstance Win32_Process -Filter "Name='postgres.exe'"
    $hijos = $todos | Where-Object { $_.ProcessId -eq $pidMaster -or $_.ParentProcessId -eq $pidMaster }
    $pgMb = [math]::Round((($hijos | ForEach-Object { (Get-Process -Id $_.ProcessId -ErrorAction SilentlyContinue).WorkingSet64 }) | Measure-Object -Sum).Sum / 1MB, 0)
    $py = Get-Process python -ErrorAction SilentlyContinue
    $pyMb = [math]::Round((($py | Measure-Object WorkingSet64 -Sum).Sum) / 1MB, 0)
    $c = [math]::Round((Get-PSDrive C).Free / 1GB, 2); $d = [math]::Round((Get-PSDrive D).Free / 1GB, 2); $e = [math]::Round((Get-PSDrive E).Free / 1GB, 2)
    $wal = [math]::Round(((Get-ChildItem "$datos\pg_wal" -File -ErrorAction SilentlyContinue | Measure-Object Length -Sum).Sum) / 1MB, 0)
    $tmp = [math]::Round(((Get-ChildItem "$datos\base\pgsql_tmp" -File -Recurse -ErrorAction SilentlyContinue | Measure-Object Length -Sum).Sum) / 1MB, 0)
    $bd = [math]::Round(((Get-ChildItem "$datos\base" -File -Recurse -ErrorAction SilentlyContinue | Measure-Object Length -Sum).Sum) / 1MB, 0)
    "$((Get-Date).ToUniversalTime().ToString('s')),$pgMb,$($hijos.Count),$pyMb,$($py.Count),$c,$d,$e,$wal,$tmp,$bd" | Out-File -FilePath $Salida -Append -Encoding ascii
  } catch { "$((Get-Date).ToUniversalTime().ToString('s')),ERROR $($_.Exception.Message -replace ',',';')" | Out-File -FilePath $Salida -Append -Encoding ascii }
  Start-Sleep -Seconds $Segundos
}
