# Datos climatológicos: evaluación e integración piloto

## 1. Por qué se evalúa aunque los analistas no lo pidan
El enunciado del ingeniero menciona datos climatológicos en *Data Preparation*. Ambos Data Analysts confirmaron que **no los necesitan** para sus análisis y modelos actuales. Por eso no se descarta el requisito, pero se atiende de forma proporcionada:
- un componente independiente (`bts_etl/clima.py`, esquema `clima`) con fuente oficial;
- la correspondencia aeropuerto–estación para todos los aeropuertos;
- una prueba real de integración acotada.

`WeatherDelay` son minutos de retraso **atribuidos** al clima por la aerolínea: no sustituye a una observación meteorológica.

## 2. Fuentes evaluadas (NOAA NCEI, datos abiertos, sin costo)
| Fuente | Variables | Granularidad | Acceso | Volumen 2011–2021 (≈ 380 aeropuertos) | Decisión |
|---|---|---|---|---|---|
| **Global Hourly / ISD** (METAR de aeropuertos) | Temperatura, punto de rocío, viento, visibilidad, techo, presión, precipitación | Horaria (+ SPECI) | `noaa-global-hourly-pds.s3.amazonaws.com/<año>/<USAF><WBAN>.csv` (NOAA Open Data en AWS); catálogo `isd-history.csv` | ≈ 7 MB por estación y año → **≈ 30 GB** | **Elegida** para el piloto: es la estación del propio aeropuerto (código ICAO) y su resolución horaria coincide con las salidas. |
| GHCN-Daily | Máx./mín., precipitación, nieve | Diaria | `ncei.noaa.gov/pub/data/ghcn/daily` | Menor | Demasiado gruesa para retrasos horarios. |
| Local Climatological Data (LCD) | Similar a ISD, ya procesado | Horaria | Solicitud por estación | Similar | Requiere pedidos manuales. |
| Pronósticos (NDFD / TAF) | Previsiones | Horaria | Archivo histórico fragmentado | Alto | Serían lo correcto para un predictor anterior a la salida; su archivo histórico 2011–2021 no está disponible de forma sencilla y gratuita. **Pendiente.** |

## 3. Diseño
- `clima.estacion`: estaciones de EE. UU. y territorios de `isd-history.csv`, con el SHA-256 del archivo.
- `clima.aeropuerto_estacion`: correspondencia **verificable**. Se busca el ICAO candidato (K+IATA; PA/PF/PO para Alaska, PH para Hawái, TJ para Puerto Rico, TI para Islas Vírgenes, PGUM, PGSN, NSTU) y se acepta solo si la estación está a ≤ 15 km del aeropuerto (coordenadas de Master Coordinate). Se prefiere la estación activa durante todo 2011–2021.
- `clima.observacion`: METAR (FM-15) y SPECI (FM-16) en unidades SI.
  - Los faltantes del formato (9999, 99999, 999999) y las calidades erróneas pasan a NULL; no se imputa nada.
  - `clima.archivo` guarda la URL, los bytes, el SHA-256 y las filas de cada descarga.
- `clima.v_vuelo_clima_origen`: para cada vuelo, la **observación más reciente en el origen a la hora programada de salida o antes (máximo 3 h)**.
  - Usa `LATERAL … LIMIT 1`, de modo que hay una fila por vuelo: **no multiplica vuelos ni modifica B/R ni `curado.vuelo`**.
  - Usa la hora UTC normalizada (`salida_programada_utc`), que es lo que permite unir correctamente observaciones horarias en UTC con horarios locales.

**Observación frente a pronóstico.** La vista entrega lo que se observó, no lo que se sabía con antelación. Para usarlo como predictor, el analista debe respetar su horizonte: por ejemplo, usar la observación anterior a la salida menos la antelación de la predicción. Sin esa precaución se introduce información posterior.

## 4. Piloto ejecutado
Comandos:
- `ejecutar.py clima-estaciones`: correspondencia para todos los aeropuertos observados.
- `ejecutar.py clima-piloto --anio 2011 --mes 1 --aeropuertos 10`: descarga los 10 aeropuertos con más salidas en enero de 2011, carga las observaciones de ese mes y prueba la integración 1:1.

Los resultados (cobertura, archivos, observaciones, vuelos con observación en las 3 horas previas y antigüedad media) se registran en `control.transformacion_periodo` (capas `clima_estaciones` y `clima_piloto`) y se resumen en `docs/17_RESULTADOS_Y_RENDIMIENTO.md`.

## 5. Estado del requisito
| Aspecto | Estado |
|---|---|
| Fuente, variables, granularidad, costo, calidad, correspondencia | Evaluados (este documento) |
| Correspondencia aeropuerto–estación para todos los aeropuertos | Implementada y ejecutada |
| Integración real con vuelos | **Piloto** ejecutado (10 aeropuertos, enero de 2011) |
| Cobertura completa 2011–2021 | **No implementada.** ≈ 30 GB de descarga y ≈ 100 M observaciones, sin necesidad declarada por los consumidores. El componente admite ampliar años y aeropuertos con el mismo comando. |
| Pronósticos históricos | No disponibles de forma gratuita y sencilla; pendiente |

No se declara cumplida la integración climatológica completa: se entrega la evaluación, el componente y una prueba real acotada.
