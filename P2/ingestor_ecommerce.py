import os
import psycopg2
import pandas as pd
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()


# 1. Configuración segura de la conexión a Neon DB
# Reemplazamos los datos con tu Connection String real de Olist
DB_HOST = os.environ.get("DB_HOST")
DB_NAME = os.environ.get("DB_NAME")
DB_USER = os.environ.get("DB_USER")
DB_PASS = os.environ.get("DB_PASS")
DB_PORT = os.environ.get("DB_PORT")

def obtener_conexion_neon():
    """Establece una conexión directa y nativa con PostgreSQL en Neon DB"""
    return psycopg2.connect(
        host=DB_HOST,
        database=DB_NAME,
        user=DB_USER,
        password=DB_PASS,
        port=DB_PORT
    )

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

if __name__ == "__main__":
    simular_ingesta_nueva_venta()
