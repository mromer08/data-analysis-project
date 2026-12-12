# Registro de validación con stakeholders

**Responde a:** "Hace pruebas de validación con stakeholders (en este caso con compañeros)" del enunciado.
**Responsable:** Fernando Rodriguez, BI Analyst.

Registra lo que realmente ocurrió en cada revisión. El guion, los casos y los criterios están en [05 §3](05_criterios_aceptacion.md#3-validación-con-stakeholders). Las filas pendientes no tienen resultado hasta que la revisión se haga.

**Tablero para las revisiones:** https://datastudio.google.com/reporting/cbbd36d6-857a-4ca6-b3c1-1fbeaeed915d ([looker/](../looker/README.md)).

## 1. Sesiones

| Fecha | Stakeholder | Rol | Material revisado | Casos | Resultado |
| --- | --- | --- | --- | --- | --- |
| 2026-12-11 | Luis Monterroso | Data Analyst predictivo | KPIs K01–K11 ([03 §1](03_kpis_y_variables.md#1-validación-de-k01k11-documentados-por-manuel)), población R y variables de calendario | TC01, TC09 | Parcial: R y calendario conformes, una observación (OBS-01). Prueba completa pendiente del SQL y el tablero |
| Pendiente | Manuel | Data Administrator | Poblaciones B/R, fórmulas K01–K11, exclusiones y trazabilidad; [mockup](../mockups/README.md) | CA01–CA06, CA10 | — |
| Pendiente | Mariano | Data Engineering | Modelo físico, claves, cargas y agregados | TC13–TC17 | Sesión pendiente. Evidencia entregada (2026-12-11): [validacion_TC13_TC17.txt](../../data/conciliacion/validacion_TC13_TC17.txt) con TC13–TC17 en verde y la [guía de consumo BI](../../data/documentacion/guia_consumo_bi.md) |
| Pendiente | Arturo Monterroso | Data Analyst descriptivo | Coherencia con el EDA; [mockup](../mockups/README.md) | TC01–TC04, TC10 | — |

## 2. Observaciones

| ID | Fecha | Quién | Afecta | Observación | Verificación BI | Decisión | Cambios | Estado |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| OBS-01 | 2026-12-11 | Luis Monterroso | K02, TC01 | K02 usaba N_R = 65.347.026, valor sin las exclusiones de la v1.1. Con el contrato v1.1, R = 65.347.021 porque se excluyen las claves repetidas, la clave incompleta y los 13 vuelos cancelados y desviados a la vez | Confirmado en [especificacion_datos_modelado.md](../../4-data-analyst-predictivo/docs/especificacion_datos_modelado.md) (R v1.1 = 65.347.021, verificado sobre 132 meses). Precisión: los 13 estados 1/1 salen de B, pero nunca estuvieron en R (R exige Cancelled=0). Los 5 registros salen de las claves repetidas y la clave incompleta. Ninguna tasa cambia a dos decimales | Adoptar 65.347.021 como valor oficial de K02. El valor del EDA queda como referencia de contraste. N_B v1.1 se toma del SQL, sin restar motivos | [03 §1](03_kpis_y_variables.md#1-validación-de-k01k11-documentados-por-manuel) (K01, K02 y corrección de la cita del 65.347.019), [catalogo_kpis.csv](../metadatos/catalogo_kpis.csv), [05](05_criterios_aceptacion.md) (TC01 y tabla de stakeholders), [mockups/README.md](../mockups/README.md) | Cerrada |
| OBS-02 | 2026-12-11 | Manuel (solicitud de Luis Monterroso) | P14 | Se solicita el desempeño mínimo y el peso de cada tipo de error para ajustar el umbral de alerta. | Revisión documental del Data Administrator. Las métricas publicadas de M3 reflejan un umbral elegido por F1. | Recall mínimo de 60 % en 2021. Una omisión pesa como tres falsas alertas. Luis ajusta el umbral en 2019 con ese costo ponderado y reporta el resultado de 2021 y la robustez en 2020. | [Criterio operativo P14](../../1-data-administrator/docs/09_contratos_analiticos.md#criterio-operativo-p14) y [estado de P14](../../1-data-administrator/docs/15_pendientes_dependencias.md). Reevaluación del predictivo (2026-12-11): [informe §5](../../4-data-analyst-predictivo/resultados/README.md#5-umbral-operativo-p14-scripts06_umbral_p14py), [p14_umbral_metricas.csv](../../4-data-analyst-predictivo/resultados/p14_umbral_metricas.csv) y `scripts/06_umbral_p14.py`, sobre la población `elegible_R` con horario completo (65.347.019). | Cerrada. Umbral elegido en 2019 (M3: 0,513) y congelado. **Incumplimiento en 2021:** ningún modelo llega al 60 % de recall; M3 detecta el 52,1 % con el menor costo ponderado (0,497). En 2020, M3 tiene un recall de 53,5 % |
| OBS-03 | 2026-12-11 | Manuel | K01, K02, K06, K07, K09, K11 y TC01 | Se revisaron las observaciones de BI a K01–K11. Los 66.794.677 de K01 corresponden al histórico fuente. TC01 atribuye las diferencias a P02 y la población B también excluye el estado compuesto de P03. | Revisión del Data Administrator con [OBS-01](#2-observaciones), el checklist y el contrato. Falta conciliar contra SQL. | Ratificar las fórmulas K01–K11 y los ajustes de presentación de BI. Identificar el total fuente como referencia en K01 y conciliar `N_B` con `elegible_b`. Mantener 65.347.021 para el control de K02. Mostrar el denominador de las tasas y K11 en los niveles precalculados. | El [contrato de poblaciones](../../1-data-administrator/docs/08_poblaciones_kpis_variables.md) incorpora la referencia. BI debe alinear la etiqueta de K01 y el alcance de exclusiones de [TC01](05_criterios_aceptacion.md#2-casos-de-prueba). | Revisión documental realizada. **Ajuste de BI hecho (2026-12-11):** K01 = 66.794.655 (`elegible_b`) con 66.794.677 como total fuente de referencia en [03 §1](03_kpis_y_variables.md#1-validación-de-k01k11-documentados-por-manuel), [catalogo_kpis.csv](../metadatos/catalogo_kpis.csv) y [TC01](05_criterios_aceptacion.md#2-casos-de-prueba). Conciliado contra los agregados de Data Engineering (TC17: 132 meses iguales, N_B = 66.794.655) y contra `v_kpi_global` en [looker/](../looker/README.md). TC01 sobre el tablero publicado, pendiente. |
| OBS-04 | 2026-12-11 | Manuel | S, K12–K22, CA01, CA04 | El [diccionario del modelo](../modelo/diccionario_modelo.csv) resume `elegible_s` con `DepDelay` y `DepDel15`. La definición completa de BI también exige `DepDelayMinutes`. Las tarjetas K12 y K13 de la maqueta usan frecuencias de salida como aproximación de S. | Revisión documental del Data Administrator. La coherencia de las tres medidas coincide con Q06. Falta verificar S y los KPIs contra SQL. | Aceptar S y las definiciones K12–K22 para validación técnica. Exigir la terna completa y coherente en S, incluidos los desviados que la cumplan. Identificar K12 y K13 de la maqueta como aproximaciones históricas hasta disponer del cálculo SQL sobre S. | [Definición de S](../../1-data-administrator/docs/08_poblaciones_kpis_variables.md#definición-de-s) y [registro común](../../1-data-administrator/docs/18_registro_definiciones_comunes.md) actualizados. BI debe alinear el diccionario y la rotulación de la [maqueta](../mockups/README.md). | Definiciones registradas. Ajuste de BI, materialización y prueba SQL pendientes. |

## 3. Aceptación final

| Stakeholder | Aprobación | Fecha | Limitaciones aceptadas |
| --- | --- | --- | --- |
| Manuel | Pendiente | — | — |
| Mariano | Pendiente | — | — |
| Arturo Monterroso | Pendiente | — | — |
| Luis Monterroso | Pendiente (validación parcial) | — | — |

**Regla de cierre ([05](05_criterios_aceptacion.md)):** la aceptación requiere todos los TC en verde, o una limitación documentada y aprobada.
