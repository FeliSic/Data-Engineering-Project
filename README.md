ARCHITECTURE ---


📊 MANUAL DE ARQUITECTURA DE DATOS: PIPELINE END-TO-END DE E-COMMERCE (OLIST BRASIL)

🏗️ 1. DIAGRAMA CONCEPTUAL DEL PIPELINE (ELT MODERNO)El flujo de datos del proyecto opera bajo el paradigma moderno ELT (Extract, Load, Transform), descentralizando el cómputo y optimizando el almacenamiento en la nube

[ FUENTE MOCK ] ──( Python Ingestor )──> [ NEON DB (Raw) ] ──( dbt Core v1.11 )──> [ NEON DB (Marts) ]
│ │ │
(Simulación API) (Datos Sucios) (Star Schema)
│
┌─────────────────┴─────────────────┐
▼ ▼
[ NEXT.JS API ] [ STREAMLIT APP ]
(TypeScript / UI) (Python Executive)

🛠️ 2. GLOSARIO DE HERRAMAS Y ROLES EN EL STACK

🔹 Capa de Almacenamiento e Infraestructura

Neon DB (PostgreSQL Serverless): Actúa como nuestro Data Warehouse. Utiliza una arquitectura en la nube que separa el cómputo del almacenamiento, permitiendo escalar recursos bajo demanda. Alberga tanto el esquema transaccional sucio (proyecto1-Data-Engineering) como el esquema analítico estructurado (analitica).

Entornos Virtuales de Python (venv): Mecanismo de aislamiento lógico a nivel de sistema operativo (env_data). Encapsula todas las dependencias e intérpretes de librerías (pandas, prefect, psycopg2) en un directorio local, garantizando que el árbol de dependencias no contamine las variables globales de Windows ni colisione entre proyectos.

🔹 Capa de Orquestación y Transformación

dbt Core (v1.11.11): Motor de transformación de datos basado en SQL modular. Su función principal es compilar archivos .sql (modelos) en scripts CREATE TABLE / VIEW nativos de PostgreSQL, abstrayendo al ingeniero de escribir scripts DDL manuales y permitiendo aplicar control de versiones en Git

Prefect (v3.0): Orquestador de flujos de trabajo (Workflow Orchestrator). Transforma funciones normales de Python en tareas gubernamentales (@task) y flujos (@flow), permitiendo gestionar reintentos automáticos, controlar errores de conexión en caliente y encadenar dependencias lógicas en producción de forma autónoma.

🔹 Capa de Consumo y Visualización

Next.js (v14/15) + Recharts: Framework de React optimizado para producción. Utiliza rutas de API en el servidor (route.ts) para conectarse de forma nativa a la base de datos sin exponer credenciales y renderiza componentes visuales vectoriales (SVG) interactivos de alta velocidad para el cliente final.

Streamlit + Plotly: Entorno de desarrollo rápido en Python diseñado para el consumo interno de negocios, auditoría de datos y ciencia de datos. Permite desplegar interfaces reactivas e interactivas sin requerir conocimientos de Frontend tradicionales (HTML/CSS/JS).

🔒 3. SEGURIDAD DE DATOS Y DESACOPLE DE CREDENCIALES (DATA SECOPS)

Siguiendo las mejores prácticas de ciberseguridad industrial y gobernanza de datos para mitigar el impacto ante posibles filtraciones, el pipeline implementa dos capas defensivas críticas:

Desacople de Credenciales (profiles.yml)

Las contraseñas de producción de Neon DB se almacenan de forma obligatoria fuera del repositorio de código fuente de Git, en el directorio central del usuario del sistema operativo (~/.dbt/profiles.yml). El archivo local del proyecto (dbt_project.yml) solo declara metadatos lógicos y hace referencia al identificador del perfil, eliminando el riesgo de subir claves por error a repositorios públicos de GitHub.

Enmascaramiento y Anonimización Dinámica (dim_usuarios.sql)

La información sensible (PII - Personally Identifiable Information) del dataset de Olist fue blindada directamente en el modelo de dbt aplicando criptografía y ofuscación:

1. Hasheo Criptográfico: El identificador del cliente (customer_unique_id) se procesó mediante el algoritmo hash SHA256, transformándolo en una cadena alfanumérica única e irreversible, destruyendo la posibilidad de robo de identidad.

2. Ofuscación Parcial (Masking): Las ciudades se enmascararon mostrando únicamente sus dos primeros caracteres legibles seguidos de un patrón estático (SUBSTRING(city FROM 1 FOR 2) || '**\***'), ocultando la localización exacta del usuario.

3. Reducción de Precisión Geográfica: Los códigos postales se truncaron reemplazando sus últimos dígitos por caracteres genéricos (LEFT(zip, 3) || 'XX'), protegiendo la dirección real pero manteniendo la capacidad del Frontend de realizar estadísticas geográficas a macroescala.

🗄️ 4. MODELADO ANALÍTICO: EL PASO DEL CAOS A LA ESTRELLA

El dataset crudo de Olist venía normalizado de forma transaccional, dividiendo la información en múltiples tablas complejas (raw_orders, raw_order_items, etc.). El pipeline consolidó esta información en un Star Schema de alto rendimiento en el esquema analitica

⏱️ Dimensión Maestra de Tiempo (dim_master_time)

