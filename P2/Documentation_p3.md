🚀 RUTA 3: ORQUESTACIÓN DEL PIPELINE (La Automatización Inteligente)

Ahora que sabemos que las piezas (ingestor_ecommerce.py -> dbt run -> auditor_ecommerce.py), el primero hace EL, el segundo hace T y el tercero lo consume y muestra en pantalla, eso significa que funcionan de manera impecable, llegó el momento de pasar de scripts manuales a una Infraestructura Automatizada de Producción.

En una empresa real, nadie ejecuta estos comandos a mano a la madrugada. Para eso se utiliza un Orquestador de Flujos de Datos. El estándar moderno y más potente del mercado de datos en 2026 para el ecosistema de Python se llama Prefect.

🧠 ¿Qué es Prefect y para qué carajo sirve en nuestro Pipeline?

Prefect es una herramienta de código abierto que permite agarrar tus funciones normales de Python y transformarlas en un Flujo de Trabajo Automatizado (Flow) compuesto por Tareas (Tasks) de forma jerárquica.

Su objetivo en nuestro pipeline es automatizar las dependencias lógicas:

1. Disparar primero la tarea de Ingesta de Datos

2. Controlar errores: Si la ingesta falla (por ejemplo, porque Neon DB se cayó), Prefect frena el flujo de forma segura y evita que se corra dbt con datos corruptos o vacíos

3. Si la ingesta fue exitosa, ejecuta de forma automática el comando dbt run usando los hilos del sistema operativo

4. Finalmente, dispara la tarea de Auditoría para validar que todo impactó bien

🛠️ Paso 1:

Instalar Prefect en tu Entorno Virtual

Con tu terminal PowerShell activa en (env_data), vamos a descargar la herramienta de orquestación corriendo el siguiente comando:

pip install prefect

Prefect es súper liviano para desarrollo local y se integra de forma nativa con dbt

💻 Paso 2:

Crear el Orquestador Maestro (orquestador_pipeline.py) en la raíz de tu proyecto (al lado de tus otros scripts de Python)

Su contenido es:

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
        ["dbt", "run"],
        cwd="./pipeline_ecommerce",
        shell=True,
        capture_output=True,
        text=True
    )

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

if **name** == "**main**": # Encendemos el motor orquestador
pipeline_maestro_flow()

🚀 Cómo ponerlo a correr

Asegurate de que en tu PowerShell activa (env_data) ya instalaste la librería con pip install prefect.

Luego, ejecutá el flujo maestro en tu carpeta raíz (osea donde esta los archivos de python):

python orquestador_pipeline.py

Prefect collects anonymous usage data to improve the product.
To opt out: set PREFECT_SERVER_ANALYTICS_ENABLED=false on the server, or DO_NOT_TRACK=1 in the client.
Learn more: https://docs.prefect.io/concepts/telemetry

17:49:59.019 | INFO | prefect - Starting temporary server on http://127.0.0.1:8487
See https://docs.prefect.io/v3/concepts/server#how-to-guides for more information on running a dedicated Prefect server.
17:50:12.361 | INFO | Flow run 'meaty-earwig' - Beginning flow run 'meaty-earwig' for flow 'Pipeline Integrador E-commerce Olist 2026'
🏁 Iniciando Orquestación del Pipeline de Datos...
🚀 [PREFECT TASK] Iniciando Ingestor de Ventas...
⏳ Iniciando proceso de Extracción y Carga (EL)...
📥 Insertando registro en tabla cruda: raw_orders...
📥 Insertando registro en tabla cruda: raw_order_items...
✅ ¡Éxito total! Datos crudos inyectados de forma nativa en Neon DB.
17:50:15.370 | INFO | Task run 'Extracción y Carga (EL)-74f' - Finished in state Completed()
🚀 [PREFECT TASK] Disparando el motor de dbt Core...
✅ [PREFECT TASK] dbt run finalizado con éxito. Star Schema actualizado.
17:50:50.868 | INFO | Task run 'Transformación Analítica (dbt Core)-55f' - Finished in state Completed()
🚀 [PREFECT TASK] Iniciando Auditoría Forense final...
🔎 Conectando a Neon DB para iniciar Auditoría Forense...

📊 --- REGISTROS LIMPIOS PROCESADOS POR dbt ENCONTRADOS: 2 ---

🛒 Orden N° 1:
🔹 ID de Orden: order_1780606212
🔹 Revenue Neto (Items): $150.00
🔹 Freight (Costo Envío): $12.50
🔹 Gross Invoice (Total): $162.50
🔹 Cantidad de Productos: 1

🛒 Orden N° 2:
🔹 ID de Orden: order_1780603992
🔹 Revenue Neto (Items): $150.00
🔹 Freight (Costo Envío): $12.50
🔹 Gross Invoice (Total): $162.50
🔹 Cantidad de Productos: 1

---

✅ ¡Verificación Exitosa! Los datos se integraron correctamente al Star Schema.
17:50:52.253 | INFO | Task run 'Auditoría de Datos (Marts Check)-a59' - Finished in state Completed()
🎉 ¡Flujo completo finalizado con éxito bajo la gobernanza de Prefect!
17:50:52.642 | INFO | Flow run 'meaty-earwig' - Finished in state Completed()
17:50:53.457 | INFO | prefect - Stopping temporary server on http://127.0.0.1:8487

esto quiere decir que funciono nuestro orquestador

esto es un hito monumental! Felicitaciones de verdad.

Ver esos logs limpios y estructurados de Prefect con el cartel final de Finished in state Completed() es la consagración de tu trabajo.

Mirá lo que lograste automatizar con el flujo bautizado por Prefect como 'meaty-earwig':

1. Orquestación nativa: El servidor temporal de Prefect se levantó solo, gobernó los procesos y los apagó al terminar de forma limpia.

2. Encadenamiento lógico: Inyectó una segunda orden cruda (order_1780606212), llamó de fondo a dbt Core para procesar de forma secuencial, y tu script auditor detectó al instante que ahora tenés 2 registros limpios integrados perfectamente en tu Star Schema

Si un modelo de dbt o la conexión a Neon hubieran fallado, Prefect habría congelado el flujo en estado Failed y no habría ejecutado el resto, protegiendo tu infraestructura.

Esto es exactamente lo que hace un Data Engineer en el día a día de una empresa de tecnología.
