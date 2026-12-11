# Registro de validación con stakeholders

**Responde a:** "Hace pruebas de validación con stakeholders (en este caso con compañeros)" del enunciado.
**Responsable:** Fernando Rodriguez, BI Analyst.

Registra lo que realmente ocurrió en cada revisión. El guion, los casos y los criterios están en [05 §3](05_criterios_aceptacion.md#3-validación-con-stakeholders). Las filas pendientes no tienen resultado hasta que la revisión se haga.

## 1. Sesiones

| Fecha | Stakeholder | Rol | Material revisado | Casos | Resultado |
| --- | --- | --- | --- | --- | --- |
| 2026-12-11 | Luis Monterroso | Data Analyst predictivo | KPIs K01–K11 ([03 §1](03_kpis_y_variables.md#1-validación-de-k01k11-documentados-por-manuel)), población R y variables de calendario | TC01, TC09 | Parcial: R y calendario conformes, una observación (OBS-01). Prueba completa pendiente del SQL y el tablero |
| Pendiente | Manuel | Data Administrator | Poblaciones B/R, fórmulas K01–K11, exclusiones y trazabilidad; [mockup](../mockups/README.md) | CA01–CA06, CA10 | — |
| Pendiente | Mariano | Data Engineering | Modelo físico, claves, cargas y agregados | TC13–TC17 | — |
| Pendiente | Arturo Monterroso | Data Analyst descriptivo | Coherencia con el EDA; [mockup](../mockups/README.md) | TC01–TC04, TC10 | — |

## 2. Observaciones

| ID | Fecha | Quién | Afecta | Observación | Verificación BI | Decisión | Cambios | Estado |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| OBS-01 | 2026-12-11 | Luis Monterroso | K02, TC01 | K02 usaba N_R = 65.347.026, valor sin las exclusiones de la v1.1. Con el contrato v1.1, R = 65.347.021 porque se excluyen las claves repetidas, la clave incompleta y los 13 vuelos cancelados y desviados a la vez | Confirmado en [especificacion_datos_modelado.md](../../4-data-analyst-predictivo/docs/especificacion_datos_modelado.md) (R v1.1 = 65.347.021, verificado sobre 132 meses). Precisión: los 13 estados 1/1 salen de B, pero nunca estuvieron en R (R exige Cancelled=0). Los 5 registros salen de las claves repetidas y la clave incompleta. Ninguna tasa cambia a dos decimales | Adoptar 65.347.021 como valor oficial de K02. El valor del EDA queda como referencia de contraste. N_B v1.1 se toma del SQL, sin restar motivos | [03 §1](03_kpis_y_variables.md#1-validación-de-k01k11-documentados-por-manuel) (K01, K02 y corrección de la cita del 65.347.019), [catalogo_kpis.csv](../metadatos/catalogo_kpis.csv), [05](05_criterios_aceptacion.md) (TC01 y tabla de stakeholders), [mockups/README.md](../mockups/README.md) | Cerrada |

## 3. Aceptación final

| Stakeholder | Aprobación | Fecha | Limitaciones aceptadas |
| --- | --- | --- | --- |
| Manuel | Pendiente | — | — |
| Mariano | Pendiente | — | — |
| Arturo Monterroso | Pendiente | — | — |
| Luis Monterroso | Pendiente (validación parcial) | — | — |

**Regla de cierre ([05](05_criterios_aceptacion.md)):** la aceptación requiere todos los TC en verde, o una limitación documentada y aprobada.