Aplica un filtro estructural DISTINCT mediante una expresión CTE para extraer un universo único de marcas de tiempo. Utiliza la función analítica nativa EXTRACT(DOW FROM timestamp) para mapear los días en un índice de 0 (Domingo) a 6 (Sábado). Automatiza mediante condicionales CASE WHEN una bandera booleana (is_weekend) y bloques horarios de comportamiento comercial ("Madrugada", "Mañana", "Tarde (Pico)", "Noche"). Esto permite responder a cualquier consulta temporal futura sin recalcular lógica sobre las ventas.

💰 Tabla de Hechos Central (fact_orders)

Es el núcleo cuantitativo del negocio. Resuelve el error clásico de Postgres function sum(character varying) does not exist aplicando casteos numéricos explícitos (CAST(price AS NUMERIC)) sobre las columnas de texto crudas

Colapsa los datos mediante un GROUP BY order_id para realizar agregaciones matemáticas reales por pedido completo

. revenue: Sumatoria neta del valor de la mercadería vendida por orden (SUM(price))

. freight: Costo logístico acumulado del envío del pedido (SUM(freight_value))

. gross_invoice: Facturación bruta real total que pagó el cliente (Subtotal Productos + Costo de Envío)

. products_quantity: Volumen físico de ítems individuales procesados dentro de la orden (COUNT(product_id))

📊 5. LOS DOS HORIZONTES DE CONSUMO DE DATOS

Una vez que dbt materializa las transformaciones, la base de datos de Neon funciona como un autoservicio ("heladera lista"). El consumo se divide según el perfil del usuario:

Horizonte 1: Consumo Masivo del Cliente Final (Next.js + Recharts)

. Uso: Aplicaciones SaaS, páneles orientados al usuario o plataformas comerciales escalables.

. Arquitectura: Next.js abre una conexión segura de backend a Neon. Ejecuta un INNER JOIN optimizado indexado por la clave de tiempo (time_key). Retorna un arreglo JSON ultraliviano al navegador.

. Diseño Gráfico Mixto (Ejes Duales): Para resolver la distorsión visual de graficar dinero (escala de miles/millones) contra cantidad de órdenes (escala de unidades) en el mismo espacio, se implementó un gráfico híbrido. La Facturación Bruta se renderiza como una barra sólida (eje Y izquierdo) y la Cantidad de Órdenes como una línea de tendencia (eje Y derecho). Esto elimina la confusión de alturas y permite analizar de un vistazo el ticket promedio.

Horizonte 2: Presentaciones Ejecutivas e Internas (Streamlit + Plotly)

. Uso: Páneles de control internos de la empresa, reportes rápidos a gerencia, auditorías técnicas o entornos de Data Science.

. Arquitectura: Código 100% Python que utiliza pandas.read_sql_query para descargar los datos directamente en estructuras DataFrame en memoria.

. Interactividad: Streamlit inyecta selectores laterales reactivos nativos (st.sidebar.selectbox) y renderiza componentes dinámicos de Plotly con aceleración gráfica, permitiendo inspeccionar datos en crudo y KPIs macro (st.metric) en menos de 90 líneas de código y sin tocar maquetación web.

🛠️ 6. TRABAJO DE DESPLIEGUE (PULSAR EL BOTÓN MAESTRO)

Para verificar y ejecutar el pipeline completo de forma automática y secuencial en tu máquina, abrí tu PowerShell activa en (env_data) en la raíz y corré el orquestador:

PowerShell

python orquestador_pipeline.py

📋 Registro de Éxito de la Consola (Flow Run Audit)

17:50:12.361 | INFO | Flow run 'meaty-earwig' - Beginning flow run for 'Pipeline Integrador Olist 2026'
🏁 Iniciando Orquestación del Pipeline de Datos...

🚀 [PREFECT TASK] Ejecutando Ingestor de Ventas (EL)...
📥 Insertando registro en tabla cruda: raw_orders...
📥 Insertando registro en tabla cruda: raw_order_items...
✅ ¡Éxito total! Datos crudos inyectados de forma nativa en Neon DB.
17:50:15.370 | INFO | Task run 'Extracción y Carga (EL)' - Finished in state Completed()

🚀 [PREFECT TASK] Disparando el motor de dbt Core (T)...
19:19:25 | 3 of 4 OK created sql table model analitica.fact_orders ......... [SELECT 98667 in 3.23s]
19:19:28 | 4 of 4 OK created sql view model analitica.mart_top_fines_de_semana [CREATE VIEW in 2.16s]
✅ [PREFECT TASK] dbt run finalizado con éxito. Star Schema actualizado.
17:50:50.868 | INFO | Task run 'Transformación Analítica (dbt Core)' - Finished in state Completed()

🚀 [PREFECT TASK] Iniciando Auditoría Forense final (Marts Check)...
📊 --- REGISTROS LIMPIOS PROCESADOS POR dbt ENCONTRADOS: 2 ---
🛒 Orden N° 1: ID: order_1780606212 | Revenue: $150.00 | Freight: $12.50 | Gross Invoice: $162.50 | Cantidad: 1
✅ ¡Verificación Exitosa! Los datos se integraron correctamente al Star Schema.
17:50:52.253 | INFO | Task run 'Auditoría de Datos' - Finished in state Completed()

🎉 ¡Flujo completo finalizado con éxito bajo la gobernanza de Prefect!
17:50:52.642 | INFO | Flow run 'meaty-earwig' - Finished in state Completed()

Y luego para consumir el front

Depende del Horizonte que quiera abarcar corres yarn/npm/pnpm run dev o .\env\Scripts\Activate.ps1 (para meterse dentro de la env) y streamlit run dashboard_streamlit.py

¡Tenés un caso de estudio impecable para tu carrera! Te felicito por la dedicación y el nivel técnico que alcanzaste.
