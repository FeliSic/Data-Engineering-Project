import streamlit as st
import psycopg2
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import os
from dotenv import load_dotenv

load_dotenv()  # Carga las variables de entorno desde el archivo .env

# 1. Configuración de la página de Streamlit
st.set_page_config(
    page_title="Dashboard Ejecutivo Olist 2026",
    page_icon="📊",
    layout="wide"
)

# Credenciales seguras de Neon DB
DB_HOST = os.environ.get("DB_HOST")
DB_NAME = os.environ.get("DB_NAME")
DB_USER = os.environ.get("DB_USER")
DB_PASS = os.environ.get("DB_PASS")
DB_PORT = os.environ.get("DB_PORT")

@st.cache_data(ttl=600)  # Caché inteligente de Streamlit por 10 minutos para no saturar Neon
def cargar_datos_neon(year, quarter):
    """Se conecta de forma nativa a Neon DB y descarga los datos filtrados en un DataFrame de Pandas"""
    conn = psycopg2.connect(
        host=DB_HOST, database=DB_NAME, user=DB_USER, password=DB_PASS, port=DB_PORT, sslmode='require'
    )
    
    # Construimos la query dinámica basada en el Star Schema que creó dbt
    query = f"""
        SELECT 
            t.day_name AS dia_semana,
            SUM(f.gross_invoice) AS total_facturado,
            COUNT(f.fact_order_key) AS cantidad_ordenes
        FROM analitica.fact_orders f
        INNER JOIN analitica.dim_master_time t ON f.time_key = t.time_key
        WHERE t.calendar_year = '{year}'
    """
    if quarter != "Todo el Año":
        query += f" AND t.financial_quarter = '{quarter}'"
        
    query += """
        GROUP BY t.day_name, t.day_of_week_index
        ORDER BY t.day_of_week_index ASC;
    """
    
    df = pd.read_sql_query(query, conn)
    conn.close()
    
    # Limpieza básica: quitamos espacios en blanco de los nombres de los días
    if not df.empty:
        df['dia_semana'] = df['dia_semana'].str.strip()
    return df

# 🎨 INTERFAZ GRÁFICA DE STREAMLIT
st.title("📊 Dashboard Analítico Ejecutivo - E-commerce Olist")
st.markdown("Consumo interno de datos optimizados mediante el Star Schema orquestado con dbt Core.")

# 📊 FILTROS LATERALES (Sidebar)
st.sidebar.header("🎛️ Filtros del Pipeline")
selector_year = st.sidebar.selectbox("Seleccionar Año:", ["2018", "2017", "2016"])

opciones_quarter = ["Todo el Año", "1", "2", "3", "4"]
selector_quarter = st.sidebar.radio("Seleccionar Trimestre Fiscal (Quarter):", opciones_quarter)

# Carga de datos filtrados
df_analitica = cargar_datos_neon(selector_year, selector_quarter)

if df_analitica.empty:
    st.warning(f"⚠️ No se encontraron registros analíticos para el Año {selector_year} en el período seleccionado.")
    st.info("Nota: Recordá que el dataset histórico de Olist empieza en Q3 de 2016 y finaliza en Septiembre de 2018 (No posee Q1 Q2 2016 ni Q4 2018).")
else:
    # 📈 INDICADORES TOP (KPI Cards)
    kpi1, kpi2 = st.columns(2)
    with kpi1:
        total_plata = df_analitica['total_facturado'].sum()
        st.metric(label="💰 Facturación Bruta Total Período", value=f"${total_plata:,.2f}")
    with kpi2:
        total_ordenes = df_analitica['cantidad_ordenes'].sum()
        st.metric(label="🛒 Volumen Total Órdenes", value=f"{total_ordenes:,}")

    st.markdown("---")

    # 📊 GRÁFICO MIXTO INTERACTIVO (Plotly - Ejes Duales)
    st.subheader("📈 Rendimiento Comercial por Día de la Semana")
    
    # Creamos un gráfico con eje Y secundario (Idéntico a la estrategia de Next.js)
    fig = make_subplots(specs=[[{"secondary_y": True}]])

    # Componente 1: Barra para la Facturación Bruta (Eje Izquierdo)
    fig.add_trace(
        go.Bar(
            x=df_analitica['dia_semana'],
            y=df_analitica['total_facturado'],
            name="Facturación Bruta ($)",
            marker_color='#4F46E5',
            hovertemplate='$%{y:,.2f}'
        ),
        secondary_y=False,
    )

    # Componente 2: Línea para la Cantidad de Órdenes (Eje Derecho)
    fig.add_trace(
        go.Scatter(
            x=df_analitica['dia_semana'],
            y=df_analitica['cantidad_ordenes'],
            name="Cantidad Órdenes",
            mode='lines+markers',
            line=dict(color='#10B981', width=3),
            marker=dict(size=8),
            hovertemplate='%{y:,}'
        ),
        secondary_y=True,
    )

    # Estilos del gráfico de Plotly
    fig.update_layout(
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        margin=dict(l=20, r=20, t=30, b=20),
        hovermode="x unified"
    )

    fig.update_yaxes(title_text="<b>Facturación ($)</b>", secondary_y=False, gridcolor="#f0f0f0")
    fig.update_yaxes(title_text="<b>Cantidad Órdenes</b>", secondary_y=True)

    # Renderizamos el gráfico interactivo de Plotly dentro de Streamlit
    st.plotly_chart(fig, use_container_width=True)

    # 👁️ VISTA DE TABLA MAESTRA (Data Inspection)
    with st.expander("👁️ Inspeccionar Tabla de Datos Crudos Masticados"):
        st.dataframe(df_analitica, use_container_width=True)
