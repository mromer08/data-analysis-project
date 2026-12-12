# Mockup del dashboard

**Responsable:** Fernando Rodriguez, BI Analyst. **Fecha:** 11 de diciembre de 2026.

Maqueta interactiva de las siete páginas definidas en los [wireframes](../wireframes/README.md). Sirve para las sesiones de validación con stakeholders antes de construir el tablero en Looker Studio. **No es el tablero final.**

- **Enlace (privado, se comparte desde el menú Share):** https://claude.ai/artifact/RzU9U6BVfiddduZCaFSA6k
- **Archivos:** [dashboard_mockup.html](dashboard_mockup.html), `datos_mockup.json` (datos preagregados) y `estados_us.json` (contornos de estados, us-atlas 3.0.1).

## Abrir en local

El HTML carga los JSON con `fetch`, así que no funciona con doble clic (`file://`).

```bash
cd mockups && python3 -m http.server 8000   # abrir http://localhost:8000/dashboard_mockup.html
```

## Regenerar los datos

```bash
python scripts/preparar_datos_mockup.py [ruta/states-10m.json]
```

## Qué es real y qué es ilustrativo

Cada gráfico lleva una etiqueta **Real** o **Ilustrativo**. Los ilustrativos tienen borde punteado.

| Origen | Uso en el mockup |
| --- | --- |
| [agregado_mensual_aerolinea_aeropuerto.csv.gz](../../3-data-analyst-descriptivo/resultados/agregado_mensual_aerolinea_aeropuerto.csv.gz) (aerolínea × aeropuerto de llegada × mes) | K01, K03–K07, K10, K16, mapa, rankings, series mensuales y tablas. Todos responden a los filtros. |
| [frecuencias_columnas.csv.gz](../../1-data-administrator/resultados/diagnostico_132_meses/frecuencias_columnas.csv.gz) (totales 2011–2021) | Histograma por grupo de retraso, categoría de llegada, K12, K13, K09 y K20. No responden a los filtros. |
| [catalogos/grupo3](../catalogos/grupo3) | Coordenadas y ciudad (Master Coordinate), nombre del operador por tramo (L_CARRIER_HISTORY). |
| Ilustrativo | K04 por franja y día, festivos, severidad por año, K12 mensual, dispersión por aerolínea, K18, K17, K19, K21 y el rol origen o la entidad ruta (deshabilitados). |

Lo ilustrativo depende de los agregados de Data Engineering ([04 §4](../docs/04_requerimientos_dashboard.md#4-requerimientos-de-datos-agregados)).

## Conciliación sin filtros

| KPI | Mockup | [EDA](../../3-data-analyst-descriptivo/resultados/indicadores_contrato_K.csv) |
| --- | --- | --- |
| K03 | 81,83 % | 81,83 % |
| K04 | 18,17 % | 18,17 % |
| K05 | 1,93 % | 1,93 % |
| K06 | 0,23 % | 0,23 % |
| K07 | 80,05 % | 80,05 % |
| K09 | 4,07 min | 4,07 min |
| K10 | 61,14 min | 61,14 min |

N_R del agregado es 65.347.366, 345 más que el N_R del contrato v1.1 (65.347.021, OBS-01), porque el agregado no excluye las llegadas sin dato ni las claves repetidas. La diferencia no cambia ningún KPI a dos decimales.

## Notas de lectura

Estas notas no se repiten en pantalla. El tablero final las incluye como texto de ayuda.

- **Poblaciones.** Cada tarjeta indica su población entre paréntesis (B, R o S).
- **Exclusiones.** Los registros excluidos (8, 1 y 13) son los citados en la validación de K01. El tablero los toma de `elegible_b`.
- **K12 y K13 son aproximaciones históricas (OBS-04).** El mockup usa todas las salidas con DepDelay informado (82,33 % y 12,07 min). Los valores sobre la población S materializada están en el tablero y el catálogo: 82,34 % y 12,04 min.
- **Aerolíneas regionales.** Desde 2018 hay aerolíneas regionales que no reportan en esta fuente.
- **Códigos reutilizados.** Para EV, 9E, MQ, OH y YX se muestra el operador vigente en el último año del filtro.
- **WeatherDelay.** Es demora atribuida al clima, no una observación meteorológica. Las causas son autorreportadas y prorrateadas por BTS.
- **Código D.** Se contextualiza en 2020 según el documento 17, sin reclasificarlo.

## Limitaciones

- **K08.** El campo `arr_delay` del agregado solo suma minutos de vuelos retrasados (da K10), así que K08 no se muestra en esta versión.
- **Granularidad del filtro.** Las fechas se filtran por año. Con un aeropuerto elegido, las series pasan a ser anuales.
- **Rol del aeropuerto.** Solo hay aeropuerto de llegada.
- **Territorios.** PR, VI y los territorios del Pacífico quedan fuera de la proyección continental del mapa y se listan debajo.
- **K11.** Solo aparece sin filtros (38,0 min, precalculado).
- **Verificación.** La lógica de los KPIs, los tramos de aerolínea y el contenido de cada página se probaron en Node. El render en navegador no se revisó automáticamente.
