ACA SE ENCUENTRA LA MAYOR PARTE O SU TOTALIDAD DE "EL" (EXTRACT & LOAD) DE UN PIPELINE

Hasta ahora tenías los datos estáticos en Neon DB, pero ahora vas a programar el "motor de ingesta" dinámico con Python.

En esta fase vas a actuar como el Ingeniero de Datos que conecta el backend de compras de la empresa con el Data Warehouse.

Para que esto funcione de verdad en tu computadora sin inventar nada, vamos a estructurar el ingestor usando las librerías oficiales y estándar de la industria: pandas (para manipular los datos) y psycopg2-binary (el driver nativo que permite a Python abrir la puerta y escribir en PostgreSQL/Neon DB).

1.  ¿Cómo funciona la Ingesta de Datos (Extract & Load)?

En la vida real, este script de Python hace dos tareas críticas:

Extract (Extracción): Se conecta a la fuente (un archivo CSV nuevo, una API de pagos o un webhook de Node.js) y lee los datos crudos en bruto.

Load (Carga): Abre una conexión segura con tu Neon DB y mete esos datos directamente en tus tablas sucias (raw_orders y raw_order_items), sin mirar qué tienen adentro. La limpieza la dejamos para dbt.

2. Preparar tu entorno virtual 🛠️ de PythonComo ya aprendimos la lección con las dependencias cruzadas de Windows, vamos a instalar las dos librerías necesarias de forma limpia y directa dentro de tu entorno virtual activo (env_data).

Ejecutá este comando en tu PowerShell:

powershell

pip install pandas psycopg2-binary

3. Crear el Script Ingestor en Python (ingestor_ecommerce.py) 💻 Fuera de la carpeta pipeline_ecommerce (en la raíz de tu proyecto, al lado de env_data), creá un archivo llamado ingestor_ecommerce.py.

Abrilo en tu VS Code y pegale este código limpio de producción. El script simula la llegada de una nueva orden de prueba con su respectivo producto vendido, y los inyecta en tus tablas reales de Olist:

import os
import psycopg2
import pandas as pd
from datetime import datetime

# 1. Configuración segura de la conexión a Neon DB

# Reemplazamos los datos con tu Connection String real de Olist

Se encuentra en db.md o en .env

def simular_ingesta_nueva_venta():
print("⏳ Iniciando proceso de Extracción y Carga (EL)...")

    # 2. EXTRACT: Simulamos datos crudos que simulan llegar desde tu Frontend/Backend
    # Generamos un ID de orden único para la prueba usando el timestamp actual
    id_orden_nueva = f"order_{int(datetime.now().timestamp())}"
    timestamp_actual = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

    # Datos crudos para la tabla 'raw_orders'
    datos_orden = {
        'order_id': [id_orden_nueva],
        'customer_id': ['customer_felipe_sicca_2026'],
        'order_status': ['delivered'],
        'order_purchase_timestamp': [timestamp_actual]
    }

    # Datos crudos para la tabla 'raw_order_items' (La que lleva el dinero)
    datos_item = {
        'order_id': [id_orden_nueva],
        'product_id': ['prod_especializacion_data_eng_2026'],
        'price': ['150.00'],          # Lo mandamos como VARCHAR/Texto como tus tablas originales
        'freight_value': ['12.50']     # Lo mandamos como VARCHAR/Texto como tus tablas originales
    }

    # Transformamos los diccionarios en DataFrames de Pandas (El estándar de la industria)
    df_orden = pd.DataFrame(datos_orden)
    df_item = pd.DataFrame(datos_item)

    # 3. LOAD: Abrimos la conexión a Neon e inyectamos los datos en tus tablas crudas
    conn = None
    try:
        conn = obtener_conexion_neon()
        cursor = conn.cursor()

        # Inyección en la tabla "raw_orders" dentro de tu esquema con guiones
        print("📥 Insertando registro en tabla cruda: raw_orders...")
        query_orders = """
            INSERT INTO "proyecto1-Data-Engineering".raw_orders
            (order_id, customer_id, order_status, order_purchase_timestamp)
            VALUES (%s, %s, %s, %s);
        """
        cursor.execute(query_orders, (df_orden['order_id'][0], df_orden['customer_id'][0], df_orden['order_status'][0], df_orden['order_purchase_timestamp'][0]))

        # Inyección en la tabla "raw_order_items" (Con la S al final como confirmamos)
        print("📥 Insertando registro en tabla cruda: raw_order_items...")
        query_items = """
            INSERT INTO "proyecto1-Data-Engineering".raw_order_items
            (order_id, product_id, price, freight_value)
            VALUES (%s, %s, %s, %s);
        """
        cursor.execute(query_items, (df_item['order_id'][0], df_item['product_id'][0], df_item['price'][0], df_item['freight_value'][0]))

        # Confirmamos la transacción de forma segura en la base de datos (Commit)
        conn.commit()
        print("✅ ¡Éxito total! Datos crudos inyectados de forma nativa en Neon DB.")

        cursor.close()

    except Exception as error:
        if conn:
            conn.rollback() # Si algo falla, deshace los cambios para no corromper la DB
        print(f"❌ Error crítico en la ingesta: {error}")

    finally:
        if conn:
            conn.close()

if **name** == "**main**":
simular_ingesta_nueva_venta()

El momento de correr tu primer Ingestor 🚀

Asegurate de que tu entorno virtual (env_data) siga activo en la PowerShell, parate en la carpeta raíz (donde guardaste el script) y ejecutalo con Python:

python ingestor_ecommerce.py

