# Contraste: diagnóstico DE (fase 1, 132 meses) vs evaluación del Data Administrator (68 meses)

Evidencia: `manifiestos/resumen_manifiesto.json`, `manifiestos/verificacion_68_vs_inventario_DA.csv`,
`resultados/evidencias/paridad_Q01_Q15_201101_vs_DA_F001.csv`, `../diagnostico_fase1/`, `../coordinacion/extraido/`.

## 1. Cobertura, archivos, registros y tamaños (medido)
| Aspecto | DE fase 1 / fase 2A | Data Administrator | Comprobación |
|---|---|---|---|
| Archivos | 132 (2011-01…2021-12) | 68 (2011–2015 completos; 2016-01, 2016-02, 2016-12; diciembre de 2017–2021) | — |
| Registros | 66.794.677 | 34.128.132 | Suma DE de esos 68 archivos = 34.128.132 ✔ |
| Bytes | 30.096.328.380 | 15.381.006.985 | 68/68 coinciden ✔ |
| SHA-256 | Manifiesto de 132 (fase 2A) | Inventario de 68 | **68/68 idénticos** ✔ (mismas versiones de datos) |
| Cabecera | 1 hash para 132 archivos | 1 hash para 68 | 68/68 iguales ✔ |
| `readme.html` | SHA `0ba795b8…` | SHA `0ba795b8…` (en ambos ZIP) | idéntico ✔ |
| Saltos de línea dentro de campos | líneas físicas − 1 = registros CSV en los 132 | no evaluado así | ninguno ✔ |

## 2. Clave candidata
| | DE fase 1 | DA |
|---|---|---|
| Componentes | FlightDate, Reporting_Airline, Flight_Number, **Origin, Dest** (códigos), CRSDepTime | FlightDate, Reporting_Airline, Flight_Number, **OriginAirportID, DestAirportID**, CRSDepTime |
| Equivalencia | En los 132 meses, la relación código ↔ AirportID es 1:1 (399 ↔ 399) → ambas claves son equivalentes en este conjunto | — |
| Resultado | 4 claves repetidas (2017-05, 2017-07, 2017-11, 2018-06) y 0 filas exactas repetidas → **4 posibles colisiones** con contenido distinto | 0 colisiones y 1 clave incompleta (2012-07, WN 935, sin CRSDepTime) |
| ¿Contradicción? | No: esos 4 meses no están entre los 68 del DA | — |
| Brecha metodológica DE | La fase 1 trató el vacío como un valor más de la clave y **no detectó claves incompletas** | El DA las separa (Q10) |
| Decisión fase 2A | Se adopta la clave del DA (AirportID: estable entre años según el README) y su Q10. C07 detecta las colisiones dentro del archivo | — |

## 3. Diferencias metodológicas
| Tema | DE fase 1 | DA | Fase 2A |
|---|---|---|---|
| Unidad de los controles | Conteos por fila | Distingue registros y celdas (Q04, Q05, Q13, Q14 por celda) | Igual que el DA |
| Duplicados | Huella MD5 por archivo | SHA-256 de la fila canónica (JSON) + verificación de contenido, global con SQLite | SHA-256 canónico (**misma función**, prueba automática) por archivo. Las claves contienen FlightDate y Q03 garantiza fecha = mes del archivo, así que dos filas de meses distintos no pueden coincidir |
| Día de la semana | No verificado | ISO (Q02) | Igual que el DA |
| Ausencias | % global | Por archivo y contexto (regular/cancelado/desviado) | Por periodo y contexto |
| Extremos | Umbrales fijos (> 1440, > 700 mph) | IQR solo como señal; marcar > 1440 (DA §3) | C02 (> 1440) y C11 (> 700 mph), configurables y solo como señal |
| Referencia de fila | Línea | `Fxxx:n` (alias según el orden del directorio) | `AAAAMM:n` (estable). Mismo ordinal n → `F001:n` ≡ `201101:n` |
| Significado de `DivAirportLandings=9` | Cancelado tras despegar (evidencia en ene-2011) | Diccionario: "número de aterrizajes" | **Discrepancia abierta** (sección 5) |

