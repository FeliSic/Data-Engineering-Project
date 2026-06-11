{{ config(materialized='table') }}


WITH unique_dates AS (
    -- Esto SOLAMENTE EVITA DUPLICADOS DE FECHAS, no afecta a tu lógica de negocio ni a la granularidad de tu tabla final
    -- Extraemos todas las fechas únicas de compra para no procesar duplicados de más
    SELECT DISTINCT 
        CAST(order_purchase_timestamp AS TIMESTAMP) AS raw_timestamp
    FROM {{ source('ecom_raw', 'raw_orders') }}
    WHERE order_purchase_timestamp IS NOT NULL
)

SELECT
    -- Llave primaria de tiempo basada en el timestamp puro
    raw_timestamp AS time_key,

-- Lógica original evolucionada (Postgres: 0 = Domingo, 6 = Sábado)
EXTRACT(
    DOW
    FROM raw_timestamp
) AS day_of_week_index,
TO_CHAR(raw_timestamp, 'Day') AS day_name,

-- Tu lógica booleana original automatizada por código
CASE
    WHEN EXTRACT(
        DOW
        FROM raw_timestamp
    ) IN (0, 6) THEN TRUE
    ELSE FALSE
END AS is_weekend,

-- 🆕 REQUERIMIENTO NUEVO: Bloques horarios para detectar Horas Pico
EXTRACT(
    HOUR
    FROM raw_timestamp
) AS raw_hour,
CASE
    WHEN EXTRACT(
        HOUR
        FROM raw_timestamp
    ) BETWEEN 0 AND 5  THEN 'Madrugada'
    WHEN EXTRACT(
        HOUR
        FROM raw_timestamp
    ) BETWEEN 6 AND 11  THEN 'Mañana'
    WHEN EXTRACT(
        HOUR
        FROM raw_timestamp
    ) BETWEEN 12 AND 17  THEN 'Tarde (Pico)'
    ELSE 'Noche'
END AS day_part,

-- 🆕 REQUERIMIENTO NUEVO: Trimestres Financieros (Q1, Q2, Q3, Q4) y Meses
EXTRACT(
    MONTH
    FROM raw_timestamp
) AS month_index,
TO_CHAR(raw_timestamp, 'Month') AS month_name,
EXTRACT(
    QUARTER
    FROM raw_timestamp
) AS financial_quarter,
EXTRACT(
    YEAR
    FROM raw_timestamp
) AS calendar_year
FROM unique_dates