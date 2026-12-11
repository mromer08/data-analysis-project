# Guía de defensa — rol Data Engineer

> Estado real: **implementado y probado** = inventario, extracción, calidad, control, staging en archivos.
> **Preparado, no ejecutado** = Docker Compose, DDL, carga COPY. **Pendiente** = capa curada, modelo estrella, publicación.

## 1. Componentes: qué hacen, cómo y por qué
| Componente | Qué hace | Cómo funciona | Por qué así |
|---|---|---|---|
| `inventario.py` | Manifiesto de los 132 CSV | Lee cada archivo una vez en bloques de 8 MB: SHA-256, bytes, líneas, hash de cabecera; 4 procesos en paralelo | Procedencia verificable; detecta cambios de versión; se contrastó con el DA (68/68) |
| `esquema.py` | Contrato de 110 campos y tipos de staging | Clases de campo iguales a las del DA; `normalizar()` convierte "1.00"→1 solo si es exacto | Tipificar sin perder información, sin decidir negocio |
| `extraccion.py` | Lee un mes fila a fila | `csv.reader` en streaming; valida la cabecera; numera el ordinal | Memoria constante (≈ 380 MB) sin importar el tamaño del archivo |
| `calidad.py` | Q01–Q15 + C01–C12 | Por celda y por registro; acumula evaluados e incumplimientos y escribe hallazgos con (periodo, ordinal) | Detectar sin corregir: las reglas de depuración no están aprobadas |
| `control.py` | Corrida, bitácora, idempotencia, recuperación | id de ejecución; JSONL con `fsync`; clave = SHA(fuente) + versión de reglas + SHA(código) + versión de configuración; publicación atómica | Poder repetir sin duplicar y saber qué versión produjo cada salida |
| `pipeline.py` | Orquesta un periodo | Ver `04_ARQUITECTURA.md`, flujo de 7 pasos | Unidad = mes: fallos aislados y reproceso selectivo |
| `cargador_pg.py` | Carga un mes en PostgreSQL | `psql -1`: crear partición → TRUNCATE → `\copy` → registrar → verificar conteo | Rápido, transaccional e idempotente |
| `sql/ddl/*` | Esquemas técnicos | `control`, `calidad`, `staging` (particionado por mes) + esquemas vacíos para las capas futuras | Separar lo técnico del modelo dimensional |
| `docker/` | PostgreSQL 17.4 reproducible | Compose, volumen con nombre, puerto 127.0.0.1:5433, `.env` | Requisito del PDF; no choca con el PostgreSQL nativo |
| `tests/` | 34 pruebas | Datos sintéticos; equivalencia con funciones del DA | Evidencia de que cada caso límite se comporta como se diseñó |

## 2. Conceptos (explicados con este proyecto)
- **ETL vs ELT.** El profesor (Clase 9 ~1:06:03–1:06:34): en ETL *"ustedes reciben la información, procesan… y la guardan"*; en ELT se carga primero y se transforma después. Aquí el patrón es **ETL hasta staging** (Python valida y tipifica antes de cargar) y la transformación de negocio se hará después en SQL dentro de PostgreSQL (capa curada), es decir, en estilo ELT. Es una combinación deliberada.
- **Staging.** Zona intermedia con los datos ya legibles por la base (tipos correctos), **sin reglas de negocio** y con todas las columnas. Permite rehacer la capa curada cuantas veces se quiera sin releer los CSV.
- **Calidad de datos.** Medir antes de decidir. Ejemplo: un `ArrDelay` vacío en un cancelado no es un error, sino un dato que **no aplica**. La Clase 4 (~1:16:35) distingue *nulo* y *ausente*, y por eso se cuentan las ausencias por contexto. La Clase 5 (~1:03:58): *"Gestionamos duplicados… gestionamos ausentes"*, no se elimina a ciegas.
- **Linaje.** Poder seguir un dato hasta su origen: cada fila de staging tiene `(periodo, registro_ordinal)` → archivo y posición en el CSV, más `huella_fila` (SHA-256 del contenido original, calculada con la misma función que usa el DA).
- **Trazabilidad.** Además del linaje del dato, saber **qué proceso** lo produjo: id de ejecución, versión del código (SHA), versión de reglas y de configuración, en `_EXITO.json` y en `control.*`.
- **Idempotencia.** Ejecutar dos veces da el mismo resultado que una vez. En archivos: si la clave no cambió, se omite. En PostgreSQL: TRUNCATE de la partición del mes + COPY en una sola transacción.
- **Procesamiento por lotes.** El archivo se lee secuencialmente y se procesa en lotes de 5.000 filas. Nunca están los 28 GB en memoria.
- **Docker.** Empaqueta PostgreSQL con su configuración para que cualquier integrante lo levante igual (`docker compose up`). El profesor mostró Docker y Podman con Compose (Clase 3 ~2:32–2:36) y dijo que *"el proyecto se resuelve con contenedores"* (Clase 5).
- **PostgreSQL.** Recomendado por el profesor frente a MySQL por la eficiencia con CTE (Clase 8 ~9:40–10:02).
- **COPY.** Carga masiva por flujo: decenas de veces más rápida que INSERT; el PDF admite "INSERT o COPY".
- **Particionamiento.** Dividir una tabla grande en trozos (aquí, por mes). Permite reemplazar un mes con TRUNCATE y que las consultas por fecha lean solo las particiones necesarias. El profesor: *"generar una base de datos… que tenga tablas particionadas para que ustedes importen, puedan hacer la limpieza"* (Clase 8 ~2:56:30).
- **Claves técnicas.** La fuente no trae `flight_id`. La clave candidata de negocio (6 campos) puede tener vacíos (1 caso) y repeticiones (4 casos en la fase 1). Por eso se usa una clave técnica estable `(periodo, registro_ordinal)` para el linaje, y más adelante un `flight_id` *surrogate* en `fact_flights`, cuando el BI Analyst apruebe el modelo.

