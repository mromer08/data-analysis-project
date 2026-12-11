# Guía de estudio y defensa individual — Data Engineer (Grupo 3)

Basada en el código real de `data_engineering/` y en los resultados medidos (`docs/17_RESULTADOS_Y_RENDIMIENTO.md`). Para cada tema: qué hace, cómo funciona, por qué así, qué alternativas existían y dónde está en el código.

## 1. Mapa mental en una página
- **RAW inmutable** (132 CSV, SHA-256) → **staging** sin pérdida (109 campos + linaje) → **curado** (reglas del Data Administrator v1.1) → **modelo dimensional** (diseño del BI) → **agregados y KPIs** → **salidas** (vistas, Parquet, CSV).
- Una sola base PostgreSQL con un esquema por capa: `control`, `calidad`, `staging`, `ref`, `curado`, `dw`, `publica`, `clima`.
- Tres garantías transversales:
  - **trazabilidad**: `vuelo_id` → archivo y línea;
  - **idempotencia**: claves de idempotencia y sustitución atómica de particiones;
  - **conciliación**: filas iguales en cada capa; KPIs del detalle iguales a los de los agregados.

## 2. Preguntas probables y respuestas

### Arquitectura y CRISP-DM
**¿Qué hace un Data Engineer en este proyecto y en qué fase de CRISP-DM?**
Principalmente en *Data Preparation*, con aportes a *Data Understanding* (perfil y controles de 132 meses), *Modeling* (modelo dimensional físico, dataset predictivo), *Evaluation* (controles globales, conciliación) y *Deployment* (Docker, vistas, exportaciones). No hago el EDA, el modelo predictivo ni el dashboard: los habilito con una base común, limpia y trazable.

**¿Por qué ELT dentro de PostgreSQL y no todo en Python?**
Python solo lee los CSV y los deja sin pérdida en staging (validación por lotes, memoria acotada: ≈ 470 MB por proceso). Las reglas de negocio están en SQL versionado (`sql/transformacion/*.sql`) porque son conjuntistas, auditables y se prueban contra PostgreSQL real. El ingeniero distinguió ETL y ELT en la Clase 9: aquí se usan ambos, ETL hasta staging y ELT de staging en adelante.

**¿Por qué no tres pipelines (descriptivo, predictivo, BI)?**
Duplicaría reglas y daría conteos distintos. Hay una capa curada común; los consumidores reciben proyecciones (vistas) de la misma versión de datos y reglas.

### Extracción, staging, trazabilidad
**¿Cómo garantizas que no modificas los originales?**
Solo se leen. Se calcula su SHA-256, que se contrasta con el manifiesto y con el inventario del Data Administrator, y se verifica que tamaño y fecha de modificación no cambien durante la lectura (`pipeline.py`). El staging se escribe en otra carpeta.

**¿Qué es `registro_ordinal` y por qué importa?**
Es la posición real del registro en el CSV tras la cabecera, incluso si hay rechazos intermedios. Junto con el periodo (archivo) forma la identidad técnica: `vuelo_id = periodo × 10⁷ + ordinal`. Es estable, reproducible y reversible (puedo abrir el CSV y encontrar la línea).

**¿Qué pasa con una fila mal formada?**
Va a `rechazos_AAAAMM.csv` con su motivo y la fila original (RD11). Se concilia `leídos = staging + rechazados`. En los 132 meses hubo 0 rechazos.

**¿Qué es la `huella_fila`?**
El SHA-256 del contenido interpretado de los 110 campos, con la misma función canónica que el Data Administrator. Detecta copias exactas incluso entre archivos distintos.

### Calidad y reglas RD01–RD14
**¿Diferencia entre Q01–Q15, C01–C12 y CG01–CG20?**
Q01–Q15 son los controles del Data Administrator y C01–C12 los complementarios de DE; ambos se calculan por archivo en el staging. CG01–CG20 son controles globales sobre las capas en la base: conservación, poblaciones, identidad, causas, cardinalidad, KPIs, calendario y zonas. Cada uno tiene clase (error, advertencia o informativo); un error aborta la publicación.

**¿Eliminas duplicados?**
No elimino filas, porque el ingeniero pidió gestionar y no eliminar (Clase 5). Distingo:
1. **copia exacta**: misma huella; se cuenta un representante determinista (menor periodo y ordinal) y las demás quedan fuera de B con un motivo;
2. **clave repetida con contenido distinto**: 4 grupos y 8 filas, todas fuera de B/R hasta que se concilie la identidad (RD04);
3. **identidad incompleta**: 1 fila sin `CRSDepTime`, fuera de B/R (RD09). La hora programada no se reconstruye a partir de la real.

