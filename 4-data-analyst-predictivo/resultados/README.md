# Modelado predictivo — Data Analyst 2

**Pregunta:** ¿se puede anticipar, con la programación del vuelo, si llegará con 15 minutos o más de retraso?
**Tarea:** clasificación binaria de `ArrDel15` (1 = retraso ≥ 15 min).
**Unidad de análisis:** vuelo doméstico operado en EE. UU. Se excluyen cancelados y desviados.
**Fuente:** BTS On-Time Reporting Carrier, 2011–2021, con 66,8 M de vuelos.

## 1. Preparación de variables (`scripts/03_build_features.py`)

Solo se usan variables **conocidas antes de la salida**:

| Grupo | Variables |
|---|---|
| Calendario | `Month`, `DayofMonth`, `DayOfWeek`, `week`, `dias_a_feriado` (distancia al feriado federal más cercano, tope 15) |
| Horario programado | `dep_hour`, `arr_hour`, `CRSElapsedTime` |
| Ruta | `Reporting_Airline`, `Origin`, `Dest`, `route`, `Distance` |
| Congestión programada | `origin_dep_hour_n`, `dest_arr_hour_n`, `origin_day_n` (vuelos programados en el aeropuerto ese día y hora) |
| Rotación de la aeronave | `tail_leg` (n.º de tramo del avión en el día), `tail_legs_day` |

Se **excluyeron por fuga de información** las variables que solo se conocen después de la salida o la llegada: `DepDelay`, `DepDel15`, `TaxiOut`, `TaxiIn`, `WheelsOff`, `WheelsOn`, `ArrTime`, `AirTime`, `ActualElapsedTime`, las causas de retraso y la información de *gate return*. Con ellas el modelo parecería casi perfecto, pero no serviría para anticipar nada.

Las aerolíneas, los aeropuertos y las rutas tienen demasiadas categorías para codificarlas una por una. Se usa **target encoding con validación cruzada interna**, ajustado solo con los datos de entrenamiento.

Se descartaron 186 vuelos sin horario programado completo; la mayoría estaban cancelados.

## 2. Diseño de la prueba (partición temporal)

| Partición | Años | Vuelos | % con retraso | Uso |
|---|---|---|---|---|
| Entrenamiento | 2011–2018 | 3.200.000 (400 mil por año, muestra aleatoria) | 18,9 % | Ajuste de los modelos |
| Validación | 2019 | 600.000 (muestra) | 19,1 % | Elección de hiperparámetros (máx. PR-AUC) y del umbral (máx. F1) |
| **Prueba** | **2021** | **5.878.219 (año completo)** | **17,2 %** | Evaluación final, no se usó para ninguna decisión |
| Robustez | 2020 | 4.399.575 (año completo) | 9,8 % | Comportamiento ante el choque COVID |

Las clases están desbalanceadas, así que se usó `class_weight="balanced"`. La métrica principal es la **PR-AUC**, porque la exactitud (*accuracy*) engaña con clases desbalanceadas: decir siempre "a tiempo" acierta el 83 %.

## 3. Modelos

| Id | Modelo | Hiperparámetros evaluados (elegido en **negrita**) | Entrenamiento |
|---|---|---|---|
| R0 | Referencia: siempre "a tiempo" | — | — |
| R1 | Referencia: regla histórica (tasa de retraso por aeropuerto de origen × hora) | suavizado k=50 | 0,5 s |
| M1 | Regresión logística | **alpha=1**, alpha=10 (sin diferencia) | 23 s |
| M2 | Random Forest (150 árboles, 1 M de muestras por árbol) | max_depth 14, **20** | 162 s |
| M3 | Gradient Boosting (HistGradientBoosting) | **max_leaf_nodes=31**, 127 | 137 s |

## 4. Resultados en prueba (2021, año completo)

| Modelo | ROC-AUC | PR-AUC | F1 | Precisión | Recall | Especificidad | Accuracy |
|---|---|---|---|---|---|---|---|
| R0 Siempre a tiempo | — | 0,172 | 0,000 | — | 0,000 | 1,000 | 0,828 |
| R1 Regla histórica | 0,613 | 0,236 | 0,325 | 0,210 | 0,712 | 0,445 | 0,491 |
| M1 Regresión logística | 0,637 | 0,259 | 0,339 | 0,239 | 0,587 | 0,611 | 0,607 |
| M2 Random Forest | 0,653 | 0,295 | 0,348 | 0,249 | 0,575 | 0,640 | 0,629 |
| **M3 Gradient Boosting** | **0,659** | **0,298** | **0,353** | **0,256** | 0,571 | **0,656** | **0,641** |

Archivos de detalle:

- Métricas: `metrics_test_2021.csv`, `metrics_valid_2019.csv`, `metrics_covid_2020.csv`
- Gráficos: `metrics_comparison_test_2021.png`, `roc_pr_test_2021.png`
- Registro de ajuste: `tuning_log.csv`

### Matrices de confusión (2021)

