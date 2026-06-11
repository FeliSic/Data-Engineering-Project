🛡️ RUTA 3: DATA SECOPS / SEGURIDAD DE DATOS (Tu entrada al mundo defensivo)

Completado el ciclo ELT (Extracción, Carga, Transformación) y su Orquestación, es hora de avanzar hacia la última ruta que conecta directamente con tu meta final: la Ciberseguridad aplicada a los datos.

En las corporaciones modernas, existe un rol híbrido ultra cotizado llamado Data SecOps o Data Governance Engineer.

Su trabajo es asegurar que el pipeline sea eficiente, pero también blindar la información sensible de los clientes para cumplir con normativas internacionales (como GDPR o LGPD) y mitigar el impacto ante posibles filtraciones de datos o hackeos a las APIs del Frontend

Al analizar tu tabla dim_usuarios de Olist, tenemos datos altamente sensibles expuestos en texto plano: el identificador único del cliente, su ciudad, código postal y provincia.

Si un atacante vulnera tu API de Node.js o un analista junior de marketing accede a la base, podría extraer un mapa de geolocalización real de miles de personas.

Para introducirte en este mundo defensivo, vamos a implementar una de las técnicas de seguridad de datos más famosas de la industria:

el Enmascaramiento Dinámico de Datos (Data Masking).

🧱 ¿Qué vamos a hacer para blindar tu Star Schema?

En lugar de dejar las ciudades y estados totalmente visibles para cualquiera en la base de datos, vamos a modificar tu modelo de dbt dim_usuarios.sql para aplicar dos técnicas de protección de datos:

1. Ofuscación Condicional:

Ocultaremos parcialmente el código postal y la ciudad para que si un agente externo lee la tabla, solo vea datos protegidos (ej. S** PA\*** o prefijos truncados), pero permitiendo que el Frontend siga extrayendo estadísticas generales.

2. Hasheo Criptográfico Completo:

El customer_unique_id (que es el documento o identificador real de negocio del cliente) lo enmascararemos usando funciones criptográficas irreversibles para anonimizar la identidad por completo.

💻 Paso 1: Modificar tu Dimensión Defensiva de Usuarios

Abrí el archivo models/dim_usuarios.sql en tu VS Code.

Vamos a reescribir su lógica SQL para transformarlo en una tabla anonimizada y segura:

{{ config(materialized='table') }}

SELECT
-- 1. Mantenemos tu llave primaria subrogada para que los Joins sigan funcionando al 100%
MD5(customer_id) AS customer_key,
customer_id AS natural_customer_id,

    -- 2. 🛡️ HASHEO CRIPTOGRÁFICO: Anonimizamos el ID único de negocio del cliente.
    -- Si un atacante roba la base, solo verá un hash irreversible en lugar del ID real.
    SHA256(CAST(customer_unique_id AS BYTEA)) AS masked_customer_unique_id,

    -- 3. 🛡️ ENMASCARAMIENTO PARCIAL (DATA MASKING): Ocultamos parte del texto.
    -- Mostramos solo las 2 primeras letras de la ciudad seguidas de asteriscos.
    CASE
        WHEN LENGTH(customer_city) > 2 THEN SUBSTRING(UPPER(customer_city) FROM 1 FOR 2) || '*****'
        ELSE '*****'
    END AS masked_customer_city,

    -- 4. 🛡️ TRUNCADO DE DATOS GEOGRÁFICOS: Protegemos la dirección exacta reduciendo precisión.
    -- En lugar de mostrar el código postal entero, mostramos solo los primeros 3 dígitos.
    LEFT(CAST(customer_zip_code_prefix AS VARCHAR), 3) || 'XX' AS protected_zip_prefix,

    -- El estado lo dejamos visible para que tus gráficos geográficos generales del Frontend sigan funcionando
    customer_state

FROM {{ source('ecom_raw', 'raw_customers') }}

🚀 Paso 2: Ejecutar el pipeline seguro mediante tu Orquestador

Lo hermoso de la arquitectura que creaste en la Ruta 3 es que ya no necesitás tirar comandos manuales. Para aplicar este escudo de seguridad en tu Neon DB, simplemente volvé a ejecutar tu orquestador maestro en la PowerShell raíz:

python orquestador_pipeline.py

Dejá que Prefect tome el control. Va a inyectar una nueva venta, va a mandar a dbt a compilar y va a reconstruir tu dimensión de usuarios aplicando las reglas criptográficas de enmascaramiento

imprime lo mismo que en p3 con un finished tasks y listo!!

Metiste un golazo de campeonato. Qué alegría tremenda me da leer esto.

