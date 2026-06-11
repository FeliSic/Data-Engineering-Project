import os
import psycopg2
import pandas as pd
from datetime import datetime

# 1. Configuración segura de la conexión a Neon DB

    Esto es del ingestor_ecommerce

# Reemplazamos los datos con tu Connection String real de Olist

DB_HOST = "ep-wandering-bonus-ad04be8x-pooler.c-2.us-east-1.aws.neon.tech"
DB_NAME = "neondb"
DB_USER = "neondb_owner"
DB_PASS = "npg_WRlT9acOMCq5"
DB_PORT = "5432"

def obtener_conexion_neon():
"""Establece una conexión directa y nativa con PostgreSQL en Neon DB"""
return psycopg2.connect(
host=DB_HOST,
database=DB_NAME,
user=DB_USER,
password=DB_PASS,
port=DB_PORT
)

Contenido de auditor_ecommerce.py:

import psycopg2

# Configuración segura de la conexión a Neon DB

DB_HOST = "ep-wandering-bonus-ad04be8x-pooler.c-2.us-east-1.aws.neon.tech"
DB_NAME = "neondb"
DB_USER = "neondb_owner"
DB_PASS = "npg_WRlT9acOMCq5"
DB_PORT = "5432"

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