**¿Qué haces con valores negativos?**
- Las demoras negativas son anticipaciones válidas (RD03).
- Las duraciones negativas (17 casos) conservan el original, pero su valor analítico (`*_an`) es NULL y no entran en cálculos (RD06).
- Una `CRSElapsedTime` negativa no saca de R una llegada coherente.
- Una duración de cero se marca aparte.

**¿Y los nulos?**
Se interpretan por contexto (RD02). Un vacío pasa a NULL tipificado, nunca a cero. En cancelados es normal que falte la llegada; en un regular sin llegada, la fila sigue en B pero queda fuera de R (`sin_dato_llegada`).

### Poblaciones y KPIs
**Define B y R.**
- **B**: dentro del periodo, fecha y calendario válidos, clave completa y válida, identidad conciliada, estados 0/1 distintos de 1/1 y un representante por copia exacta.
- **R**: B con `Cancelled=0` y `Diverted=0`, y la terna de llegada presente y coherente (`ArrDelayMinutes = max(ArrDelay, 0)`, `ArrDel15 = (ArrDelay ≥ 15)`).
- Las etiquetas de BTS no se recalculan: se verifican.

**¿Cómo cuentas exclusiones si un vuelo tiene varios motivos?**
`motivos_exclusion` es un arreglo con todos los motivos. Los conteos por motivo se superponen (CG03 publica conteos por motivo y por combinación) y la conciliación se hace por fila: N − |B| = filas con algún motivo de B.

**¿Cómo validas los KPIs?**
- Las tasas son cociente de sumas, con NULL si el denominador es cero; nunca se promedian porcentajes.
- K11 (mediana) se recalcula sobre el detalle de cada nivel publicado; nunca se deriva de agregados.
- CG16 exige que K01–K22 calculados desde `fact_vuelos` sean **idénticos** a los calculados desde `agg_ruta_mensual`.

**¿Qué es S y por qué no cambia B/R?**
Es la población de salida que propuso el BI para K12–K13. Se materializa como `elegible_s`, con el sufijo `_propuesto` en las vistas, y es un subconjunto de B. No altera B/R ni K01–K11.

**`retraso_total_causas`, ¿por qué es NULL tan a menudo?**
El contrato exige cinco condiciones: R, `ArrDelay ≥ 15`, las cinco causas presentes, finitas y no negativas, y |suma − ArrDelayMinutes| ≤ 0,5. Sin `COALESCE` ni sumas parciales. Si una falla, el resultado es NULL.

### Modelo dimensional
**¿Qué tipo de modelo es?**
Una constelación (Kimball): `fact_vuelos` y `fact_desvio_aterrizaje` comparten dimensiones conformadas, y hay agregados. El grano es la operación reportada: se cargan las 66,79 M filas, también las excluidas, con banderas y motivos para auditar las exclusiones.

**¿Cómo funciona el SCD2 de aerolíneas?**
La clave natural es `DOT_ID + código`, porque los códigos se reutilizan. Cada tramo de L_CARRIER_HISTORY es una versión con vigencia anual. En un año en que dos tramos se superponen se usa una versión «año de transición», porque el catálogo no publica la fecha exacta y no la invento. Una restricción `EXCLUDE USING gist (... daterange &&)` impide solapes: la unión por fecha no puede multiplicar filas.

**¿Y aeropuertos?**
Una fila por `AirportSeqID` (BTS crea un SeqID por versión). El hecho guarda la versión exacta del día del vuelo; los mapas agrupan por `airport_id` estable. Nunca se une por el código IATA, que es reutilizable.

**¿Qué es el miembro -1?**
Un registro «desconocido» en cada dimensión, para que una clave no resuelta no haga perder la fila. Su conteo es el control CG12.

**¿Por qué `fact_vuelos` particionada por rango de `vuelo_id`?**
`vuelo_id` codifica el mes: la partición por rango permite una PK simple y una FK desde `fact_desvio_aterrizaje` sin incluir la columna de partición, que PostgreSQL exige en las claves únicas de tablas particionadas.

### PostgreSQL, COPY, particionamiento, idempotencia
**¿Cómo funciona COPY y por qué es rápido?**
Inserta un flujo CSV en una sola orden, sin el costo por sentencia de INSERT. Con `wal_level=minimal`, si la tabla se creó o truncó en la misma transacción, PostgreSQL no escribe WAL: sincroniza el archivo al confirmar. Medido: ≈ 10 s por mes de ≈ 500.000 filas.