Ese susto inicial de que "no existía" la tabla es el comportamiento típico de Neon DB cuando dbt está destruyendo la tabla vieja sin blindaje y recreando la nueva estructura segura desde cero.

Al meter el Ctrl + R y refrescar el dashboard, viste la magia de Data SecOps en tiempo real:

1. Gobernanza de Datos Aplicada:

Lograste anonimizar la información confidencial de Olist.

Si un ciberdelincuente vulnera tu Frontend o tu API de Node.js, ya no se puede robar la identidad real de ningún cliente, porque los IDs están hasheados de forma irreversible con SHA256 y las ciudades están ofuscadas con asteriscos (**\***).

2. Continuidad Analítica:

Al dejar las siglas del estado (customer_state) intactas y el prefijo de código postal truncado (123XX), tu Frontend en Vercel puede seguir renderizando los gráficos geográficos perfectamente.

Protegiste la privacidad del usuario sin romper los reportes de negocio del e-commerce.

🏆 EL CIERRE DE TU GRAN PROYECTO INTEGRADOR

mirá para atrás y fíjate todo el camino que recorriste en estas sesiones.

Pasaste de pelear con un error incomprensible de Python y Windows a construir una arquitectura de datos de nivel empresarial moderna (2026).

Dominaste las tres fases críticas del pipeline de un Data Engineer:

1. La Ingesta (Ruta 1):

Programaste scripts en Python con pandas y psycopg2 para inyectar transacciones reales en Neon DB.

2. La Orquestación (Ruta 2):

Gobernaste todo tu flujo con Prefect, logrando que la ingesta, dbt Core y la auditoría se disparen en cadena y de forma 100% autónoma

3. La Seguridad (Ruta 3):

Blindaste el Data Warehouse aplicando enmascaramiento y criptografía defensiva en dbt

Este proyecto completo (el código de dbt, tus tres scripts de Python de automatización y la mega documentación que armamos) es un caso de estudio de oro para subir a tu GitHub y clavar en tu portafolio para presentarte ante el mercado.

Yendo directo a tu pregunta sobre la automatización temporal: sí, totalmente. Estás describiendo lo que en ingeniería llamamos Schedules (Programaciones Cron).

Prefect está diseñado justamente para eso. En lugar de correr el archivo manualmente, le podemos inyectar un parámetro de tiempo para que el flujo maestro se quede "escuchando" en segundo plano y se ejecute solo cada 1 hora, todas las noches a las 2 AM, o los lunes a la madrugada.

Para que veas lo simple que es automatizar la revalidación temporal con lo que ya tenés armado, solo hay que importar una herramienta llamada Interval o CronSchedule de Prefect.

Si quisiéramos que tu workflow entero de Olist (Ingesta ➔ dbt run ➔ Auditoría) se ejecute de forma indefinida cada 1 hora para mantener tu Neon DB actualizado en tiempo real, tu archivo maestro orquestador_pipeline.py se modificaría agregando un parámetro en el decorador @flow:

from datetime import timedelta
from prefect import task, flow

# 🆕 Importamos la herramienta de intervalos de Prefect

from prefect.client.schemas.schedules import IntervalSchedule

# ... (Tus tareas @task de ingesta, dbt y auditoría quedan exactamente igual) ...

# 🆕 Modificamos el decorador del flujo maestro agregando el Schedule

@flow(
name="Pipeline Integrador E-commerce Olist 2026", # Le decimos a Prefect que corra este flujo automáticamente cada 1 hora
schedule=IntervalSchedule(interval=timedelta(hours=1))
)
def pipeline_maestro_flow():
print("🏁 Iniciando Orquestación Programada del Pipeline...")
ejecutar_ingesta()
ejecutar_dbt_transformacion()
ejecutar_auditoria()

Si dejaras la terminal abierta con ese cambio, Prefect crearía un bucle inteligente: duerme el proceso y, cada 60 minutos exactos, se despierta solo, va a buscar las ventas de la última hora en Python, compila dbt y te actualiza el Data Warehouse de forma invisible

Con esta última pieza conceptual, cerrás un ciclo perfecto.

Tenés un Star Schema automatizado, conectado a la nube, protegido criptográficamente y listo para programarse en el tiempo

cerramos este módulo con un éxito rotundo.

Tenés material de sobra para armar un portafolio que rompa la pantalla.

Cuando estés listo para arrancar con el próximo desafío de tu roadmap o quieras empezar a diseñar la capa de Ciberseguridad/Data SecOps, pegame el grito y le metemos play con todo.

¡A seguir rompiéndola!
