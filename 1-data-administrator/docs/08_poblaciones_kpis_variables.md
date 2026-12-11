# Contrato de poblaciones, indicadores y variables comunes

**Versión:** 1.0. **Unidad:** registro de operación reportada con identidad y procedencia documentadas.

## Poblaciones y elegibilidad

**B** reúne registros sin duplicación exacta contabilizada, con identidad conciliada, fecha válida y estados 0/1 no contradictorios. Un registro cancelado o desviado puede pertenecer a B. La falta de una medida real de llegada no lo transforma en puntual.

**R** es el subconjunto de B con `Cancelled = 0` y `Diverted = 0`, y con `ArrDelay`, `ArrDelayMinutes` y `ArrDel15` presentes y coherentes. Debe verificarse `ArrDelayMinutes = max(ArrDelay, 0)` y `ArrDel15 = 1` si y solo si `ArrDelay >= 15`.

La pertenencia de las ocho filas de las cuatro claves repetidas del histórico y de las identidades incompletas debe resolverse con su evidencia. Mientras la identidad permanezca no conciliada, el registro conserva ese estado de revisión y no se certifica su pertenencia definitiva a B/R. El identificador técnico conserva su trazabilidad en todo momento.

Las banderas de exclusión no se suman como causas disjuntas: una fila puede incumplir varias condiciones. El conteo de casos afectados utiliza referencias únicas y mantiene el detalle de todos los motivos. Las poblaciones B/R todavía no fueron materializadas en los resultados adjuntos; `regular` en `estados_vuelo.csv` no equivale automáticamente a R.

## Diccionario de indicadores

Se define `N_B = COUNT(B)`, `N_R = COUNT(R)`, `N_P = COUNT(R con ArrDelay < 15)` y `N_T = COUNT(R con ArrDelay >= 15)`.

| ID | Indicador | Fórmula | Unidad y población |
| --- | --- | --- | --- |
| K01 | Volumen programado evaluable | N_B | Registros de B. |
| K02 | Llegadas evaluables | N_R | Registros de R. |
| K03 | Puntualidad de llegada | 100 × N_P / N_R | Porcentaje de R. |
| K04 | Llegadas retrasadas | 100 × N_T / N_R | Porcentaje de R. |
| K05 | Cancelaciones | 100 × COUNT(B con Cancelled=1) / N_B | Porcentaje de B. |
| K06 | Desvíos programados | 100 × COUNT(B con Diverted=1) / N_B | Porcentaje de B. |
| K07 | Cumplimiento puntual programado | 100 × N_P / N_B | Complemento sobre B; distinto de K03. |
| K08 | Demora media no negativa | SUM(ArrDelayMinutes en R) / N_R | Minutos por llegada evaluable. |
| K09 | Diferencia media con signo | SUM(ArrDelay en R) / N_R | Minutos con signo por llegada evaluable. |
| K10 | Severidad media de retrasados | SUM(ArrDelay en R con ArrDelay>=15) / N_T | Minutos por llegada retrasada. |
| K11 | Severidad mediana de retrasados | Mediana de ArrDelay en R con ArrDelay>=15 | Minutos; cálculo sobre la población pertinente. |

Un denominador cero devuelve NULL. K03 y K04 suman 100 cuando R tiene registros. Las tasas se consolidan mediante suma de numeradores y denominadores, sin promediar porcentajes mensuales. Las medianas se recalculan; no se promedian medianas de grupos.

Las salidas muestran fecha, filtros, versión de reglas, denominador, volumen y registros no evaluables. Los roles origen y destino se mantienen diferenciados para no duplicar vuelos. Los rankings utilizan un mínimo visible y adecuado al segmento; el parámetro definitivo permanece pendiente del diseño de BI y no se extrapola un mínimo del histórico a rutas o meses.

## Variables derivadas

| Variable | Definición |
| --- | --- |
| estado_vuelo | regular: 0/0; cancelado: 1/0; desviado: 0/1; contradictorio: 1/1; no_determinado: ausencias o dominio inválido en Cancelled/Diverted. |
| categoria_retraso | En R: anticipado si ArrDelay<0; puntual_sin_anticipacion si 0<=ArrDelay<15; retrasado si ArrDelay>=15. Fuera de R: no_evaluable. |
| severidad_retraso | Entre retrasados: 15<=ArrDelay<60; 60<=ArrDelay<180; ArrDelay>=180. No se confunde con la etiqueta binaria ni con una regla de exclusión. |
| retraso_total | ArrDelayMinutes sobre R; demora final no negativa de llegada. Fuera de R: NULL. No suma salida y llegada. |
| retraso_total_causas | Suma de causas únicamente donde existe información suficiente y comparable. No equivale automáticamente a retraso_total. |
| indicador_puntualidad | En R: 1 si ArrDelay<15 y 0 si ArrDelay>=15. Fuera de R: NULL. Las anticipaciones tienen valor 1. |
| semana_iso / anio_iso | Semana y año ISO derivados de FlightDate y conservados conjuntamente. |
| trimestre | Trimestre calendario derivado de FlightDate, contrastado con Quarter. |
| es_fin_de_semana | Indicador derivado del calendario de FlightDate; sábado y domingo. |
| es_dia_festivo | Calendario federal histórico con fecha nominal y observada diferenciadas como diseño documental. Su materialización queda pendiente de catálogo, cobertura y validación de reglas temporales. Sin catálogo válido no se asigna falso por defecto. |
| elegible_B / elegible_R | Resultado de las condiciones de cada población, acompañado de motivos de exclusión o revisión. |

Los horarios programados y reales se conservan con su valor de origen. La transformación de 2400 requiere desplazamiento de día cuando corresponda. La reconstrucción UTC depende de fecha, aeropuerto, zona IANA, horario estacional y resolución de ambigüedades de llegada.

## Causas y comparación temporal

La cuota de una causa se calcula sobre la suma de minutos atribuidos a causas en una población con información suficiente. No se sustituye ese denominador por la demora total sin una definición diferenciada. Un faltante de causa no se convierte automáticamente en cero.

La base general conserva 2011–2021. La comparación 2011–2019 frente a 2020–2021 mantiene visibles volumen y cobertura. La cifra de puntualidad comunicada por un análisis particular no se adopta como K03 hasta conciliar su fórmula y población con este contrato.

La materialización de variables, el recálculo de KPIs y la aceptación del dashboard se incorporarán con sus SQL, conteos y resultados. Los perfiles numéricos históricos adjuntos no se reinterpretan retroactivamente como resultados de B/R.