**¿Cómo funciona el particionamiento?**
Es declarativo, como en la Clase 8. `staging.vuelos` y `curado.vuelo` usan LIST por periodo y `fact_vuelos` usa RANGE por `vuelo_id`. Cada mes se construye en una tabla aparte, se le añade un CHECK que implica el límite de la partición (así PostgreSQL no tiene que recorrerla para validar) y se adjunta con `ATTACH PARTITION`.

**¿Qué significa idempotente aquí?**
Repetir un paso no cambia el resultado ni agrega filas:
- **staging**: la clave es SHA(fuente) + versión de reglas + SHA(código) + versión de configuración; si coincide, se omite;
- **carga**: `TRUNCATE` + `COPY` en una transacción;
- **curado y hechos**: la partición nueva sustituye a la anterior en la misma transacción.

Las pruebas de integración lo verifican, al igual que la reanudación tras un fallo, que deja intacta la partición vigente.

**¿Cómo proteges el PostgreSQL nativo?**
1. El puerto 5432 está prohibido y solo se acepta un host local; se comprueba antes de conectar.
2. Se ignoran `PGHOST`/`PGPORT`.
3. Toda sesión de escritura empieza afirmando un marcador de instancia que el nativo no tiene.
4. La instancia local verifica `data_directory` y puerto con su superusuario antes de crear el marcador.
5. El hash del staging se recalcula inmediatamente antes de cada COPY.

**¿Por qué Docker si la carga se hizo en una instancia local?**
Docker es la infraestructura definitiva acordada, por reproducibilidad y aislamiento. Instalar WSL2 y Docker en este equipo requiere administrador y reinicio, todavía no autorizados. Para no bloquear la implementación, levanté un clúster propio con los binarios ya instalados de PostgreSQL 17.4, con la misma configuración (`config/postgres/proyecto.conf`), puerto, base y DDL. La migración consiste en levantar `docker compose` y repetir los comandos: los resultados son deterministas.

### Normalización temporal y calendario
**¿Cómo pasaste horas locales a UTC sin inventar?**
1. Asigno una zona IANA por aeropuerto (estado + offset estándar del catálogo) y verifico el offset.
2. Convierto la salida con la base IANA de PostgreSQL, que conoce el DST histórico; 2400 es el día siguiente.
3. La llegada se acepta solo si `salida UTC + CRSElapsedTime` reproduce el `CRSArrTime` publicado en la zona del destino.

Así la fecha de llegada se deduce con evidencia. Las horas inexistentes y las ambiguas no resueltas quedan NULL con su estado. Los resultados están en CG08.

**¿Festivos nominales u observados?**
Se conservan ambos; el indicador común (`es_dia_festivo`) usa el observado. Juneteenth entra desde 2021 (observado el 18/06) y Año Nuevo 2022 se observó el 31/12/2021. La unión es 1:1 por fecha.

### Clima
**¿Integraste clima?**
- Evalué las fuentes NOAA y elegí Global Hourly (METAR del propio aeropuerto, horario, gratuito).
- Implementé la correspondencia aeropuerto–estación para todos los aeropuertos.
- Ejecuté un piloto real de 10 aeropuertos en enero de 2011, con una vista 1:1 que no altera B/R.
- La cobertura completa (≈ 30 GB) no se hizo porque nadie la pidió. No declaro cumplido lo que no implementé.
- Distingo observación de pronóstico: el pronóstico es lo único legítimo como predictor anterior a la salida.

### Publicación
**¿Cómo consumen los analistas?**
Con vistas SQL y Parquet hive (por año y mes en el descriptivo, por año en el predictivo), legibles con DuckDB sin cargar todo en memoria. El predictivo recibe sus 48 columnas con nombres y tipos BTS, `ArrDel15` original y banderas B/R; las variables de congestión y rotación son su responsabilidad.

**¿Y Looker Studio con un PostgreSQL local?**
Looker Studio corre en la nube y no alcanza una base local sin exponerla a Internet, cosa que no hago sin autorización. Entrego CSV y Parquet de agregados y dimensiones (volumen publicable); el BI decide si los publica en BigQuery u otro destino.

## 3. Cifras que conviene recordar
Las cifras reales están en `docs/17`. Las principales:
- 132 archivos y 66.794.677 registros con 109 campos (+1 columna física vacía);
- 0 rechazos técnicos y 0 copias exactas;
- 4 claves repetidas con contenido distinto (8 filas), 1 clave incompleta y 13 estados 1/1;
- 17 duraciones negativas (8 `CRSElapsedTime` y 9 `DivActualElapsedTime`);
- los conteos de B, R y S, y los KPIs K01–K22 del histórico.

