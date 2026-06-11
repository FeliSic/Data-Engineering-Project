¡MÓDULO DE INGENIERÍA DE DATOS DE PUNTA A PUNTA COMPLETADO CON ÉXITO!🏆
Lograste domar las dependencias cruzadas de Windows, configuraste el CLI, normalizaste un set de Big Data real (Olist de más de 100k registros) en Neon DB y creaste un Star Schema automatizado y listo para producción.

Cumpliendo estrictamente con tu pedido de tener un respaldo impecable, acá tenés la Mega Documentación Técnica y Bitácora de Ingeniería definitiva. Está redactada con el máximo nivel de densidad informativa, tecnicismos validados y explicaciones claras para que te sirva como material de repaso y como el caso de estudio estrella para tu portafolio.

ACA SE ENCUENTRA LA MAYOR PARTE O SU TOTALIDAD DE LA FASE T (TRASNFORM) DE UN PIPELINE

📊 MEGA BITÁCORA DE INGENIERÍA DE DATOS 2026: ARQUITECTURA STAR SCHEMA CON dbt CORE Y NEON DB

Antes de instalar alguna libreria/dependencia tenemos que meternos en nuestro entorno de windows que es env_data, Este funciona como una "node_modules" para que no se instalen de manera global sino aislada en contexto a cada proyecto

.\env_data\Scripts\activate

1. OBJETIVO DEL PROYECTO 🎯
   Transformar un dataset masivo y crudo de transacciones de e-commerce (Olist de Brasil, extraído de Kaggle) con más de 100,000 registros, migrando de consultas SQL manuales hacia un pipeline automatizado de nivel empresarial mediante dbt Core v1.11 sobre Neon DB (PostgreSQL Serverless). El entregable final es un Star Schema optimizado para su consumo directo a través de una API en el Backend y renderizado de alto rendimiento en el Frontend.

2. GLOSARIO TÉCNICO DE LA ARQUITECTURA🛠️
   Para defender este stack en cualquier entrevista técnica o auditoría, estos son los conceptos clave y cómo operan:

   Python e Intérprete de Ejecución: Lenguaje base para el procesamiento de datos. No se utiliza para escribir código de la aplicación, sino como el motor en segundo plano que permite ejecutar los binarios de dbt y gestionar los drivers nativos de conexión a bases de datos relacionales.Entornos Virtuales (venv): Sistema de aislamiento de software que crea una copia independiente del intérprete de Python en una carpeta local (env\*data). Funciona de manera idéntica a node_modules en npm, garantizando que las librerías instaladas mediante pip no generen conflictos de versiones con el sistema operativo global.
   dbt Core (Data Build Tool): Herramienta de orquestación y transformación que opera bajo el paradigma moderno T del proceso ELT (Extract, Load, Transform). dbt no mueve los datos fuera del servidor; en su lugar, compila sentencias SQL (SELECT) modulares en código nativo de la base de datos y automatiza la creación de vistas y tablas físicas dentro de Neon DB.

   Neon DB: Base de datos relacional PostgreSQL serverless que funciona como nuestro Data Warehouse centralizado, almacenando tanto los orígenes sucios (Raw) como el esquema limpio analítico (Marts).

   Common Table Expression (CTE): Tablas temporales en memoria declaradas mediante la cláusula WITH. Existen únicamente durante el tiempo de ejecución de la consulta y sirven para compartimentar la lógica de limpieza antes de aplicar agregaciones complejas.

   Kimball Standard (Esquema Estrella): Metodología de modelado de datos que divide la información en:

   Tablas de Dimensiones (dim\*): Tablas maestras que guardan el contexto descriptivo de las entidades (Usuarios, Tiempo, Productos).

   Tablas de Hechos (fact\_): Tabla central cuantitativa que almacena los eventos de negocio (Ventas) y métricas numéricas, vinculándose a las dimensiones únicamente mediante llaves foráneas altamente eficientes.

