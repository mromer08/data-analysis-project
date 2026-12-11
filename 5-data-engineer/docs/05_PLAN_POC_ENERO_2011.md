# Prueba de concepto: enero de 2011 (periodo 201101)

## Qué ya se ejecutó (sin base de datos)
| Paso | Resultado medido | Evidencia |
|---|---|---|
| Manifiesto SHA-256 | `d4b1e9d2…011b`, 221.895.487 bytes, 494.400 registros (= inventario DA F001) | `manifiestos/manifiesto_raw_132.csv` |
| RAW → staging en archivo | leídos 494.400 = staging 494.400 + rechazados 0; 73–75 s; memoria pico del proceso ≈ 378 MB | `resultados/evidencias/ensayo_201101_corrida1.txt`, `…corrida3.txt` |
| Calidad | Q01–Q15: paridad 15/15 con el DA. C03 = 391, C04 = 135, C05 = 481, C11 = 1 (coinciden con la fase 1) | `resultados/evidencias/paridad_Q01_Q15_201101_vs_DA_F001.csv` |
| Idempotencia (archivos) | 2.ª corrida: `omitido_idempotente`. Tras cambiar el código: reproceso automático | `ensayo_201101_corrida2.txt`, `…corrida3.txt` |
| Espacio | staging gz = 55,4 MB (25 % del CSV) | `resultados/staging/periodo=201101/` |

## Qué falta (requiere Docker y PostgreSQL; instalación en `08_INSTALACION_WSL2_DOCKER.md`)
### Flujo (PowerShell normal, tras el paso 6 de la instalación)
```powershell
cd D:\Downloads\BTS_Vuelos_2011_2021\data_engineer\fase2a_data_engineering
python -I ejecutar.py estado                              # 201101 con _EXITO y conciliación
python -I ejecutar.py cargar    --periodos 201101         # una transacción: procedencia, ejecución, staging, hallazgos, reglas, resumen, historial
python -I ejecutar.py verificar --periodos 201101         # A1–A7: código de salida 0 = superada
python -I ejecutar.py cargar    --periodos 201101         # recarga (idempotencia)
python -I ejecutar.py verificar --periodos 201101         # debe seguir superándose
& "C:\Program Files\PostgreSQL\17\bin\psql.exe" -h 127.0.0.1 -p 5433 -d bts_vuelos -U bts_etl -c "SELECT periodo, filas_esperadas, filas_cargadas, hallazgos_cargados, cargado_utc FROM control.carga_periodo ORDER BY id; SELECT pg_size_pretty(pg_total_relation_size('staging.vuelos_p201101'));"
```
La conexión (127.0.0.1:5433, `bts_vuelos`, `bts_etl`) sale de `config/pipeline.toml [postgres]` y la contraseña de `pgpass.conf`. No hace falta definir PGPORT: el cargador lo ignora a propósito.

### Entradas y salidas
- **Entrada:** `resultados/staging/periodo=201101/` (`staging_*.csv.gz`, `hallazgos_*.csv.gz`, `reglas_*.csv`, `calidad_*.json`, `_EXITO.json`), el manifiesto y la bitácora `resultados/control/ejecuciones.jsonl`.
- **Paquete ya generado sin conectarse** (`cargar --solo-preparar`): `_carga/{archivo_fuente,ejecucion,hallazgos,reglas,resumen}.csv` + `carga_201101.sql`.
- **Salidas en la base:** `control.archivo_fuente`, `control.ejecucion`, `staging.vuelos_p201101`, `calidad.hallazgo_p201101`, `calidad.resultado_regla`, `calidad.resumen_periodo`, `control.carga_periodo`.

### Conteos esperados
- 494.400 filas en total: regular 474.302, cancelado 19.134, desviado 964, cancelado_y_desviado 0.
- 31 fechas (2011-01-01 a 2011-01-31); 0 duplicados exactos; 0 grupos de clave repetida.

### Pruebas y criterios de aceptación
| # | Prueba | Criterio |
|---|---|---|
| A1 | Conciliación | `count(*)` = 494.400 = `_EXITO.conciliacion.staging` |
| A2 | Linaje | ordinales 1..494.400 sin huecos; `huella_fila` de 32 bytes en todas las filas |
| A3 | Trazabilidad | 3 filas al azar: `huella_fila` = SHA-256 recalculado desde el CSV original por ordinal |
| A4 | Tipificación sin pérdida | los conteos por `cancelled`, `diverted` y `cancellation_code` coinciden con `calidad_201101.json` |
| A5 | Idempotencia | tras recargar: sigue habiendo 494.400 filas y `control.carga_periodo` tiene 2 entradas |
| A6 | Atomicidad | carga interrumpida a propósito (detener psql) → la partición queda con 0 filas nuevas o con las anteriores; nunca a medias |
| A7 | Calidad cargada | `calidad.resultado_regla` igual a `reglas_201101.csv` (implementar la carga en la PoC) |
| A8 | Rendimiento | registrar el tiempo de COPY y `pg_total_relation_size('staging.vuelos_p201101')` → recalcular la estimación para 132 meses |
| A9 | Aislamiento | el servicio nativo `postgresql-x64-17` sigue *Running* en 5432 sin cambios |

### Estimación de recursos para 132 meses (a validar con A8)
| Recurso | Estimación | Base |
|---|---|---|
| Python RAW → staging | ≈ 2,8 h secuencial (74 s × 135,6 meses equivalentes por tamaño); ≈ 1 h ejecutando varios procesos por periodos | ene-2011 medido |
| Staging en archivos | ≈ 7 GB (gz) en D: | 25 % del RAW |
| Staging en PostgreSQL | ≈ 24 GB de tabla + 1,7 GB de PK (≈ 374 bytes/fila estimados por tipo) | cálculo sobre las 494.400 filas reales |
| Disco Docker en D: | reservar 60–80 GB (staging + WAL + capas futuras) | — |