## 4. Limitaciones que debo reconocer
- Docker no se instaló (requiere autorización); la carga se ejecutó en una instancia PostgreSQL local equivalente.
- El clima es un piloto, no la cobertura completa.
- Las vigencias de aerolínea son anuales porque el catálogo solo publica años.
- K12–K22 y S son propuestas del BI pendientes de aceptación.
- La conciliación de identidad de los 4 grupos y de la clave incompleta sigue abierta (P02): hoy quedan excluidos, como fija el contrato.
- Looker Studio no se conecta directamente a la base local.

---
## 5. Etapa v3.1: control de dependencias, reproducibilidad y Docker

### Infraestructura
**¿Qué es WSL2 y por qué lo usamos?**
Windows Subsystem for Linux 2 ejecuta un kernel Linux real en una máquina virtual ligera, administrada por Windows. Docker Desktop en Windows 11 Home solo puede ejecutar contenedores Linux sobre el backend WSL2 (Hyper-V no existe en Home). Instalamos WSL **sin distribución** (`wsl --install --no-distribution`), porque Docker crea y administra su propia distribución interna. Sus recursos se limitan en `%UserProfile%\.wslconfig`: 12 GB, 6 núcleos y swap en `E:\WSLData`, para no dejar a Windows sin memoria.

**¿Cómo funciona Docker Desktop? ¿Imagen frente a contenedor?**
Docker Desktop instala el motor Docker dentro de WSL2 y el cliente `docker` en Windows.
- Una **imagen** (`postgres:17.4`) es una plantilla inmutable por capas: sistema base, binarios de PostgreSQL y script de arranque.
- Un **contenedor** (`bts_postgres`) es una instancia en ejecución de esa imagen, con su propio sistema de archivos efímero, su red y su proceso.

**¿Qué es Docker Compose?**
Un archivo declarativo (`docker/docker-compose.yml`) que define el servicio:
- la imagen y las variables de entorno;
- el puerto publicado, solo en `127.0.0.1`;
- el volumen, la configuración montada en solo lectura, la comprobación de salud y la política de reinicio.

`docker compose up -d` reproduce la misma infraestructura en cualquier equipo.

**¿Qué es un volumen y cómo funciona la persistencia?**
`bts_pgdata` es un volumen con nombre que Docker guarda en su disco virtual (en `E:\DockerData`) y se monta en `/var/lib/postgresql/data`. El contenedor puede detenerse, reiniciarse, borrarse y recrearse (`down`/`up`) sin perder datos. Solo `docker compose down -v` o `docker volume rm` borran el volumen: nuestro envoltorio `herramientas/compose.ps1` rechaza `-v`.

**¿Por qué un volumen y no una carpeta de Windows?**
PGDATA necesita permisos y `fsync` POSIX. Los *bind mounts* NTFS a través de WSL2 son lentos y PostgreSQL rechaza sus permisos.

**¿Diferencia entre el PostgreSQL nativo y el de Docker?**
- El **nativo** es un servicio de Windows ajeno al proyecto (5432, datos en `E:\Programs\PostgreSQL\17\data`), que nunca tocamos.
- El de **Docker** es Linux, aislado en su contenedor, reproducible con un archivo y descartable sin afectar al sistema.
- Ambos son la misma versión de PostgreSQL (17.4).

**¿Por qué 5433 y cómo protegimos al nativo?**
5432 es del nativo. Nuestro proyecto usa `127.0.0.1:5433`, nunca expuesto a la red. El código:
1. rechaza el puerto 5432 y los hosts no locales **antes de conectar**;
2. ignora `PGHOST` y `PGPORT`;
3. empieza cada sesión de escritura exigiendo un marcador en `control.instancia`, que el nativo no tiene;
4. con `bd-inicializar --marcar-instancia-docker`, comprueba antes de crear el marcador que el servidor sea Linux con `data_directory` en `/var/lib/postgresql`.

### Migración
**¿Cómo migraste la base?**
Con un respaldo lógico, pasando por un puerto temporal (5434) mientras la instancia transitoria ocupaba 5433:
1. `pg_dump -Fd -j 4 --compress=zstd:3` desde la instancia transitoria hacia D:;
2. contenedor con la base vacía (modo `restauracion`);
3. `pg_restore -j 4`, cambio del marcador a `bts-grupo3-docker` y `ANALYZE`;
4. validación cruzada 5433 = 5434: conteos de cada capa, B/R/S, agregados, huellas de control y KPIs;
5. detención ordenada de la instancia transitoria, sin borrar sus datos, y publicación del contenedor en 5433.