3. DETECCION DE BUGS Y CAPA DE RESOLUCIÓN (TROUBLESHOOTING)⚠️

   Durante la inicialización del CLI local, chocamos con bloqueos críticos de compatibilidad en Windows que resolvimos mediante decisiones de arquitectura:Conflicto de Motor:
   dbt Fusion (v2.0.0-alpha)

   El Problema: Al ejecutar el instalador estándar de dbt, el gestor descargó la versión 2.0-alpha. Esta versión viene por defecto configurada para el motor corporativo dbt Fusion, diseñado para volúmenes petabyte en la nube (Snowflake, BigQuery, Databricks, Redshift), y bloquea el soporte nativo local para PostgreSQL.
   La Solución: Aplicar rollback estricto instalando la versión 1.9.0 / 1.11.11, que representa el estándar LTS (Long-Term Support) clásico con soporte total para bases de datos relacionales Postgres.

   Conflicto de Serialización: Bug de Python en Windows (mashumaro)

   El Problema: Las versiones más recientes de Python (v3.13 / v3.14) instaladas nativamente en Windows crashean con dbt Core debido a un bug de tipado en una dependencia interna oculta llamada mashumaro (v3.14). Al tirar cualquier comando, la terminal escupía el error: mashumaro.exceptions.UnserializableField: Field "schema".
   La Solución: Recrear el entorno virtual degradando de forma controlada el intérprete local a Python 3.12 (descargado de manera limpia desde la Microsoft Store), asegurando la compatibilidad absoluta del árbol de librerías internas de dbt.

4. CIBERSEGURIDAD Y DESACOPLE DE CREDENCIALES 🔒
   Para cumplir con las normas de seguridad informática de 2026, nunca se deben escribir contraseñas reales dentro del repositorio de código para evitar filtraciones masivas de accesos en repositorios públicos de GitHub. La configuración se dividió en dos capas:

   Capa Local (El Código): dbt_project.yml Ubicado en la raíz de tu proyecto (pipeline_ecommerce/dbt_project.yml). Solo contiene los metadatos de configuración lógica e indica qué
   perfil del sistema debe buscar para conectarse:

   yaml

   name: 'pipeline_ecommerce'
   version: '1.0.0'
   profile: 'pipeline_ecommerce' # Apunta al identificador del archivo global de seguridad
   model-paths: ["models"]

   Capa Global de Seguridad (Las Claves): profiles.yml
   Ubicado obligatoriamente fuera del repositorio de Git, en el directorio oculto de tu usuario global de Windows (C:\Users\felis\.dbt\profiles.yml). Almacena los strings de conexión reales de Neon DB. Su creación exacta en texto plano sin errores de indentación de espacios (YAML no acepta tabuladores)
   se forzó mediante este comando de PowerShell:

   documento privado en local llamado profileCommand.md

   un ejemplo de como se deberia ver:

profile.yml

pipeline_ecommerce:
outputs:
dev:
type: postgres
host:
user:
password:
port:
dbname:
schema:
threads: 1
target: dev

5. GUÍA DE DESPLIEGUE DEL PIPELINE DE DATOS 🚀
   Aislado el entorno, declaramos la fuente original de datos crudos en el archivo models/schema.yml, unificando la nomenclatura física real en plural (raw_order_items)

   yaml

   version: 2
   sources:

- name: ecom_raw
  schema: "proyecto1-Data-Engineering" # Esquema real de Neon con mayúsculas y guiones
  tables:
- name: raw_customers
- name: raw_order_items
- name: raw_orders

  A partir de este mapa de origen, programamos de forma modular las tres piezas de nuestro Star Schema analítico en la carpeta models/:

  📁 Pieza 1: Dimensión de Usuarios (models/dim_usuarios.sql)
  Aplica limpieza de cadenas de texto y asigna la clave subrogada:

  sql

  {{ config(materialized='table') }}

  SELECT
  MD5(customer_id) AS customer_key, -- Clave subrogada criptográfica para Joins rápidos
  customer_id AS natural_customer_id,
  customer_unique_id,
  UPPER(customer_city) AS clean_customer_city, -- Normalización a mayúsculas
  customer_state,
  customer_zip_code_prefix
  FROM {{ source('ecom_raw', 'raw_customers') }}

  📁 Pieza 2: Dimensión Maestra de Tiempo (models/dim_master_time.sql)El motor de inteligencia temporal del e-commerce. Utiliza una CTE con DISTINCT para eliminar duplicados y reducir drásticamente el volumen de filas a procesar, maximizando la velocidad de respuesta de la base de datos de Neon:

  sql

  {{ config(materialized='table') }}

  WITH unique_dates AS (
  SELECT DISTINCT
  CAST(order_purchase_timestamp AS TIMESTAMP) AS raw_timestamp
  FROM {{ source('ecom_raw', 'raw_orders') }}
  WHERE order_purchase_timestamp IS NOT NULL
  )

  SELECT
  raw_timestamp AS time_key, -- Llave primaria temporal
  EXTRACT(DOW FROM raw_timestamp) AS day_of_week_index, -- Índice de 0 (Domingo) a 6 (Sábado)
  TO_CHAR(raw_timestamp, 'Day') AS day_name, -- Nombre del día para las etiquetas del gráfico

  -- Automatización booleana original de Felipe para fines de semana
  CASE
  WHEN EXTRACT(DOW FROM raw_timestamp) IN (0, 6) THEN TRUE
  ELSE FALSE
  END AS is_weekend,

  EXTRACT(HOUR FROM raw_timestamp) AS raw_hour,
  -- Bloques horarios para análisis de horas pico en el Frontend
  CASE
  WHEN EXTRACT(HOUR FROM raw_timestamp) BETWEEN 0 AND 5 THEN 'Madrugada'
  WHEN EXTRACT(HOUR FROM raw_timestamp) BETWEEN 6 AND 11 THEN 'Mañana'
  WHEN EXTRACT(HOUR FROM raw_timestamp) BETWEEN 12 AND 17 THEN 'Tarde (Pico)'
  ELSE 'Noche'
  END AS day_part,

  EXTRACT(MONTH FROM raw_timestamp) AS month_index,
  TO_CHAR(raw_timestamp, 'Month') AS month_name,
  EXTRACT(QUARTER FROM raw_timestamp) AS financial_quarter,
  EXTRACT(YEAR FROM raw_timestamp) AS calendar_year

  FROM unique_dates

