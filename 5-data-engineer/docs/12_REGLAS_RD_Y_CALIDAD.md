# Implementación de RD01–RD14 (contrato del Data Administrator v1.1) y controles de calidad

Versión de reglas: **RD-1.1** (`transformar.VERSION_REGLAS_NEGOCIO`). Implementación principal: `sql/transformacion/20_curado_periodo.sql` (por periodo) y `10_identidad_global.sql` (identidad entre archivos). Los conteos reales de cada regla salen de `calidad.control_global` (ejecución final) y se resumen en `docs/17`. Los ejemplos verificables (con `vuelo_id`) están en el JSON de cada control.

| Regla | Versión | Campos afectados | Condición | Acción implementada | Clase | Registros afectados / evidencia |
|---|---|---|---|---|---|---|
| RD01 Conservación y trazabilidad | 1.1 | Todos | Siempre | RAW de solo lectura (SHA-256 antes y después). Staging con `periodo`, `registro_ordinal` y `huella_fila`; `vuelo_id = periodo×10⁷+ordinal`. `control.archivo_fuente`, `carga_periodo` y `transformacion_periodo` con id de ejecución y versiones. | — | CG01: staging = curado = hechos en los 132 periodos |
| RD02 Ausencias por contexto | 1.1 | Todos | Vacío o solo espacios | NULL tipificado en staging (`esquema.normalizar`). No se transforma `NA`/`NULL` textual ni se sustituye por cero. Los valores no interpretables van a rechazos. | Informativo | 0 rechazos; ausencias por contexto en `calidad.resumen_periodo` |
| RD03 Anticipaciones | 1.1 | DepDelay, ArrDelay | Negativos | Se conservan con signo. `categoria_retraso = anticipado`. Las versiones `*Minutes` se contrastan con max(demora, 0) (Q06/Q07). | Informativo | K14 y CG02 |
| RD04 Copias exactas y claves repetidas | 1.1 | 110 campos (huella) y clave candidata | Misma huella / misma clave con más de una huella | `curado.copia_exacta` (representante = menor periodo y ordinal) y `curado.clave_repetida`. Las filas con clave distinta se conservan con `clave_duplicada` y `identidad_no_conciliada`, fuera de B/R. | Advertencia | CG04: 0 copias exactas; 4 grupos y 8 filas |
| RD05 Extremos | 1.1 | DepDelay, ArrDelay, DivArrDelay; velocidad | > 1.440 min; > 700 mph | Banderas `demora_extrema` y `velocidad_elevada`, sin recorte ni exclusión. | Advertencia | CG07 |
| RD06 Duraciones no utilizables | 1.1 | CRSElapsedTime, ActualElapsedTime, AirTime, DivActualElapsedTime | < 0 (NULL analítico); = 0 (marcado) | Columnas `*_an` = valor si > 0. `medidas_inhabilitadas` lista `campo:negativa` o `campo:cero`. El original se conserva. Una `CRSElapsedTime` inválida no saca de R una llegada coherente. | Error (negativa), advertencia (cero) | CG06: 8 + 9 negativas |
| RD07 Cancelaciones y desvíos | 1.1 | Cancelled, Diverted | 1/0, 0/1 | Se conservan en B. Fuera de R con los motivos `cancelado` o `desviado`; la llegada no se completa. | Informativo | CG05 |
| RD08 Estado 1/1 | 1.1 | Cancelled, Diverted | 1/1 | `estado_vuelo = contradictorio`, motivo `estado_compuesto`, fuera de B/R, sin prioridad entre indicadores. | Advertencia | CG05: 13 |
| RD09 Identidad incompleta | 1.1 | Clave candidata | Componente ausente o fuera de dominio | `clave_incompleta` o `clave_dominio_invalido`, fuera de B/R. No se reconstruye la hora programada. | Error | CG04: 1 |
| RD10 Códigos documentados | 1.1 | CancellationCode, DivAirportLandings | D; 9 | Se conserva el código. `dim_estado_vuelo` lleva la descripción y la nota COVID-19. `indicador_retorno_aereo_cancelado` = TRUE y `conteo_aterrizajes_desvio` = NULL para 9. | Informativo | CG11 |
| RD11 Rechazo técnico frente a exclusión analítica | 1.1 | — | Fila no representable / fuera de B o R | Rechazo solo en staging (con la fila original). Una exclusión de B/R es una bandera; la fila no se pierde. | Error / advertencia | 0 rechazos; CG01 |
| RD12 Horario local y 2400 | 1.1 | HHMM | 2400; DST | Se conserva el HHMM original. 2400 = 00:00 del día siguiente al construir la fecha y hora. UTC solo con zona IANA, fecha y reglas DST (`docs/14`). | Informativo | CG08 |
| RD13 Selección de columnas | 1.1 | Columna 110 y Div4/Div5 | Vacías en los 132 meses | Staging conserva los 109 campos más la columna 110. Curado y consumo excluyen la columna sin nombre y los 16 campos Div4/Div5 (93 campos BTS en la base analítica). | Informativo | Q11 = 0; ausencias globales |
| RD14 Sin imputación general | 1.1 | Operación y etiqueta | Siempre | No se reconstruyen horas, demoras, estados ni etiquetas. `ArrDel15` se verifica y no se recalcula. Causas sin `COALESCE`. | — | Pruebas de integración |

## Clasificación funcional (DC09)
`ref.motivo_exclusion` asigna a cada motivo su población (B o R), la regla y la clase (error, advertencia o informativo) de `clasificacion_incidencias.csv`. La prioridad técnica histórica (Alta, Media o Baja) de Q01–Q15 se conserva aparte en `calidad.regla` y no se reescribe.

## Controles
- **Q01–Q15** (Data Administrator) y **C01–C12** (Data Engineering) por archivo, durante el staging (`calidad.resultado_regla`, `calidad.hallazgo`); su agregado global está en CG17.
- **CG01–CG20**: controles globales en la base (`sql/transformacion/60_calidad_global.sql`). Cubren conservación, poblaciones, motivos superpuestos, identidad, estados, duraciones, extremos, normalización temporal, grupos de retraso, causas, códigos especiales, miembros desconocidos, cardinalidad del desvío, vigencias, dimensiones, KPIs detalle = agregados, calendario, zonas e historial. Un control de clase error que incumple termina el comando con error y bloquea la publicación.
- **Controles en línea (aserciones)** dentro de cada transformación:
  - conversión entera sin pérdida;
  - filas curadas = filas de staging;
  - R ⊂ B y S ⊂ B;
  - filas de hechos = filas curadas;
  - conciliación de los agregados por mes;
  - zonas con offset verificado;
  - toda operación resuelve una versión de aerolínea.