## 3. Relación con CRISP-DM
| Fase | Aporte DE en esta fase |
|---|---|
| Data Understanding | Manifiesto, contraste con el DA, controles Q y C, ausencias por contexto |
| Data Preparation (20 %) | Extracción, validación, tipificación, staging reproducible, conciliación, scripts versionados |
| Modeling — "Modelo en estrella" (20 %) | Base preparada (esquemas, particiones, COPY); el modelo lo diseña el BI Analyst |
| Deployment | Contenedor reproducible, manual (README), control de ejecuciones |

## 4. Integración con el equipo
- **Data Administrator:** sus controles Q01–Q15 se ejecutan dentro del pipeline con paridad verificada; sus propuestas (B/R, variables) están aisladas en `config/reglas_negocio_PROPUESTAS.toml`; se le devuelven las discrepancias X1–X6.
- **BI Analyst:** recibirá staging completo y tipificado para implementar su estrella en `dw`, más las lookups que él defina.
- **Data Analysts:** recibirán vistas o extractos en `publica`, con columnas de fuga de información ya identificadas por el DA (§7).

## 4b. Correcciones de la revisión 2A.1 (y por qué)
| Hallazgo | Corrección | Justificación |
|---|---|---|
| A, B, B: el segundo B se contaba como colisión y no como duplicado exacto | Por clave se guardan **todas** sus huellas (`{huella: [primer_ordinal, conteo]}`) solo cuando la clave se repite | La memoria solo crece para las claves repetidas (rarísimas); el caso único sigue siendo una tupla |
| Se mezclaban grupos, filas, duplicados y colisiones | `identificacion` separa grupos de clave repetida, filas involucradas, duplicados exactos excedentes y colisiones (versiones distintas adicionales) | Son preguntas distintas: "¿cuántas operaciones dudosas?" ≠ "¿cuántas filas sobran?" |
| La idempotencia solo comparaba tamaños | `ya_procesado` verifica el SHA-256 de cada artefacto (~0,3 s por mes) | Una corrupción del mismo tamaño ya no pasa inadvertida |
| Una interrupción entre los dos renombrados borraba la versión anterior (`.old` llevaba el marcador `.tmp-`) | Marcadores distintos: `.tmp-` siempre se descarta; `.old-` se **restaura** si el destino falta o no es íntegro | La publicación queda atómica de verdad; hay una prueba que simula el corte |
| Fechas inexistentes (2011-02-30) llegaban al COPY | `normalizar` valida la fecha calendario real → rechazo técnico registrado | Fallar temprano, con la fila identificada, y no a mitad de un COPY |
| Riesgo de cargar en el PostgreSQL nativo | 4 barreras: puerto 5432 prohibido; host solo local; PGHOST/PGPORT ignorados (el puerto por defecto de libpq es 5432); marcador `control.instancia` exigido dentro de la transacción | Defensa en profundidad: incluso con un error de configuración, el nativo no tiene el marcador y la transacción aborta sin escribir |
| Registros fuera de su mes podían duplicarse con otro archivo | Índice `fuera_periodo_AAAAMM.csv` + `ejecutar.py cruces` + SQL global (G2/G3) | El análisis por archivo deja de depender de suponer que Q03 nunca falla |
| Las verificaciones SQL solo mostraban resultados | `control.afirmar()` lanza una excepción → psql devuelve un código ≠ 0 → `ejecutar.py verificar` falla | Un criterio de aceptación que no puede fallar no es un criterio |

