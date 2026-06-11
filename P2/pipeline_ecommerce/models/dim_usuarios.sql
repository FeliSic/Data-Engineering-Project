{{ config(materialized='table') }}

SELECT
    -- 1. Mantenemos tu llave primaria subrogada para que los Joins sigan funcionando al 100%
    MD5(customer_id) AS customer_key,
    customer_id AS natural_customer_id,

-- 2. 🛡️ HASHEO CRIPTOGRÁFICO: Anonimizamos el ID único de negocio del cliente.
-- Si un atacante roba la base, solo verá un hash irreversible en lugar del ID real.
SHA256(
    CAST(customer_unique_id AS BYTEA)
) AS masked_customer_unique_id,

-- 3. 🛡️ ENMASCARAMIENTO PARCIAL (DATA MASKING): Ocultamos parte del texto.
-- Mostramos solo las 2 primeras letras de la ciudad seguidas de asteriscos.
CASE
    WHEN LENGTH(customer_city) > 2 THEN SUBSTRING(
        UPPER(customer_city)
        FROM 1 FOR 2
    ) || '*****'
    ELSE '*****'
END AS masked_customer_city,

-- 4. 🛡️ TRUNCADO DE DATOS GEOGRÁFICOS: Protegemos la dirección exacta reduciendo precisión.
-- En lugar de mostrar el código postal entero, mostramos solo los primeros 3 dígitos.
LEFT(
    CAST(
        customer_zip_code_prefix AS VARCHAR
    ),
    3
) || 'XX' AS protected_zip_prefix,

-- El estado lo dejamos visible para que tus gráficos geográficos generales del Frontend sigan funcionando
customer_state FROM {{ source('ecom_raw', 'raw_customers') }}