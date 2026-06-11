{{ config(materialized='table') }}


WITH orders AS (
    SELECT 
        order_id,
        customer_id,
        order_status,
        CAST(order_purchase_timestamp AS TIMESTAMP) AS time_key
    FROM {{ source('ecom_raw', 'raw_orders') }}
),

order_items_aggregated AS (
    SELECT 
        order_id,
        -- Convertimos el texto a NUMERIC antes de hacer la suma matemática
        SUM(CAST(price AS NUMERIC)) AS total_items_revenue,
        SUM(CAST(freight_value AS NUMERIC)) AS total_freight_value,

-- Sumamos ambos valores ya convertidos para la facturación bruta

SUM(CAST(price AS NUMERIC) + CAST(freight_value AS NUMERIC)) AS total_gross_invoice,
        
        COUNT(product_id) AS total_products_quantity
    FROM {{ source('ecom_raw', 'raw_order_items') }}
    GROUP BY order_id
)

SELECT
    MD5(o.order_id) AS fact_order_key,
    o.order_id,
    MD5(o.customer_id) AS customer_key,
    o.time_key,
    o.order_status,
    i.total_items_revenue AS revenue,
    i.total_freight_value AS freight,
    i.total_gross_invoice AS gross_invoice,
    i.total_products_quantity AS products_quantity
FROM
    orders o
    INNER JOIN order_items_aggregated i ON o.order_id = i.order_id