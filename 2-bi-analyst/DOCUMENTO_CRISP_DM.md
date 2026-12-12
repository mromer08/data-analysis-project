# BI Analyst del proyecto de vuelos BTS

**Grupo 3 · Fernando Rodriguez, BI Analyst · 12 de diciembre de 2026.**

## Alcance y responsabilidad

BI diseña el modelo dimensional, define los KPIs y las variables del tablero, construye y publica el dashboard y lo valida con los stakeholders. Cubre enero de 2011–diciembre de 2021 con las poblaciones del [contrato v1.1](../1-data-administrator/docs/08_poblaciones_kpis_variables.md): B = 66.794.655 operaciones evaluables y R = 65.347.021 llegadas evaluables.

**Tablero público:** https://datastudio.google.com/reporting/cbbd36d6-857a-4ca6-b3c1-1fbeaeed915d

## 1. Business Understanding

El tablero responde a los objetivos O1–O4 del grupo:
- **O1:** puntualidad por aerolínea.
- **O2:** concentración de retrasos por aeropuerto y ruta.
- **O3:** patrones temporales.
- **O4:** cancelaciones y desvíos.

Cada objetivo tiene su página y sus KPIs ([requerimientos](docs/04_requerimientos_dashboard.md)). Los usuarios son los analistas del grupo y quien evalúa el proyecto. Los criterios de aceptación (CA01–CA13 y TC01–TC18) se fijaron antes de construir ([05](docs/05_criterios_aceptacion.md)).

## 2. Data Understanding

BI descargó y versionó los 19 catálogos *Get Lookup Table* y la tabla Master Coordinate de BTS, con manifiesto SHA-256 ([catalogos](catalogos/raw)). Los filtró al periodo del grupo: 23 aerolíneas, 397 aeropuertos y 1.243 versiones de aeropuerto ([informe](catalogos/grupo3/informe_filtrado.json)). Los 109 campos BTS tienen destino en el modelo ([mapeo](metadatos/mapeo_bts_dimensional.csv)).

Dos hallazgos condicionaron el diseño:
- **Códigos de aerolínea reutilizados.** EV, 9E, MQ, OH y YX cambian de operador dentro del periodo.
- **Varias versiones por aeropuerto.** Los aeropuertos cambian de versión (`AirportSeqID`) aunque mantengan el código.

## 3. Data Preparation

BI definió las variables derivadas del tablero, la población de salida S (B con Cancelled=0 y la terna DepDelay/DepDelayMinutes/DepDel15 coherente) y los KPIs adicionales K12–K22 ([KPIs y variables](docs/03_kpis_y_variables.md), [catálogo](metadatos/catalogo_kpis.csv)). K01–K11 del contrato se adoptaron sin cambios.

Data Engineering materializó las banderas `elegible_b/r/s` y los agregados. BI construyó sobre ellos las vistas de consumo `lk_*` ([vistas](looker/sql/vistas_looker.sql)), con los mismos nombres de filtro en todas, sin tasas guardadas y con K11 solo en los niveles precalculados.

## 4. Modeling (modelo en estrella)

El modelo es una **constelación** con:
- **Hechos:** `fact_vuelos` (una fila por operación reportada, 66,79 M) y `fact_desvio_aterrizaje`.
- **Nueve dimensiones** ([modelo](docs/01_modelo_dimensional.md), [diagrama](modelo/modelo_estrella.mmd), [diccionario](modelo/diccionario_modelo.csv)).
- **Agregados aditivos para el tablero.**

Decisiones principales:
- **Aeropuerto en SCD2 por `AirportSeqID`.** El mapa agrupa por `airport_id` estable.
- **Aerolínea en SCD2 por tramo de L_CARRIER_HISTORY.** El código solo no basta como clave.
- **Las filas excluidas se cargan con sus banderas.** Las exclusiones se pueden auditar.
- **Seis dimensiones salen de las Get Lookup Table:** aerolínea, aeropuerto, bloque horario, estado de vuelo, grupo de retraso y grupo de distancia.

Data Engineering implementó el modelo y pasó TC13–TC17: uniones, claves, SCD2 y agregados iguales al detalle ([evidencia](../data/conciliacion/validacion_TC13_TC17.txt)).

## 5. Evaluation

**Conciliación de la carga.** Antes de construir el tablero, la carga en BigQuery se concilió con 38 controles contra las vistas de indicadores de Data Engineering. Todos dieron diferencia 0.

**Prueba del tablero publicado.** Se ejecutaron TC01–TC18 comparando lo que muestra el tablero con el SQL. Resultado: **18 de 18 aprobados** ([ejecución](docs/07_ejecucion_tc.md)). Las tarjetas, las series, los rankings, el mapa y las cuotas coinciden con el SQL a dos decimales, incluso con filtros combinados (por ejemplo, AA + julio de 2019 + rol de origen).

**Defecto encontrado y corregido.** La tabla de excluidos no respondía al filtro de aerolínea (OBS-06). Se corrigió la vista y se repitió TC18 en el tablero: aprobado.

**Aprobación de los stakeholders.** Manuel, Mariano, Arturo y Luis aprobaron el tablero el 12 de diciembre de 2026 ([registro](docs/06_registro_validacion.md)). Aceptaron dos limitaciones:
- K11 se muestra precalculado y no responde a filtros.
- El mapa muestra solo los aeropuertos que superan el umbral de ranking.

**Observaciones cerradas.** Las observaciones OBS-01 a OBS-05 quedaron cerradas con su verificación.

## 6. Deployment (dashboard)

**Publicación.** El tablero está publicado en Looker Studio en modo público y lee de BigQuery sandbox. Tiene 7 páginas: resumen, aerolíneas, mapa, distribución, programado vs real, rankings y causas. Cubre todo lo que pide el enunciado:
- KPI de puntualidad por aerolínea;
- mapa por aeropuerto;
- distribución de retrasos;
- programado vs real;
- rankings;
- filtros de fecha, aerolínea y aeropuerto.

**Construcción y operación.** La carga, los campos y la construcción página por página están en el [manual de construcción](looker/manual_construccion_tablero.docx). El [manual de operación](looker/manual_operacion_tablero.docx) fija:
- el calendario (las tablas vencen el 9 de febrero de 2027);
- la recarga en seis pasos;
- los controles por publicación;
- las señales de problema y la vuelta atrás.

**Limitaciones:**
- No hay alertas automáticas: la vigilancia es manual.
- El umbral de rutas sigue siendo provisional.
- Los cortes por franja, día, festivo y distancia no responden al filtro de destino.

**Mejoras futuras:**
- Mover BigQuery a un proyecto con facturación, para evitar el vencimiento.
- Programar la conciliación como consulta recurrente.
- Agregar el destino al agregado de segmentos.
- Confirmar el umbral de rutas con los usuarios.
