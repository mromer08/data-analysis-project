# Idempotencia y control de dependencias entre capas (versión 3.1)

## 1. Problema detectado en la revisión
En v3.0 una capa se consideraba «hecha» si existía una ejecución anterior (`control.v_transformacion_vigente`). Un Parquet se consideraba vigente si existía, tenía las mismas filas y el mismo SHA-256 que al exportarlo. Ambos criterios fallan si cambian **valores** sin cambiar la cantidad de filas, por ejemplo una regla, la identidad, una referencia o una dimensión: la capa posterior quedaría desactualizada sin aviso.

## 2. Mecanismo: huellas de dependencias (`src/bts_etl/dependencias.py`)
Cada materialización registra en `control.transformacion_periodo.huella_dependencias`, o en el manifiesto de la exportación, el **SHA-256 de todo aquello de lo que depende**. Es **vigente solo si esa huella coincide con la recalculada hoy**.

| Capa | Huella = SHA-256 de | Granularidad |
|---|---|---|
| Staging (archivos) | SHA del CSV + versión de reglas QC + SHA del código de staging + versión de configuración (clave de idempotencia) | periodo |
| Staging (BD) | clave de idempotencia de la carga vigente (`control.carga_periodo`) | periodo |
| Referencias | SHA de los 20 catálogos + contenido de `ref.calendario_dia`, `ref.aeropuerto_zona` y `ref.motivo_exclusion` | global |
| Identidad | contenido de `curado.identidad_fila` **de ese periodo** | periodo |
| Curado(p) | staging(p) + identidad(p) + referencias + reglas RD + `VERSION_LOGICA` de `20_curado_periodo.sql` y de `07_curado.sql` | periodo |
| Dimensiones | contenido de las 9 dimensiones | global |
| Hechos(p) | huella vigente de curado(p) + dimensiones + `VERSION_LOGICA` de `40_hechos_periodo.sql` | periodo |
| Agregados | huellas de los hechos de todos los periodos + dimensiones + `VERSION_LOGICA` de `50_agregados.sql` | global |
| Parquet descriptivo/predictivo (p) | huella de curado(p) + definición de la vista (`pg_get_viewdef`) + versión del esquema de exportación | periodo |
| Exportación BI | huella de agregados + dimensiones + definiciones de las vistas exportadas + versión del esquema | global |

`VERSION_LOGICA` es una línea de cabecera de cada plantilla SQL. Se sube **solo** cuando cambia la semántica del resultado (no por comentarios, candados ni optimizaciones). Una prueba unitaria exige que exista.

### Cascada de invalidación (verificada con pruebas de regresión)
- **RAW modificado.** La clave del staging cambia y `staging` lo reprocesa. Además, `cargar-todo` se niega a cargar un staging cuyo CSV cambió de tamaño (`raw_modificado`).
- **Staging recargado.** Solo curado(p) deja de estar vigente; después hechos(p), y luego los agregados y las exportaciones de ese periodo.
- **Reglas o plantilla.** Cambiar la versión de reglas o la `VERSION_LOGICA` invalida todos los periodos de esa capa.
- **Identidad.** Solo se invalidan los periodos cuyas filas de identidad cambiaron.
- **Referencias.** Se invalida todo el curado (calendario, zonas y motivos afectan a todos los periodos).
- **Dimensiones.** Se invalidan todos los hechos; el curado no, porque no depende de `dw`.
- **Hechos.** Los agregados no se pueden construir hasta que **todos** los periodos con staging tengan hechos vigentes (`EjecucionIncompleta`).
- **Agregados.** La exportación BI se niega a ejecutarse si los agregados no están vigentes; un BI anterior deja de estar vigente.

## 3. Ejecuciones completas y recuperación
- Un periodo solicitado **sin insumo vigente** (sin staging, staging con RAW modificado, curado no vigente) se informa como `insumo_faltante` y el comando termina con código ≠ 0. Nunca se omite en silencio.
- Cada periodo es una transacción: se construye en una tabla nueva y la publicación (detach/attach) se serializa con un candado consultivo. Una interrupción deja la partición anterior intacta.
- Al relanzar sin `--forzar` se procesan **solo** los periodos no vigentes. `estado-capas` muestra la vigencia por capa.

## 4. Sellado de materializaciones anteriores a v3.1
Para no repetir 30 minutos de curado, `ejecutar.py sellar --capa curado` registra la huella vigente de una partición existente **solo si** se cumplen tres condiciones:
1. la partición se construyó después de su carga de staging y después de la última identidad, referencias y zonas;
2. las versiones lógicas son las compatibles;
3. su contenido real coincide con lo registrado (filas, B, R, S y causas evaluables).

El sello es un registro nuevo con `detalle.sellado = true`; el original se conserva.

En las exportaciones, `ejecutar_exportar.py <consumidor> --verificar-sellar` compara 9 métricas de contenido por periodo, calculadas con DuckDB sobre el Parquet y con PostgreSQL sobre la vista vigente. Solo si coinciden todas y el SHA-256 del archivo es el del manifiesto, registra la huella. En caso contrario el archivo se regenera.

## 5. Comandos
```bat
python -I -B ejecutar.py estado-capas                 :: vigencia por capa
python -I -B ejecutar.py curar --todos                :: procesa solo lo no vigente
python -I -B ejecutar.py hechos --todos
python -I -B ejecutar.py agregados                    :: falla si algún periodo no tiene hechos vigentes
.venv\Scripts\python -I -B ejecutar_exportar.py descriptivo|predictivo|bi
```
