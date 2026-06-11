import psycopg2
import os
from dotenv import load_dotenv

load_dotenv()

# Configuración segura de la conexión a Neon DB
DB_HOST = os.environ.get("DB_HOST")
DB_NAME = os.environ.get("DB_NAME")
DB_USER = os.environ.get("DB_USER")
DB_PASS = os.environ.get("DB_PASS")
DB_PORT = os.environ.get("DB_PORT")

def verificar_datos_marts_dbt():
    print("🔎 Conectando a Neon DB para iniciar Auditoría Forense...")
    conn = None
    try:
        conn = psycopg2.connect(
            host=DB_HOST,
            database=DB_NAME,
            user=DB_USER,
            password=DB_PASS,
            port=DB_PORT
        )
        cursor = conn.cursor()
        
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

if __name__ == "__main__":
    verificar_datos_marts_dbt()
