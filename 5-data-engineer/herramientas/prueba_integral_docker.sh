#!/usr/bin/env bash
# Prueba integral del ETL contra PostgreSQL en Docker: CSV de enero de 2011 -> staging -> COPY -> curado -> dimensiones
# -> hechos -> agregados -> controles globales -> exportaciones, y después idempotencia (repetición sin cambios).
# AISLADA: base `bts_poc_docker` en el contenedor y carpetas en D:\BTS_PoC_Docker (no toca bts_vuelos ni las salidas).
# Uso: bash herramientas/prueba_integral_docker.sh [puerto]        (5433 tras la migración; 5434 durante ella)
set -u
cd "$(dirname "$0")/.."
PUERTO=${1:-5433}
RAIZ=/d/BTS_PoC_Docker
export BTS_PG_BASE=bts_poc_docker BTS_PG_PUERTO=$PUERTO
export BTS_SALIDAS="$(cygpath -m "$RAIZ")/resultados" BTS_SALIDAS_EXPORT="$(cygpath -m "$RAIZ")/salidas"
LOG="resultados/logs/prueba_integral_docker_$(date -u +%Y%m%dT%H%M%SZ)"; mkdir -p "$LOG" "$RAIZ"
PY=python; PYV=./.venv/Scripts/python.exe
paso() {
  local n=$1; shift; local t0=$(date +%s)
  if "$@" > "$LOG/$n.log" 2>&1; then echo "OK    $n $(( $(date +%s)-t0 )) s" | tee -a "$LOG/resumen.txt"
  else echo "FALLO $n $(( $(date +%s)-t0 )) s" | tee -a "$LOG/resumen.txt"; return 1; fi
}
echo "Prueba integral en Docker, puerto $PUERTO, base $BTS_PG_BASE ($(date -u +%FT%TZ))" | tee "$LOG/resumen.txt"
# Base aislada nueva (se recrea en cada corrida; solo esta base de pruebas)
docker exec bts_postgres psql -U bts_etl -d postgres -v ON_ERROR_STOP=1 -c "DROP DATABASE IF EXISTS bts_poc_docker" -c "CREATE DATABASE bts_poc_docker" > "$LOG/00_base.log" 2>&1 || exit 1
rm -rf "$RAIZ/resultados" "$RAIZ/salidas"
set -e
paso 01_staging_desde_csv   $PY -I -B ejecutar.py staging --periodos 201101
paso 02_bd_inicializar      $PY -I -B ejecutar.py bd-inicializar --marcar-instancia-docker
paso 03_referencias         $PY -I -B ejecutar.py referencias
paso 04_cargar_copy         $PY -I -B ejecutar.py cargar-todo --periodos 201101 --procesos 1
paso 05_zonas               $PY -I -B ejecutar.py zonas
paso 06_identidad           $PY -I -B ejecutar.py identidad
paso 07_curar               $PY -I -B ejecutar.py curar --periodos 201101 --procesos 1
paso 08_dimensiones         $PY -I -B ejecutar.py dimensiones
paso 09_hechos              $PY -I -B ejecutar.py hechos --periodos 201101 --procesos 1
paso 10_agregados           $PY -I -B ejecutar.py agregados
paso 11_calidad_global      $PY -I -B ejecutar.py calidad-global
paso 12_export_descriptivo  $PYV -I -B ejecutar_exportar.py descriptivo --periodos 201101
paso 13_export_predictivo   $PYV -I -B ejecutar_exportar.py predictivo --periodos 201101
paso 14_export_bi           $PYV -I -B ejecutar_exportar.py bi
# Idempotencia: repetir todo sin cambios no reprocesa ni agrega filas
paso 21_staging_repetido    $PY -I -B ejecutar.py staging --periodos 201101
paso 22_cargar_repetido     $PY -I -B ejecutar.py cargar-todo --periodos 201101 --procesos 1
paso 23_curar_repetido      $PY -I -B ejecutar.py curar --periodos 201101
paso 24_hechos_repetido     $PY -I -B ejecutar.py hechos --periodos 201101
paso 25_agregados_repetido  $PY -I -B ejecutar.py agregados
paso 26_export_repetido     $PYV -I -B ejecutar_exportar.py predictivo --periodos 201101
paso 27_estado_capas        $PY -I -B ejecutar.py estado-capas
set +e
{
  echo "--- verificaciones"
  grep -ao '"estado": "omitido_idempotente"' "$LOG/21_staging_repetido.log" | head -1
  grep -ao '"pendientes": [0-9]*' "$LOG/22_cargar_repetido.log" | head -1
  grep -ao '"omitidos_vigentes": [0-9]*' "$LOG/23_curar_repetido.log" "$LOG/24_hechos_repetido.log"
  grep -ao '"estado": "omitido_vigente"' "$LOG/25_agregados_repetido.log" | head -1
  grep -ao '"vigentes": [0-9]*' "$LOG/26_export_repetido.log" | head -1
  grep -aoE "CG[0-9]+ (ok|informativo|INCUMPLE)" "$LOG/11_calidad_global.log" | tr '\n' ' '; echo
  $PY -I -B herramientas/consulta.py "SELECT 'instancia=' || string_agg(id, ','), (SELECT 'staging=' || count(*) FROM staging.vuelos),
     (SELECT 'curado=' || count(*) || ' B=' || count(*) FILTER (WHERE elegible_b) || ' R=' || count(*) FILTER (WHERE elegible_r) FROM curado.vuelo),
     (SELECT 'hechos=' || count(*) FROM dw.fact_vuelos), (SELECT 'k03=' || round(k03_puntualidad_llegada_pct, 4) FROM publica.v_kpi_global),
     (SELECT 'servidor=' || split_part(version(), ' on ', 2)) FROM control.instancia"
} | tee -a "$LOG/resumen.txt"
echo "Evidencia: $LOG"
