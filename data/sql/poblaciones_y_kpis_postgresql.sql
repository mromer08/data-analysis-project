-- SQL de referencia: poblaciones B, R y S y KPIs del contrato (PostgreSQL, base bts_vuelos). Solo lectura.
-- Las poblaciones ya están materializadas como banderas en cada fila (curado.vuelo y dw.fact_vuelos):
--   B = elegible_b   R = elegible_r   S = elegible_s (propuesta del BI; su uso no implica aprobar K12–K22)
-- B se obtiene SIEMPRE con la bandera, nunca restando conteos de motivos: una fila puede acumular varios motivos.
-- Conteos de control 2011–2021: total 66.794.677 | B 66.794.655 | R 65.347.021 | S 65.502.198.
-- Para el tablero conviene usar los agregados (dw.agg_ruta_mensual), que guardan n_b, n_r, n_s, etc. por mes y son
-- idénticos al detalle (TC17 y auditoría independiente).

-- 1) Poblaciones globales desde el detalle (recorre fact_vuelos completo: 13 GB; usar solo para conciliar)
SELECT count(*)                          AS total,
       count(*) FILTER (WHERE elegible_b) AS n_b,
       count(*) FILTER (WHERE elegible_r) AS n_r,
       count(*) FILTER (WHERE elegible_s) AS n_s
FROM dw.fact_vuelos;

-- 2) Poblaciones por periodo desde los agregados (instantáneo; mismo resultado que el detalle)
SELECT mes_key / 100 AS periodo, sum(n_filas) AS total, sum(n_b) AS n_b, sum(n_r) AS n_r, sum(n_s) AS n_s
FROM dw.agg_ruta_mensual GROUP BY 1 ORDER BY 1;

-- 3) Un periodo desde el detalle (lee una sola partición gracias al rango de vuelo_id)
SELECT count(*) FILTER (WHERE elegible_b) AS n_b, count(*) FILTER (WHERE elegible_r) AS n_r, count(*) FILTER (WHERE elegible_s) AS n_s
FROM dw.fact_vuelos WHERE vuelo_id BETWEEN 201907 * 10000000::bigint AND 201907 * 10000000::bigint + 9999999;

-- 4) Motivos de exclusión: conteos por motivo (SE SUPERPONEN; no se suman) y conciliación por fila
SELECT m AS motivo, count(*) AS filas
FROM dw.fact_vuelos f, unnest(f.motivos_exclusion) m
WHERE f.vuelo_id BETWEEN 201705 * 10000000::bigint AND 201705 * 10000000::bigint + 9999999
GROUP BY 1 ORDER BY 2 DESC;
--    N − N_B = filas con al menos un motivo de B (no la suma de motivos):
SELECT sum(n_filas) - sum(n_b) AS fuera_de_b, sum(n_b) - sum(n_r) AS b_fuera_de_r FROM dw.agg_ruta_mensual;   -- 22 y 1.447.634

-- 5) KPIs aprobados K01–K11 (contrato 1.1) como cociente de sumas sobre los agregados; denominador cero -> NULL
SELECT sum(n_b)                                                         AS k01_volumen_b,
       sum(n_r)                                                         AS k02_llegadas_r,
       round(100.0 * sum(n_p) / nullif(sum(n_r), 0), 2)                 AS k03_puntualidad_llegada_pct,   -- N_P / N_R
       round(100.0 * sum(n_t) / nullif(sum(n_r), 0), 2)                 AS k04_llegadas_retrasadas_pct,   -- N_T / N_R
       round(100.0 * sum(n_cancelados) / nullif(sum(n_b), 0), 2)        AS k05_cancelaciones_pct,         -- cancelados de B / N_B
       round(100.0 * sum(n_desviados) / nullif(sum(n_b), 0), 2)         AS k06_desvios_pct,               -- desviados de B / N_B
       round(100.0 * sum(n_p) / nullif(sum(n_b), 0), 2)                 AS k07_cumplimiento_programado_pct, -- N_P / N_B
       round(sum(sum_retraso_llegada_min)::numeric / nullif(sum(n_r), 0), 2) AS k08_demora_media_min,     -- ArrDelayMinutes en R / N_R
       round(sum(sum_retraso_llegada)::numeric / nullif(sum(n_r), 0), 2)     AS k09_diferencia_media_min, -- ArrDelay en R / N_R
       round(sum(sum_retraso_retrasados)::numeric / nullif(sum(n_t), 0), 2)  AS k10_severidad_media_min   -- ArrDelay retrasados / N_T
FROM dw.agg_ruta_mensual
WHERE mes_key BETWEEN 20190101 AND 20191231;                           -- cualquier filtro por mes, aerolínea o ruta
--    K11 (mediana) no es aditiva: se lee de dw.agg_mediana en sus niveles precalculados
SELECT nivel, clave_nivel, periodo, mediana_retraso_retrasados AS k11_mediana_min, n_t FROM dw.agg_mediana WHERE nivel IN ('total', 'anio') ORDER BY 1, 3;

-- 6) KPIs que usan la población S (PROPUESTOS, pendientes de aceptación del equipo): K12 y K13
SELECT sum(n_s) AS n_s, round(100.0 * sum(n_s_puntual) / nullif(sum(n_s), 0), 2) AS k12_puntualidad_salida_pct_propuesto,
       round(sum(sum_retraso_salida_min)::numeric / nullif(sum(n_s), 0), 2)       AS k13_demora_media_salida_min_propuesto
FROM dw.agg_ruta_mensual;

-- 7) Conciliación detalle = agregados por periodo (TC17), con las tres poblaciones (recorre fact_vuelos completo)
WITH d AS (SELECT periodo, count(*) FILTER (WHERE elegible_b) b, count(*) FILTER (WHERE elegible_r) r, count(*) FILTER (WHERE elegible_s) s
           FROM dw.fact_vuelos GROUP BY 1),
     a AS (SELECT mes_key / 100 AS periodo, sum(n_b) b, sum(n_r) r, sum(n_s) s FROM dw.agg_ruta_mensual GROUP BY 1)
SELECT count(*) AS periodos, count(*) FILTER (WHERE d.b = a.b AND d.r = a.r AND d.s = a.s) AS periodos_iguales
FROM d FULL JOIN a USING (periodo);
