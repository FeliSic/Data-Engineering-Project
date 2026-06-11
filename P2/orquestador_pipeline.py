import subprocess
from prefect import task, flow
# Importamos las funciones nativas que ya creaste y validamos
from ingestor_ecommerce import simular_ingesta_nueva_venta
from auditor_ecommerce import verificar_datos_marts_dbt

@task(name="Extracción y Carga (EL)", retries=2, retry_delay_seconds=5)
def ejecutar_ingesta():
    """Tarea 1: Ejecuta tu script de ingesta de datos crudos en Neon DB"""
    print("🚀 [PREFECT TASK] Iniciando Ingestor de Ventas...")
    simular_ingesta_nueva_venta()

@task(name="Transformación Analítica (dbt Core)")
def ejecutar_dbt_transformacion():
    """Tarea 2: Dispara dbt run de forma automatizada mediante la terminal del sistema"""
    print("🚀 [PREFECT TASK] Disparando el motor de dbt Core...")
    
    # Ejecutamos el comando 'dbt run' de forma nativa dentro de la carpeta del proyecto
    resultado = subprocess.run(
        "dbt run --profiles-dir .", 
        cwd="./pipeline_ecommerce", 
        shell=True, 
        capture_output=True, 
        text=True
    )
    # --- AGREGÁ ESTA LÍNEA PARA BAILAR CON EL BUG ---
    print(f"🔍 [DEBUG] Salida completa de dbt:\n{resultado.stdout}\n{resultado.stderr}")
    

    # Si dbt arroja un código de salida diferente a 0, significa que un modelo falló
    if resultado.returncode != 0:
        print(f"❌ Error crítico en la compilación de dbt:\n{resultado.stderr}")
        raise RuntimeError("El pipeline de dbt falló de forma interna.")
        
    print("✅ [PREFECT TASK] dbt run finalizado con éxito. Star Schema actualizado.")

@task(name="Auditoría de Datos (Marts Check)")
def ejecutar_auditoria():
    """Tarea 3: Ejecuta tu script auditor para certificar el impacto financiero"""
    print("🚀 [PREFECT TASK] Iniciando Auditoría Forense final...")
    verificar_datos_marts_dbt()

@flow(name="Pipeline Integrador E-commerce Olist 2026")
def pipeline_maestro_flow():
    """El Flujo Central que gobierna y encadena el orden del pipeline de datos"""
    print("🏁 Iniciando Orquestación del Pipeline de Datos...")
    
    # Seteamos el orden jerárquico estricto de ejecución
    ejecutar_ingesta()
    ejecutar_dbt_transformacion()
    ejecutar_auditoria()
    
    print("🎉 ¡Flujo completo finalizado con éxito bajo la gobernanza de Prefect!")

if __name__ == "__main__":
    # Encendemos el motor orquestador
    pipeline_maestro_flow()
