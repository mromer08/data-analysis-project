# Estrategia de carga (COPY)

**Estado:** diseñada e implementada en `src/bts_etl/cargador_pg.py`; **no ejecutada** (requiere PostgreSQL en Docker).

1. Python genera `resultados/staging/periodo=AAAAMM/staging_AAAAMM.csv.gz` con valores ya tipificados sin pérdida.
2. `python -I -m bts_etl.cli cargar --periodos AAAAMM` escribe `_carga_AAAAMM.sql` y ejecuta `psql -1` (una sola transacción):
   - `CREATE TABLE IF NOT EXISTS staging.vuelos_pAAAAMM PARTITION OF staging.vuelos FOR VALUES IN (AAAAMM)`
   - `TRUNCATE staging.vuelos_pAAAAMM` → recargar el mes **reemplaza** sus filas (idempotencia)
   - `\copy staging.vuelos (...) FROM pstdin WITH (FORMAT csv, HEADER true)`: Python descomprime y envía el CSV por la entrada estándar de psql (no hace falta montar carpetas en el contenedor)
   - inserta la carga en `control.carga_periodo` y **aborta** (ROLLBACK) si `filas_cargadas <> filas_esperadas`
3. `sql/verificacion/01_verificar_carga_periodo.sql` comprueba la conciliación, el linaje, la cobertura, los duplicados y las colisiones.

Por qué `COPY` y no `INSERT`: COPY carga por flujo en una sola instrucción, decenas de veces más rápido que 66,8 M de `INSERT` individuales. El PDF acepta ambos («Archivo con carga de datos (INSERT o COPY)»).
Por qué `\copy` (cliente) y no `COPY ... FROM '/ruta'` (servidor): no exige que los archivos estén dentro del contenedor ni privilegios de superusuario sobre el sistema de archivos del servidor.

**Pendiente:** cargar `hallazgos_*.csv.gz` y `reglas_*.csv` en `calidad.*` con el mismo patrón (se implementará en la PoC, cuando haya base de datos).