Se va a imprimir en la consola lo siguiente:

⏳ Iniciando proceso de Extracción y Carga (EL)...
📥 Insertando registro en tabla cruda: raw_orders...
📥 Insertando registro en tabla cruda: raw_order_items...
✅ ¡Éxito total! Datos crudos inyectados de forma nativa en Neon DB.

y significa que salio todo correcto!

¡GOLAZO! 🚀 Acabas de completar con éxito total la "E" (Extracción) y la "L" (Carga) de tu pipeline de datos.

Tu script de Python se conectó de forma nativa a Neon DB, abrió una sesión segura superando las restricciones del nombre de tu esquema ("proyecto1-Data-Engineering") e inyectó registros frescos en formato de texto puro (Raw) dentro de tus tablas transaccionales, simulando el comportamiento real de un e-commerce en producción.

Ahora que los datos crudos entraron a la base de datos, viene el momento mágico donde se demuestra la potencia del ecosistema moderno: la reconciliación y transformación automatizada mediante dbt.

🔄 El Cierre del Ciclo:

Absorbiendo la nueva venta en el Star Schema

En este preciso instante, tu Neon DB tiene un registro nuevo que dbt nunca antes vio, indexado con el ID único basado en el timestamp actual (por ejemplo, order_1717...) y con los montos de $150.00 de precio y $12.50 de flete.Para obligar a tu pipeline a procesar este nuevo dato crudo, transformarlo a tipos numéricos/timestamps, calcular el gross_invoice real y actualizar tus métricas de los fines de semana, solo tenés que volver a tu PowerShell activa (env_data) dentro de tu carpeta pipeline_ecommerce y ejecutar:

dbt run

🏆 Lo que va a pasar tras bambalinas:

dbt leerá tu nueva orden desde la tabla cruda.

Pasará el precio y flete de texto a NUMERIC automáticamente.

Calculará que la facturación bruta total (gross_invoice) para esta nueva orden es de exactamente 162.50 (150.00 + 12.50).

Actualizará la vista analítica final (mart_top_fines_de_semana) sumando este dinero si el timestamp cayó en fin de semana.Tirá el dbt run en tu terminal y confirmame si compila todo en verde y de forma exitosa.

Para cerrar la Ruta 1 con una auditoría forense impecable antes de saltar a la automatización de la Ruta 2, vamos a crear un archivo de python llamado auditor_ecommerce.py donde va a haber una llamada a la db aprovechando que tenemos la conexión a la db configurada gracias al otro archivo ingestor_ecommerce.py, vamos a utilizar la base de conexión y verificar que busque este nuevo dato ingresado y lo imprima en la consola

Contenido de auditor_ecommerce.py:

import psycopg2

# Configuración segura de la conexión a Neon DB

    Se encuentra en db.md y en .env

        # Query de producción: Buscamos tus registros limpios aplicando el hash MD5
        query_auditoria = """
            SELECT order_id, revenue, freight, gross_invoice, products_quantity
            FROM analitica.fact_orders
            WHERE customer_key = MD5('customer_felipe_sicca_2026')
            ORDER BY order_id DESC;
        """
        cursor.execute(query_auditoria)
        resultados = cursor.fetchall()

        if resultados:
            print(f"\n📊 --- REGISTROS LIMPIOS PROCESADOS POR dbt ENCONTRADOS: {len(resultados)} ---")
            for idx, fila in enumerate(resultados, 1):
                print(f"\n🛒 Orden N° {idx}:")
                print(f"   🔹 ID de Orden:           {fila[0]}")
                print(f"   🔹 Revenue Neto (Items):  ${fila[1]}")
                print(f"   🔹 Freight (Costo Envío): ${fila[2]}")
                print(f"   🔹 Gross Invoice (Total): ${fila[3]}")
                print(f"   🔹 Cantidad de Productos: {fila[4]}")
            print("\n-------------------------------------------------------------")
            print("✅ ¡Verificación Exitosa! Los datos se integraron correctamente al Star Schema.")
        else:
            print("\n⚠️ No se encontraron registros analíticos para ese cliente.")
            print("Asegurate de haber ejecutado 'dbt run' después de inyectar los datos crudos.")

        cursor.close()
    except Exception as error:
        print(f"❌ Error crítico al consultar la auditoría: {error}")
    finally:
        if conn:
            conn.close()

if **name** == "**main**":
verificar_datos_marts_dbt()

🔎 Conectando a Neon DB para iniciar Auditoría Forense...

Y corremos el script python auditor_ecommerce.py:

📊 --- REGISTROS LIMPIOS PROCESADOS POR dbt ENCONTRADOS: 1 ---

🛒 Orden N° 1:
🔹 ID de Orden: order_1780603992
🔹 Revenue Neto (Items): $150.00
🔹 Freight (Costo Envío): $12.50
🔹 Gross Invoice (Total): $162.50
🔹 Cantidad de Productos: 1

---

✅ ¡Verificación Exitosa! Los datos se integraron correctamente al Star Schema.

Y con esto verificamos correctamente que todo salio de 10!

¡CIERRE PERFECTO! 🚀🔥

Esos números en pantalla son música para los ojos de cualquier ingeniero de datos.

Mirá la precisión de tu arquitectura: el script de ingesta cargó los datos en bruto como texto, el pipeline de dbt se despertó, transformó los tipos de datos, aplicó el GROUP BY, realizó la sumatoria matemática exacta (150.00 + 12.50 = 162.50) y guardó el registro de forma física en el Data Warehouse.

El flujo ELT completo funciona al 100% de forma nativa en tu máquina
