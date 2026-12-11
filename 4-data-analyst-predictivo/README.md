# Entrega del Data Analyst predictivo

**Proyecto:** análisis de vuelos BTS, Grupo 3.
**Responsable:** Luis Monterroso, Data Analyst 2 – Predictivo.
**Fases CRISP-DM:** Modeling (*Construir el modelo*) y Evaluation (*Evaluar el modelo*).
**Fecha:** 10 de diciembre de 2026.

Modelo que anticipa, con la programación del vuelo, si un vuelo llegará con 15 minutos o más de retraso (`ArrDel15`). Usa los 132 archivos mensuales de BTS *Reporting Carrier On-Time Performance* (2011–2021, **66 794 677 registros**). Se comparan tres modelos y dos referencias, con partición temporal. Los datos no se versionan en este repositorio: los scripts los descargan y preparan.

## Contenido

| Ruta | Contenido |
| --- | --- |
| [resultados/README.md](resultados/README.md) | **Informe de modelado:** variables, diseño de la prueba, métricas, matrices de confusión, modelo elegido, errores por segmento, conclusiones y mejoras futuras. |
| [resultados/](resultados/) | Métricas por partición (CSV), matrices de confusión, curvas ROC y PR, comparación de métricas, importancia de variables, segmentos, ablación y `experiment.json` (versiones, hiperparámetros, umbrales y todas las métricas). |
| [modelos/](modelos/) | Los tres modelos entrenados (`joblib`): M1 regresión logística, M2 Random Forest y M3 Gradient Boosting (elegido). |
| [docs/especificacion_datos_modelado.md](docs/especificacion_datos_modelado.md) | Especificación de datos para el ETL: columnas, 18 predictores, fórmulas de las variables derivadas, filtros, conteos de control por año y particiones. |
| [docs/respuesta_checklist_predictivo.md](docs/respuesta_checklist_predictivo.md) | Respuesta a los 16 puntos pedidos al rol predictivo: objetivo, momento de la predicción, disponibilidad de cada predictor, tratamiento de 2020, fuentes externas, unidades y recursos. |
| [docs/columnas_seleccionadas.csv](docs/columnas_seleccionadas.csv) | Las 48 columnas seleccionadas, con categoría BTS, tipo, uso en el modelo y clasificación (predictor, etiqueta, validación de población, procedencia). |
| [scripts/](scripts/) | Pipeline completo, del 00 al 05 (ver *Reproducción*). |

## Resultado principal

Prueba sobre **2021 completo** (5 878 219 vuelos, 17,2 % con retraso). Umbrales e hiperparámetros elegidos en validación 2019.

| Modelo | ROC-AUC | PR-AUC | F1 | Precisión | Recall |
| --- | --- | --- | --- | --- | --- |
| R1 Regla histórica (origen × hora) | 0,613 | 0,236 | 0,325 | 0,210 | 0,712 |
| M1 Regresión logística | 0,637 | 0,259 | 0,339 | 0,239 | 0,587 |
| M2 Random Forest | 0,653 | 0,295 | 0,348 | 0,249 | 0,575 |
| **M3 Gradient Boosting** | **0,659** | **0,298** | **0,353** | **0,256** | 0,571 |

**Modelo elegido: M3.** Es el mejor en validación y en prueba, el que mejor resiste 2020 (ROC-AUC 0,603) y el más liviano de los dos modelos de árboles. Con información disponible antes del vuelo, el retraso individual es predecible solo de forma moderada: el modelo sirve para **priorizar riesgo**, no para predecir con certeza cada vuelo. El detalle está en el [informe](resultados/README.md).

## Correspondencia con el contrato del Data Administrator

Según [08_poblaciones_kpis_variables.md](../1-data-administrator/docs/08_poblaciones_kpis_variables.md) y [15_pendientes_dependencias.md](../1-data-administrator/docs/15_pendientes_dependencias.md):

- **Población (contrato v1.1):** la correcta para el modelo es **R con horario programado completo**, 65 347 019 registros. La usada en esta versión tiene 65 347 023: incluye 4 filas de claves repetidas que el contrato excluye (P02) y no incluye 2 registros de R sin horario. Solo una de esas filas cayó en la muestra de entrenamiento, que tiene 3,2 millones de filas. **Validación, prueba y robustez no tienen ninguna**, así que sus métricas ya corresponden a la población del contrato. La próxima corrida filtrará con `elegible_R`.
- **P12, lista predictiva y horizonte:** cubierto por `docs/columnas_seleccionadas.csv` y `docs/respuesta_checklist_predictivo.md` (§3: predicción el día del vuelo, antes de la salida programada).
- **P13, particiones y preprocesamiento:** cubierto por `docs/especificacion_datos_modelado.md` (§3) y el informe. 2020 no entra en entrenamiento, validación ni prueba principal; se usa solo como prueba de robustez.
- **P14, evaluación y selección:** referencias R0 y R1, tres candidatos, matrices de confusión, métricas por período y segmento, y umbral elegido en validación. **Falta el criterio de éxito operativo**, que depende de que el equipo de negocio defina qué desempeño es aceptable y cuánto cuesta cada tipo de error.
- **Festivos (P08):** `dias_a_feriado` usa las fechas **observadas** del calendario federal (`pandas USFederalHolidayCalendar`), igual que `es_dia_festivo` del contrato. Esto incluye el 31/12/2021 (Año Nuevo de 2022) y el 18/06/2021 (Juneteenth).
- **Nombres:** la variable `week` del modelo equivale a `semana_iso` del contrato.

## Reproducción

Requiere Python 3.14. El pipeline completo tarda unos 30 minutos en una laptop con 32 GB de RAM, más la descarga.

```bash
pip install -r requirements.txt

# Carpeta de datos: por defecto 4-data-analyst-predictivo/datos/ (ignorada por git).
# Para usar otra:  export PRED_DATOS=/ruta/a/datos   (PowerShell: $env:PRED_DATOS = "D:\ruta\a\datos")

python scripts/00_download_bts.py        # 132 zips de TranStats (~3,1 GB)
python scripts/01_extract_to_parquet.py  # 48 columnas -> Parquet por año, manifiesto con SHA-256 (~4 min)
python scripts/02_validate_parquet.py    # controles por año y conciliación con el resumen oficial
python scripts/03_build_features.py      # variables y particiones (~3 min)
python scripts/04_train_models.py        # 3 modelos + 2 referencias, métricas y gráficos (~17 min)
python scripts/05_ablation_and_plots.py  # sensibilidad sin las variables de rotación del avión
```

Con `SMOKE=1`, el script 04 hace una prueba rápida (menos de un minuto) con muestras pequeñas y escribe en `modelos_smoke/` y `resultados_smoke/`, también ignoradas por git.

Los modelos se cargan con `joblib.load("modelos/M3_gradient_boosting.joblib")` y necesitan la misma versión de scikit-learn. Reciben un `DataFrame` con las 18 columnas de `resultados/features_meta.json`.

## Limitaciones

Desde 2018 la fuente no incluye entre 5 y 10 aerolíneas regionales que sí aparecen en el resumen oficial; 2011–2017 concilia exactamente. `tail_leg` usa la matrícula que BTS publica, que es la del avión que efectivamente voló; sin esa variable el ROC-AUC baja de 0,659 a 0,652. El modelo está mal calibrado en meses de baja demora: en enero de 2021 marca el 41 % de los vuelos cuando solo se retrasó el 10 %. No usa datos meteorológicos.