## 5. Limitaciones (decirlas antes de que las pregunten)
1. PostgreSQL y Docker no se han ejecutado: COPY, DDL y verificaciones SQL no están probados contra un servidor real.
2. La detección de duplicados y colisiones es por archivo. Los cruces entre archivos dependen de que Q03 marque los registros fuera de periodo; la comprobación global definitiva es la SQL G2/G3 sobre todas las particiones.
3. El cruce en Python recorre el staging del mes de destino: es correcto pero lento si hubiera muchos registros fuera de periodo (en 201101 hay 0).
4. Python puro: ≈ 74 s por mes. No hay paralelismo automático dentro del CLI (se pueden lanzar varios procesos con periodos distintos).
5. Los hallazgos fila a fila se truncan a 100.000 por regla y archivo (el conteo siempre es exacto; `truncado=true` lo indica).
6. Las estimaciones de espacio en PostgreSQL son cálculos por tipo, no mediciones.
7. Horarios locales sin zona horaria: no se pueden calcular duraciones reales entre aeropuertos sin una tabla externa.

## 6. Preguntas probables del catedrático
1. **¿Por qué no unir los 132 CSV en uno?** Porque serían 28 GB sin tipos y sin posibilidad de reprocesar un mes. La unión es *lógica*: una tabla particionada con 132 particiones.
2. **¿Cómo sabe que no perdió registros?** Por la conciliación en cada mes (leídos = staging + rechazados), el `count(*)` en la carga con ROLLBACK si no cuadra, y los totales del manifiesto (66.794.677).
3. **¿Cómo garantiza que los originales no cambiaron?** SHA-256 en el manifiesto; durante la lectura se verifica que tamaño y mtime no cambien; las pruebas comprueban el SHA antes y después.
4. **¿Qué pasa si el proceso se cae a la mitad?** Nada visible: se escribe en `periodo=…tmp-<id>`, que se borra al reanudar; la carga a PostgreSQL es una sola transacción.
5. **¿Cuál es la clave primaria de los vuelos?** En staging, `(periodo, registro_ordinal)`, técnica y estable. La clave de negocio candidata de 6 campos no está garantizada (1 incompleta, posibles colisiones). El `flight_id` del modelo será surrogate.
6. **¿Cómo trató los nulos de los cancelados?** No se trataron: se conservan y se cuentan por contexto. Imputarlos convertiría un cancelado en un vuelo puntual.
7. **¿Por qué un cancelado puede tener hora de salida?** Salió de puerta (o incluso despegó) y volvió. C05 lo identifica; C04 marca el código 9 en `DivAirportLandings`.
8. **¿Qué es 2400?** Medianoche al final del día, en formato local. Se conserva (Q05 válida, C03 informativa); convertirla requiere una regla aprobada.
9. **¿Por qué el puerto 5433?** El PostgreSQL nativo ya usa el 5432; se publica solo en 127.0.0.1 para no exponer la base a la red.
10. **¿Dónde están las contraseñas?** En `.env` y `pgpass.conf` locales, ignorados por Git; el repositorio solo tiene `.env.example`.
11. **¿Qué diferencia hay entre su diagnóstico y el del Data Administrator?** El DA cubrió 68 meses con un diagnóstico de una sola pasada. DE cubrió los 132, reimplementó sus 15 controles dentro de un pipeline incremental, con paridad exacta en enero de 2011, y añadió 12 controles.
12. **¿Cómo evita la fuga de información?** No aplica a staging. Las columnas posteriores a la salida (ArrDelay, causas, TaxiIn…) quedan señaladas por el DA (§7) para que los Data Analysts no las usen como predictores.