Están en `confusion_matrices_test_2021.png`. Para el modelo elegido (M3):

|  | Pred. a tiempo | Pred. retraso |
|---|---|---|
| **Real a tiempo** | 3.192.500 (VN) | 1.675.387 (FP) |
| **Real retraso** | 433.787 (FN) | 576.545 (VP) |

- Detecta el **57 % de los vuelos que se retrasan** (recall).
- De los vuelos que marca como riesgosos, el **25,6 % se retrasa**. Al azar sería el 17,2 %, así que es **1,5 veces mejor**.
- Marca como riesgo al 38 % de los vuelos.

## 5. Modelo elegido: **M3 — Gradient Boosting (HistGB)**

- Es el mejor en validación y se confirma en la prueba de 2021 en ROC-AUC, PR-AUC, F1, precisión y especificidad.
- Supera a la regla histórica en +0,046 de ROC-AUC y +0,062 de PR-AUC, y a la regresión logística en +0,022 y +0,039.
- Es el que mejor resiste 2020: ROC-AUC 0,603 frente a 0,592 de RF y 0,581 de la regresión logística.
- Es liviano (1 MB) y predice un millón de vuelos en unos 9 s. Random Forest pesa 51 MB, aun comprimido.
- Si el negocio necesita explicar cada predicción, la **regresión logística** es la alternativa interpretable, a costa de unos 0,04 puntos de PR-AUC.

**Variables más influyentes** (importancia por permutación, `feature_importance_M3.png`):

1. `tail_leg`: cuantos más tramos lleva el avión en el día, más retraso acumula. Es el efecto de propagación (*late aircraft*).
2. Distancia y duración programada.
3. Semana del año.
4. Hora de salida.
5. Aerolínea.
6. Congestión de llegadas en el destino.

**Sensibilidad** (`ablation_tail_features.csv`): `tail_leg` supone que la matrícula asignada al vuelo se conoce de antemano. Sin las dos variables de rotación, M3 baja apenas a ROC-AUC 0,652 y PR-AUC 0,292 en 2021, y sigue siendo el mejor. La conclusión no depende de ese supuesto.

## 6. Errores por segmento (M3, 2021)

Las tablas están en `segments_M3_*.csv`.

- **Por aerolínea:** el modelo rinde mejor en Southwest (WN), con ROC-AUC 0,70, y peor en Alaska (AS), con 0,58, y Endeavor (9E), con 0,60.
- **Por mes:** rinde mejor en verano (jun–ago, ROC-AUC 0,68–0,69) y peor en enero (0,58).
- **Problema de calibración:** el modelo se entrenó con una tasa de retraso de 19 %. En meses de baja demora de 2021 predice demasiados retrasos: en enero marca el 41 % de los vuelos cuando solo se retrasó el 10 %. En 2020 la caída de demanda empeora todo: ROC-AUC 0,60 y PR-AUC 0,14.

## 7. Conclusiones y limitaciones

- Con información disponible antes del vuelo, el retraso individual es **predecible solo de forma moderada**: ROC-AUC alrededor de 0,66. La mayor parte del retraso viene de factores del mismo día, como el clima, la congestión real del sistema aéreo (NAS) y los retrasos en cadena, que la programación no contiene.
- El modelo sirve más para **priorizar riesgo** (ordenar vuelos, rutas y franjas horarias) que para predecir con certeza cada vuelo. Según la curva precisión-recall, entre los vuelos de mayor riesgo (los que suman el 10 % de los retrasos) la precisión ronda 0,45, más del doble de la tasa base de 0,17.
- El desempeño se degrada cuando cambia el régimen de operación (2020). Hace falta monitorear la deriva y reentrenar.

## 8. Mejoras futuras

1. **Datos climatológicos** (NOAA, METAR) por aeropuerto y hora. El enunciado los menciona y es la mejora con más impacto esperado.
2. **Retraso del vuelo anterior del mismo avión**, disponible minutos antes de la salida. Para un modelo de corto plazo es la señal más fuerte.
3. Variables históricas móviles: tasa de retraso de los últimos 7 y 30 días por ruta y aeropuerto.
4. **Recalibrar las probabilidades** (Platt o isotónica) y fijar umbrales por temporada. Elegir el umbral según el costo real de un falso positivo frente a un falso negativo.
5. Entrenar con más datos y más iteraciones: HistGB llegó al tope de 600 iteraciones sin detenerse. Probar LightGBM o XGBoost.
6. Reentrenar con 2011–2019 más 2021 para operar, y monitorear la deriva mensualmente.

## 9. Reproducibilidad

Los pasos para reproducir todo están en el [README de la carpeta](../README.md#reproducción).

- Semilla: 42.
- Versiones, hiperparámetros, umbrales y todas las métricas quedan en `experiment.json`.
- Los modelos entrenados están en [`../modelos/`](../modelos/).
- Linaje de los datos: `manifest_on_time.csv` (filas y SHA-256 de cada zip mensual) y `validation_by_year.csv` (controles por año).