## 4. Controles Q01–Q15: reutilización
| Regla | Decisión | Detalle |
|---|---|---|
| Q01, Q02, Q03, Q06, Q07, Q08, Q09, Q10, Q11, Q12, Q15 | **Reutilizadas directamente** (misma semántica; reimplementadas fila a fila con referencia) | Paridad exacta en ene-2011 |
| Q04, Q05, Q14 | Reutilizadas (por celda); Q14 con el mismo alcance (excluye `Flights` y demoras con signo) | Paridad exacta |
| Q13 | **Adaptada**: `Flight_Number` se guarda como texto en staging pero su dominio se sigue validando como entero | Tras el ajuste, paridad exacta |
| — | **Complementos DE**: C01 contradictorio, C02 demora > umbral, C03 2400, C04 código 9, C05 cancelado con salida, C06 duplicado exacto, C07 colisión, C08 regular sin DepDelay, C09 causas ≠ ArrDelay, C10 tiempos, C11 velocidad, C12 origen = destino | Cubren hallazgos de la fase 1 que Q01–Q15 no evalúan |

**Paridad medida (enero de 2011 = F001 del DA):** 15/15 reglas con los mismos evaluados e incumplimientos (`paridad_Q01_Q15_201101_vs_DA_F001.csv`). Los C reproducen la fase 1: C03 = 391 horas 2400, C04 = 135, C05 = 481, C11 = 1.

## 5. Contraste de anomalías
| Anomalía | DE (132 meses) | DA (68 meses) | Lectura |
|---|---|---|---|
| Duraciones negativas | CRSElapsedTime ≤ 0 en 2018-02, 2018-10, 2020-01, 2021-01 y 2021-12 (mín. −292) | 2 celdas: CRSElapsedTime −56 y DivActualElapsedTime −95, ambas en 2021-12 | Coherentes (el DA solo tiene diciembre de esos años). La fase 1 no revisó negativos en `DivActualElapsedTime`; Q14 sí lo hace |
| Clave incompleta | No detectada (brecha) | 1 (2012-07) | Q10 la cubre ahora |
| Cancelado y desviado a la vez | 13 (solo 2017, meses distintos de diciembre) | 0 | Coherente por cobertura; C01 lo cubre |
| Operado sin ArrDelay / DepDelay | 350 / 638 (bloque de 9E en 2018-05) | Q12 = 0 | Coherente por cobertura; Q12 y C08 lo cubren |
| Demora máxima | 3.890 / 3.864 (2020-07) | 3.072 / 3.069 | Coherente por cobertura |
| `DivAirportLandings = 9` | 8.761 filas; cancelados que despegaron | 5.553 filas en sus frecuencias, definido como conteo | **Discrepancia de definición** → la decide el DA |
| FlightDate | `AAAA-MM-DD` | El README dice `yyyymmdd` y lo observado es `AAAA-MM-DD` (hallazgo del DA) | Coinciden |
| CancellationCode D en 2020 | 237.189 | No evaluado (sin marzo–mayo 2020) | Pendiente de la lookup L_CANCELLATION |

## 6. Limitaciones de los scripts del Data Administrator (para esta integración)
1. **Fallo al final en este Windows:** `diagnostico.py` llama a `ZoneInfo('America/Guatemala')` al escribir el manifiesto; aquí no hay `tzdata` (verificado: `ZoneInfoNotFoundError`). Una corrida de horas fallaría justo al terminar. El README ya advierte que hace falta una base IANA.
2. **Alias `F001…` dependientes del orden del directorio:** con 132 archivos, `F022` ya no sería 2012-07, así que las referencias publicadas (`F022:326398`, `F068:401216`) no se pueden trasladar a una nueva corrida.
3. **Todo o nada:** la carpeta de salida debe estar vacía. No hay reproceso por archivo ni reanudación; un fallo obliga a repetir los 132 meses.
4. **Índices globales:** SQLite temporal con una fila por registro y `linaje_registros.csv.gz` para 66,8 M filas, lo que exige espacio y tiempo adicionales.
5. Instrucciones POSIX (`.venv/bin/python`); en Windows es `.venv\Scripts\python`.
6. No evalúan: demoras > 1440 como regla, el estado contradictorio como incumplimiento (solo lo cuentan), el código 9, los cancelados con salida, las causas ≠ ArrDelay, las horas 2400 como conteo ni regulares sin DepDelay.
7. Los enlaces de `coordinacion/respuestas-data-engineer.md` apuntan a `data_administrator/ejecuciones/2026-12-10_68_meses/…`, que no existe en el ZIP del repositorio. Las tres copias del documento solo difieren en esas rutas.

Ninguna de estas limitaciones invalida los resultados del DA. Lo que explican es por qué la fase 2A reimplementa los controles dentro de un pipeline incremental, en vez de reejecutar su diagnóstico sobre 132 meses.
