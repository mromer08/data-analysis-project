# Registro de decisiones, discrepancias y dependencias

Leyenda: **[REQ]** requisito oficial (PDF/Moodle) · **[EVID]** evidencia medida · **[CONF]** confirmado por el DA en `respuestas-data-engineer.md` · **[PROP]** propuesta provisional · **[PEND]** pendiente.

## 1. Estado de las definiciones
| Tema | Estado | Fuente |
|---|---|---|
| Grupo 3, 2011–2021, 132 meses, sin excluir 2020–2021 | [REQ] + [CONF] | PDF p.1; DA §5 |
| Objetivos O1–O4 | [CONF] por el DA; validación compartida [PEND] | DA §1; VALIDACION_COMPARTIDA.md |
| Granularidad por vuelo individual (no agregados de Moodle) | [REQ] PDF + decisión del usuario | 00_LEEME; fase 1 |
| Clave candidata (con AirportID) | [CONF] como evaluación; unicidad en 132 meses [PEND] | DA §3 |
| Poblaciones B/R, KPIs, estado_vuelo, categoria_retraso, retraso_total, indicador_puntualidad | [PROP] | DA §2, §4 → `config/reglas_negocio_PROPUESTAS.toml` (sin uso en el código) |
| Tratamiento de duplicados, colisiones, clave incompleta, duraciones negativas, demoras > 1440 | [PROP] "marcar, no eliminar" | DA §3 |
| Selección de columnas, retirada de la columna 110 | [PEND] | DA §6 |
| Festivos, zonas horarias, clima | [PEND] | DA §4; PDF p.5 |
| Contrato predictivo (ArrDel15, partición cronológica) | [PROP] | DA §7 |
| Modelo dimensional | [PEND] (BI Analyst) | PDF p.6 |

## 2. Decisiones técnicas DE de esta fase (reversibles)
Ver `04_ARQUITECTURA.md` (D1–D12). Ninguna aplica reglas de negocio.

## 3. Discrepancias abiertas (no resueltas por supuesto)
| # | Discrepancia | Evidencia | Quién decide |
|---|---|---|---|
| X1 | `DivAirportLandings`: el diccionario del DA lo define como conteo, pero aparece el valor 9 (5.553 veces en 68 meses; 8.761 en 132) asociado a cancelados que despegaron | Fase 1 (ene-2011: 135/135); `frecuencias_columnas.csv.gz` del DA | DA (diccionario) |
| X2 | CancellationCode D masivo en marzo–mayo de 2020 | Fase 1 | DA + BI (lookup L_CANCELLATION) |
| X3 | El README de BTS dice FlightDate `yyyymmdd`; lo observado es `AAAA-MM-DD` | DA (informe de calidad) + DE | Documentado; sin acción |
| X4 | Enlaces de `respuestas-data-engineer.md` apuntan a rutas inexistentes en el repositorio | Inspección | DA |
| X5 | 4 grupos de clave repetida en 2017–2018 (fase 1). **El Data Analyst predictivo comunica los mismos 4 grupos y 8 filas** (F9 170 DEN–PHL 2017-05-21; AS 608 SEA–LAS 2017-07-05; OO 4529 MSP–DLH 2017-11-16; YX 3624 DEN–XNA 2018-06-21). **Verificado por DE sobre los CSV originales** (SHA = manifiesto): 4 grupos, 8 filas, **las 4 son colisiones** (2 huellas distintas, ningún duplicado exacto); los grupos son **idénticos con la clave por AirportID** (la del DA). Refs: `201705:57164/57178`, `201707:2513/2514`, `201711:277107/277108`, `201806:310191/310192`. Observación sin interpretar: en 3 grupos una fila está desviada o sin salida y la otra tiene una demora grande (750–941 min) | `resultados/evidencias/claves_focalizadas_2017_2018.{json,csv}`; `sql/verificacion/03_claves_focalizadas_2017_2018.sql` para PostgreSQL | DA: tratamiento definitivo. **No se elimina ninguna fila** |
| X7 | Información comunicada por el Data Analyst predictivo, **no verificada por DE y no contractual**: entrenó con 2011–2018, validó con 2019 y evaluó con 2021; propone `ArrDel15` como objetivo, con información conocida antes del vuelo; usó un Parquet propio | Comunicación del analista | Data Analysts + DA (contrato predictivo). DE sigue trabajando con los 132 CSV originales, no con ese Parquet. Para verificar: dónde queda 2020 (ni entrenamiento ni prueba), el tratamiento de cancelados y desviados, y que las 8 filas de X5 no dupliquen ejemplos |
| X6 | Duración de la presentación: 10–15 min (PDF) frente a 15–20 min (Clase 10) | 05_Indice | Equipo |

## 4. Dependencias por rol
| Rol | Necesitamos | Bloquea |
|---|---|---|
| Data Administrator | Respuesta sobre X1 y X2; aprobación de los tratamientos de §3 (versión, fecha, responsable); selección final de columnas; decisión sobre la columna 110; validación de que Q01–Q15 + C01–C12 son el conjunto de controles del ETL | Capa curada |
| BI Analyst | Modelo dimensional (granularidad, dimensiones, `fact_flights`, llaves, particionado); lista de KPIs con fórmula; lookups (L_UNIQUE_CARRIERS, L_AIRPORT_ID, L_CANCELLATION…); coordenadas para el mapa; herramienta del dashboard y forma de acceso a los datos | Capas dw y publica |
| Data Analysts | Requerimientos descriptivos; contrato predictivo (instante de predicción, variables, cortes temporales); formato de entrega (vistas SQL, extractos por año) | Capa publica / extractos |
| Usuario (DE) | Autorizar WSL2, Docker Desktop (datos en D:), `.env` local | PoC en PostgreSQL |

## 5. Software y configuración que requieren autorización
`wsl --install` · Docker Desktop + mover la imagen de disco a D: · `.env` / `pgpass.conf` · (opcional) `.wslconfig` · (opcional) `pip install tzdata` en un venv.