**¿Qué alternativas evaluaste?**
- **B, `pg_dump | psql` directo:** de un solo hilo y sin punto de recuperación.
- **C, reconstruir los 132 meses en Docker:** unas 3 horas; la usamos como **prueba integral del ETL en Docker** sobre una base aislada, desde los CSV de enero de 2011.
- **Copiar el PGDATA de Windows:** prohibido, porque el formato depende de la plataforma.

Elegí A porque es paralela, deja un respaldo reutilizable, no modifica la instancia transitoria y conserva exactamente los datos ya validados.

### Idempotencia y dependencias
**¿Cómo sabe el ETL si debe reprocesar un periodo?**
Cada materialización guarda una **huella SHA-256 de sus dependencias**:
- curado(p): staging(p), identidad(p), referencias, reglas RD y versión lógica de la plantilla;
- hechos(p): curado(p), dimensiones y versión lógica;
- agregados: todos los hechos y las dimensiones;
- Parquet(p): curado(p), definición de la vista y versión del esquema.

Una capa está vigente solo si su huella registrada coincide con la recalculada. Si cambia un valor, aunque no cambie la cantidad de filas, la huella cambia y se invalida en cascada exactamente lo afectado. Las pruebas `test_zz1` a `test_zz4` lo demuestran.

**¿Qué pasa si falta un insumo?**
El periodo se informa como `insumo_faltante` y el comando termina con error. Los agregados se niegan a construirse si un periodo no tiene hechos vigentes, y la exportación BI se niega si los agregados no están vigentes. Nunca se declara completa una ejecución parcial.

**¿Cómo evitaste reprocesar lo que ya estaba bien?**
Con el **sellado verificable**:
- **Curado:** solo se sella si es posterior a sus insumos y su contenido real (filas, B, R, S, causas) coincide con lo registrado; se sellaron los 132 periodos.
- **Parquet:** solo se sella si 9 métricas calculadas con DuckDB sobre el archivo coinciden con PostgreSQL.

Esa verificación encontró un defecto real: pyarrow convertía 2 matrículas `#N/A` en NULL en 2020-11. Se corrigió y se regeneró solo ese periodo.

**¿Por qué hubo interbloqueos y cómo los resolviste?**
Varios procesos publicaban particiones de la misma tabla. `DETACH`/`ATTACH` clonan las FK y `DROP` de una tabla con FK exige `AccessExclusiveLock` sobre las dimensiones que otros leían. La solución:
- construcción en paralelo sobre tablas plantilla;
- publicación serializada con un candado consultivo transaccional;
- borrado diferido y en serie de las particiones reemplazadas.

### Cifras reales de la migración y de Docker (para citar en la defensa)
- **Respaldo:** `pg_dump -Fd -j 4 zstd:3` de 16,4 GB en 9,1 min.
- **Restauración:** `pg_restore -j 4` en unos 45 min, sin errores. El disco virtual de Docker creció a 82,7 GB y E: nunca bajó de 31,4 GB; el freno estaba en 15 GB. Para que el disco virtual (que no se encoge) no creciera de más, durante la restauración bajé `max_wal_size` a 2 GB con `ALTER SYSTEM`, solo en el contenedor, y lo revertí al terminar.
- **Validación cruzada:** 12/12 comparaciones iguales entre la instancia transitoria y Docker: tres capas de 66.794.677 filas, B/R/S, agregados, huellas, KPIs, 1.313 relaciones, 2.739 restricciones y 719 índices.
- **En Docker:**
  - unitarias 76/76, integración 19/19 y aceptación 8/8;
  - prueba integral desde los CSV de enero de 2011, 21/21 pasos;
  - persistencia comprobada con stop/start, restart y down/up (el contenedor se recreó con otro ID y los datos siguieron intactos en el volumen).
- **Exportaciones:** siguieron vigentes después de migrar porque sus huellas dependen del **contenido** (control, vistas, dimensiones), no de la máquina.

**Pregunta probable: «¿Cómo sabes que la migración no perdió nada?»**
Por la validación cruzada antes de cambiar el puerto. Comparé las dos instancias a la vez: conteos exactos de cada capa, poblaciones, sumas de los agregados, la huella MD5 de todas las huellas de dependencias, el contenido de las dimensiones, los KPIs y la cantidad de relaciones, restricciones e índices. Después repetí las pruebas de aceptación y los 20 controles globales en Docker.

**Pregunta probable: «¿Qué ocupa C: y por qué?»**
`C:\Program Files\WSL` (1,1 GB), porque es un componente de Windows que no se puede reubicar de forma oficial. Docker está en `E:\Programs\Docker`; sus imágenes y volúmenes, en `E:\DockerData`; el swap de WSL, en `E:\WSLData`.
