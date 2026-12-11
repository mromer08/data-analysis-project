#!/usr/bin/env bash
# Cadena completa en PostgreSQL con medición de tiempos (se detiene ante el primer fallo).
# Uso: bash herramientas/ejecutar_cadena.sh [paso_inicial]   (reanuda desde ese paso; p. ej. dimensiones)
set -u
DESDE=${1:-cargar}
ACTIVO=0
cd "$(dirname "$0")/.."
LOG=resultados/logs/cadena_$(date -u +%Y%m%dT%H%M%SZ)
mkdir -p "$LOG"
paso() {
  local nombre=$1; shift
  [ "$nombre" = "$DESDE" ] && ACTIVO=1
  [ $ACTIVO -eq 1 ] || { echo "omitido $nombre (reanudación desde $DESDE)" >> "$LOG/tiempos.txt"; return 0; }
  local t0=$(date +%s)
  echo "$(date -u +%FT%TZ) INICIO $nombre" | tee -a "$LOG/tiempos.txt"
  if python -I -B ejecutar.py "$@" > "$LOG/$nombre.log" 2>&1; then
    echo "$(date -u +%FT%TZ) FIN $nombre $(( $(date +%s) - t0 )) s" | tee -a "$LOG/tiempos.txt"
  else
    echo "$(date -u +%FT%TZ) FALLO $nombre $(( $(date +%s) - t0 )) s" | tee -a "$LOG/tiempos.txt"; exit 1
  fi
}
paso cargar cargar-todo --todos --procesos 3
paso zonas zonas
paso identidad identidad
paso curar curar --todos --procesos 5
paso dimensiones dimensiones
paso hechos hechos --todos --procesos 4
paso agregados agregados
paso calidad_global calidad-global
echo "CADENA_COMPLETA $LOG"
