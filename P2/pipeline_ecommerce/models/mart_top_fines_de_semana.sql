{{ config(materialized='view') }}

SELECT
    t.day_name AS dia_semana,
    -- Sumamos la facturación bruta real calculada por dbt
    SUM(f.gross_invoice) AS total_facturado_bruto,
    -- Contamos cuántas órdenes totales se hicieron esos días
    COUNT(f.fact_order_key) AS cantidad_ordenes_totales,
    -- Sumamos el volumen total de productos físicos que salieron
    SUM(f.products_quantity) AS total_productos_vendidos
FROM analitica.fact_orders f
    INNER JOIN analitica.dim_master_time t ON f.time_key = t.time_key
WHERE
    t.is_weekend = TRUE -- Filtramos al instante usando tu bandera booleana automatizada
GROUP BY
    t.day_name
ORDER BY total_facturado_bruto DESC
LIMIT 5