📁 Pieza 3: Tabla de Hechos Central (models/fact_orders.sql)La tabla cuantitativa del dinero. Corrige de raíz el error de tipado de datos de Postgres (function sum(character varying) does not exist) ejecutando un casteo explícito (CAST(column AS NUMERIC)) para permitir operaciones matemáticas grupales (SUM) agregadas por pedido:

    sql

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
    SUM(CAST(price AS NUMERIC)) AS total_items_revenue, -- Revenue Neto: Total de la mercadería por orden
    SUM(CAST(freight_value AS NUMERIC)) AS total_freight_value, -- Flete total de la orden
    SUM(CAST(price AS NUMERIC) + CAST(freight_value AS NUMERIC)) AS total_gross_invoice, -- Facturación Bruta Total
    COUNT(product_id) AS total_products_quantity -- Cantidad física de ítems por pedido
    FROM {{ source('ecom_raw', 'raw_order_items') }}
    GROUP BY order_id
    )

    SELECT
    MD5(o.order_id) AS fact_order_key,
    o.order_id,
    MD5(o.customer_id) AS customer_key, -- Conexión criptográfica con dim_usuarios
    o.time_key, -- Conexión directa con la llave primaria de dim_master_time
    o.order_status,
    i.total_items_revenue AS revenue,
    i.total_freight_value AS freight,
    i.total_gross_invoice AS gross_invoice,
    i.total_products_quantity AS products_quantity
    FROM orders o
    INNER JOIN order_items_aggregated i ON o.order_id = i.order_id

📁 Pieza 4: El Data Mart Final para el Frontend (models/mart_top_fines_de_semana.sql)El destino final del pipeline. Se materializa como una Vista (view) para que se recalcule de forma dinámica en tiempo real ante la entrada de nuevos registros los sábados o domingos, sin necesidad de reejecutar dbt. Utiliza la función de linaje {{ ref() }} para establecer las dependencias jerárquicas del pipeline de dbt y omite estrictamente el punto y coma final para evitar errores de sintaxis en el motor Postgres:

    sql

    {{ config(materialized='view') }}

    SELECT
    t.day_name AS dia_semana,
    SUM(f.gross_invoice) AS total_facturado_bruto,
    COUNT(f.fact_order_key) AS cantidad_ordenes_totales,
    SUM(f.products_quantity) AS total_productos_vendidos
    FROM {{ ref('fact_orders') }} f
    INNER JOIN {{ ref('dim_master_time') }} t ON f.time_key = t.time_key
    WHERE t.is_weekend = TRUE
    GROUP BY t.day_name
    ORDER BY total_facturado_bruto DESC
    LIMIT 5

6.  EJECUCIÓN Y FLUJO DE CONSUMO FINAL 📈
    Para procesar las más de 100k filas reales del dataset, se ejecuta la compilación global en la PowerShell:
    powershell

    dbt run

    Resultado exitoso en pantalla: Done. PASS=4 WARN=0 ERROR=0 TOTAL=4

    A partir de este momento, las tablas y la vista están físicas y optimizadas en tu Neon DB. Lo único que tendrá que hacer tu Backend en Node.js/TypeScript para responder al llamado de los componentes de gráficos de tu Frontend en Vercel es ejecutar esta ligerísima e instantánea query analítica sobre el Mart calculado:
    sql

    SELECT \* FROM analitica.mart_top_fines_de_semana;

¡Tenés un pipeline de analítica moderno, con los más altos estándares de rendimiento y seguridad de la industria
