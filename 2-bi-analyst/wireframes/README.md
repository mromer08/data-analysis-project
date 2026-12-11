# Wireframes del dashboard

**Herramienta:** Looker Studio. **Lienzo:** 1366 × 900 px por página.

Cada página es un esquema en texto. Indica qué gráfico va en cada lugar, qué indicador muestra y de qué fuente sale. Los colores y la tipografía se definen al construir el tablero.

## Encabezado común (todas las páginas)

```
┌────────────────────────────────────────────────────────────────────────────────────┐
│ VUELOS EE. UU. 2011–2021 · BTS        [Resumen][Aerolíneas][Mapa][Distribución]    │
│                                       [Prog. vs real][Rankings][Causas y estados]  │
├────────────────────────────────────────────────────────────────────────────────────┤
│ Fecha [2011-01 ▸ 2021-12]  Período [Todos ▾]  Aerolínea [Todas ▾]                  │
│ Origen [Todos ▾]  Destino [Todos ▾]                                    [Restablecer]│
└────────────────────────────────────────────────────────────────────────────────────┘
```

## Pie común

```
Fuente: BTS TranStats, Reporting Carrier On-Time Performance · version_datos · reglas 1.1 · publicado AAAA-MM-DD
Puntualidad = llegada con menos de 15 min de retraso. Población indicada en cada gráfico (B, R o S).
```

## Páginas

| # | Página | Objetivo | Requisito del enunciado |
| --- | --- | --- | --- |
| 1 | [Resumen](pagina_01_resumen.md) | O1–O4 | Vista general y filtros |
| 2 | [Puntualidad por aerolínea](pagina_02_aerolineas.md) | O1 | KPI de puntualidad por aerolínea |
| 3 | [Mapa de aeropuertos](pagina_03_mapa.md) | O2 | Mapa geográfico por aeropuerto |
| 4 | [Distribución de retrasos](pagina_04_distribucion.md) | O2, O3 | Distribución de retrasos |
| 5 | [Programado vs real](pagina_05_programado_real.md) | O1, O3 | Comparación programada vs real |
| 6 | [Rankings](pagina_06_rankings.md) | O1, O2 | Ranking de aerolíneas y aeropuertos |
| 7 | [Causas, cancelaciones y desvíos](pagina_07_causas_estados.md) | O4 | Complemento (causas y estados) |

## Convenciones

- Una tarjeta KPI muestra el valor, el denominador ("de N vuelos") y la variación contra el mismo período del año anterior.
- Las tasas usan formato porcentual con 1 decimal en pantalla. La aceptación se mide con 2 decimales.
- Escala secuencial para tasas de retraso. Escala divergente centrada en 0 para K09, K18 y K19.
- Un valor NULL se muestra como "—", nunca como 0.
- Las fuentes de datos son las de [04 §4](../docs/04_requerimientos_dashboard.md#4-requerimientos-de-datos-agregados).
