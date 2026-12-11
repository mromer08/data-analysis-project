-- SQL de referencia para los archivos Parquet (DuckDB, sin PostgreSQL). Ejecutar desde la carpeta raíz de Data_Engineering_Datos_Consumo
-- (en Data_Engineering_Grupo_3.zip los agregados están en datos/modelo_dimensional/agregados/ en lugar de datos/bi/agregados/).
-- Nombres de las banderas: descriptivo elegible_b / elegible_r / elegible_s_propuesta_bi;
-- predictivo elegible_B / elegible_R (sin S); fact_vuelos elegible_b / elegible_r / elegible_s.
-- B se calcula SIEMPRE con la bandera (los motivos de exclusión se superponen y no se restan).

-- 1) Poblaciones globales y por periodo desde el descriptivo (control: B 66.794.655, R 65.347.021, S 65.502.198)
SELECT periodo, count(*) AS total, count(*) FILTER (WHERE elegible_b) AS n_b, count(*) FILTER (WHERE elegible_r) AS n_r,
       count(*) FILTER (WHERE elegible_s_propuesta_bi) AS n_s
FROM read_parquet('datos/descriptivo/**/*.parquet') GROUP BY ROLLUP (periodo) ORDER BY periodo NULLS LAST;

-- 2) Población del modelo predictivo: R con horario programado completo (control: 65.347.019)
SELECT count(*) FILTER (WHERE "elegible_R") AS n_r, count(*) FILTER (WHERE "elegible_R" AND horario_programado_completo) AS n_r_horario_completo
FROM read_parquet('datos/predictivo/**/*.parquet');

-- 3) Motivos (se superponen): conteo por motivo y filas fuera de B
SELECT m AS motivo, count(*) FROM (SELECT unnest(motivos_exclusion) AS m FROM read_parquet('datos/descriptivo/**/*.parquet')) GROUP BY 1 ORDER BY 2 DESC;
SELECT count(*) FILTER (WHERE NOT elegible_b) AS fuera_de_b FROM read_parquet('datos/descriptivo/**/*.parquet');   -- 22

-- 4) K01–K10 desde el detalle (mismas fórmulas que el contrato) para un filtro cualquiera
SELECT count(*) FILTER (WHERE elegible_b) AS k01, count(*) FILTER (WHERE elegible_r) AS k02,
       round(100.0 * count(*) FILTER (WHERE elegible_r AND arr_delay < 15) / count(*) FILTER (WHERE elegible_r), 2) AS k03,
       round(100.0 * count(*) FILTER (WHERE elegible_r AND arr_delay >= 15) / count(*) FILTER (WHERE elegible_r), 2) AS k04,
       round(100.0 * count(*) FILTER (WHERE elegible_b AND cancelled = 1) / count(*) FILTER (WHERE elegible_b), 2) AS k05,
       round(100.0 * count(*) FILTER (WHERE elegible_b AND diverted = 1) / count(*) FILTER (WHERE elegible_b), 2) AS k06,
       round(100.0 * count(*) FILTER (WHERE elegible_r AND arr_delay < 15) / count(*) FILTER (WHERE elegible_b), 2) AS k07,
       round(avg(arr_delay_minutes) FILTER (WHERE elegible_r), 2) AS k08,
       round(avg(arr_delay) FILTER (WHERE elegible_r), 2) AS k09,
       round(avg(arr_delay) FILTER (WHERE elegible_r AND arr_delay >= 15), 2) AS k10,
       median(arr_delay) FILTER (WHERE elegible_r AND arr_delay >= 15) AS k11
FROM read_parquet('datos/descriptivo/**/*.parquet') WHERE year = 2019;

-- 5) Los mismos KPIs desde el agregado del tablero (cociente de sumas; deben coincidir con el punto 4)
SELECT sum(n_b) AS k01, sum(n_r) AS k02, round(100.0 * sum(n_p) / sum(n_r), 2) AS k03, round(100.0 * sum(n_t) / sum(n_r), 2) AS k04,
       round(100.0 * sum(n_cancelados) / sum(n_b), 2) AS k05, round(100.0 * sum(n_desviados) / sum(n_b), 2) AS k06,
       round(100.0 * sum(n_p) / sum(n_b), 2) AS k07, round(sum(sum_retraso_llegada_min) / sum(n_r), 2) AS k08,
       round(sum(sum_retraso_llegada) / sum(n_r), 2) AS k09, round(sum(sum_retraso_retrasados) / sum(n_t), 2) AS k10
FROM read_parquet('datos/bi/agregados/agg_ruta_mensual.parquet') WHERE mes_key BETWEEN 20190101 AND 20191231;

-- 6) S y los KPIs propuestos K12/K13 (S se usa como población; K12–K22 siguen pendientes de aceptación)
SELECT sum(n_s) AS n_s, round(100.0 * sum(n_s_puntual) / sum(n_s), 2) AS k12_propuesto, round(sum(sum_retraso_salida_min) / sum(n_s), 2) AS k13_propuesto
FROM read_parquet('datos/bi/agregados/agg_ruta_mensual.parquet');
