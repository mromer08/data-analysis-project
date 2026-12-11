# Arquitectura técnica por capas

```
 RAW (inmutable)          EXTRACCIÓN + VALIDACIÓN            STAGING                  CURADO        DIMENSIONAL      PUBLICACIÓN
 132 CSV + 132 ZIP  ──▶  inventario SHA-256 (manifiesto) ──▶ archivos por mes     ──▶ reglas de  ──▶ modelo del  ──▶ vistas/extractos
 readme.html BTS         lectura secuencial por lotes        staging_AAAAMM.csv.gz    negocio       BI Analyst      BI / Data Analysts
                         cabecera + nº campos (Q01)          + PostgreSQL            APROBADAS     (estrella)
                         calidad Q01–Q15 + C01–C12           staging.vuelos         [pendiente]   [pendiente]     [pendiente]
                         control: ejecución, eventos,        (partición mensual)
                         idempotencia, conciliación
 [implementado]          [implementado y probado]            [archivos: probado;
                                                              PostgreSQL: preparado]
```

## Decisiones
| # | Decisión | Por qué | Alternativas descartadas |
|---|---|---|---|
| D1 | RAW de solo lectura; ningún módulo escribe en `Descomprimidos/` | Trazabilidad y reproducibilidad; el DA aplica el mismo principio | Limpiar "en sitio" (irreversible) |
| D2 | Unidad de proceso = **archivo mensual** | Memoria acotada (≈ 380 MB medidos), reprocesar un mes no toca los demás y los fallos quedan aislados | Concatenar 132 archivos (CSV de 28 GB): sin recuperación parcial y riesgo de memoria |
| D3 | Python **stdlib** (csv, gzip, hashlib, tomllib) | Funciona hoy sin instalar nada; es el mismo stack del DA | pandas/DuckDB/Parquet: no instalados y no necesarios para llegar a staging |
| D4 | Identificador de archivo = `periodo` AAAAMM; de registro = `(periodo, ordinal)` | Estables aunque se agreguen archivos; compatibles con `Fxxx:n` del DA | Alias por orden (`F001`) |
| D5 | Staging = **109 columnas originales tipificadas sin pérdida** + `huella_fila` + `col_110` | La selección de columnas no está aprobada: no se descarta nada | Seleccionar columnas ya (decisión pendiente del DA/BI) |
| D6 | Valor no representable → **rechazo técnico registrado**, no se corrige | Ni se pierde información ni se aplica una regla de negocio; conciliación leídos = staging + rechazados | Convertir a NULL en silencio |
| D7 | Calidad = detectar y registrar (hallazgo fila a fila con referencia) | Las reglas de depuración están pendientes (DA §3) | Excluir o recortar extremos |
| D8 | Idempotencia por clave = SHA(fuente) + versión de reglas + SHA(código) + versión de configuración | Un cambio en cualquiera de ellos fuerza el reproceso; sin cambios, se omite | Marca de "procesado" sin versión |
| D9 | Publicación atómica (directorio temporal → `os.replace`) + limpieza de temporales | Una corrida interrumpida nunca deja resultados a medias visibles | Escribir directamente en el destino |
| D10 | PostgreSQL en Docker con `staging.vuelos` **particionada por LIST (periodo)** | Recargar un mes = `TRUNCATE` de su partición (idempotente y barato). Responde a la indicación de "tablas particionadas" (Clase 8 ~2:56:30) | Una tabla sin particiones: recargar exigiría `DELETE` masivo |
| D11 | Carga con `\copy` desde el cliente (`psql -1`) | Rápida, transaccional, sin montar carpetas ni librerías Python | `INSERT` fila a fila; `COPY` de servidor |
| D12 | Esquemas `control`, `calidad`, `staging` separados de `curado`, `dw`, `publica` (vacíos) | No mezclar lo técnico con el modelo dimensional del BI Analyst | Crear ya `fact_flights` (pendiente de aprobación) |

## Sobre el particionamiento futuro
- **Staging:** una partición por mes (132), alineada con la unidad de proceso.
- **Hechos del modelo dimensional:** se propone particionar por año o por rango de fecha, a decidir con el BI Analyst cuando exista `fact_flights`.

## Flujo de un periodo (implementado en `pipeline.procesar_periodo`)
1. SHA-256 de la fuente → clave de idempotencia → si existe `_EXITO.json` con la misma clave y artefactos intactos: **omitir**.
2. Leer la fila (ordinal n). Si el número de campos ≠ 110 → Q01 + rechazo.
3. Huella SHA-256 de la fila → controles por celda y por registro → contexto técnico.
4. Normalizar sin pérdida → escribir en staging (o rechazo técnico).
5. Por lote: ausencias por contexto y columna.
6. Verificar que la fuente no cambió (tamaño y mtime) y que se cumple **leídos = staging + rechazados**.
7. Escribir reglas, calidad y `_EXITO.json` (con las huellas de los artefactos) → publicar de forma atómica → evento `exitoso` en la bitácora.
