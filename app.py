import os
import json
import time
import sqlite3
import pandas as pd
from docx import Document
from google import genai
from dotenv import load_dotenv

# 1. CONFIGURACION
load_dotenv()
# Si no tienes .env, puedes poner la llave directamente aqui solo para probar
API_KEY = os.getenv('GEMINI_API_KEY') or "TU_LLAVE_AQUI"
client = genai.Client(api_key=API_KEY)
DB_NAME = "administracion_fiscal.db"

# --- FUNCION: PREPARAR SQLITE ---
def inicializar_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS solicitudes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            cliente TEXT,
            monto REAL,
            fecha TEXT,
            tipo TEXT,
            archivo_origen TEXT
        )
    ''')
    conn.commit()
    conn.close()

# --- FUNCION: LECTOR DE ARCHIVOS ---
def leer_archivo(ruta):
    ext = os.path.splitext(ruta)[1].lower()
    try:
        if ext == ".txt":
            with open(ruta, "r", encoding="utf-8") as f: return f.read()
        elif ext == ".docx":
            return "\n".join([p.text for p in Document(ruta).paragraphs])
        elif ext == ".xlsx":
            return pd.read_excel(ruta, header=None).to_string(index=False, header=False)
        return ""
    except Exception as e:
        print(f"   [!] Error al leer {ruta}: {e}")
        return ""

# --- FUNCION: GUARDAR EN SQL ---
def guardar_en_bd(datos, archivo):
    try:
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        # Usamos .get() para evitar errores si la IA olvida un campo
        cursor.execute('''
            INSERT INTO solicitudes (cliente, monto, fecha, tipo, archivo_origen)
            VALUES (?, ?, ?, ?, ?)
        ''', (
            datos.get('nombre_cliente') or datos.get('nombre'), 
            datos.get('monto') or 0.0, 
            datos.get('fecha'), 
            datos.get('tipo_solicitud') or datos.get('tipo'), 
            archivo
        ))
        conn.commit()
        conn.close()
        print(f"   [SQL] Guardado en {DB_NAME}")
    except Exception as e:
        print(f"   [!] Error SQL: {e}")

# --- FUNCION: PROCESAR CON GEMINI ---
def consultar_ia(texto_sucio):
    MODELO = "gemini-3-flash-preview" 
    
    instrucciones = """
    Extrae los datos fiscales y devuelve UNICAMENTE un JSON con este formato:
    {
      "nombre_cliente": "string",
      "monto": float,
      "fecha": "YYYY-MM-DD",
      "tipo_solicitud": "Venta" | "Queja" | "Factura"
    }
    """
    
    print("\nENVIANDO A GEMINI...")
    
    response = client.models.generate_content(
        model=MODELO,
        contents=f"{instrucciones}\n\nTexto:\n{texto_sucio}",
        config={"response_mime_type": "application/json"}
    )
    
    print("RECIBIDO DE GEMINI:")
    print(response.text)
    
    return json.loads(response.text)

# --- ORQUESTADOR ---
def iniciar_reto():
    inicializar_db()
    carpeta = "datos_sucios"
    
    if not os.path.exists(carpeta):
        print(f"Error: La carpeta '{carpeta}' no existe.")
        return

    archivos = [f for f in os.listdir(carpeta) if not f.startswith('~')]
    print(f"--- Procesando {len(archivos)} archivos ---")

    for archivo in archivos:
        print(f"\n" + "-"*30)
        print(f"ARCHIVO: {archivo}")
        
        texto_crudo = leer_archivo(os.path.join(carpeta, archivo))
        if not texto_crudo.strip(): continue

        try:
            # Una sola peticion para no saturar
            resultado = consultar_ia(texto_crudo)
            
            # Guardar en base de datos
            guardar_en_bd(resultado, archivo)
            
            # Pausa obligatoria de 15 segundos para evitar el Error 429
            print("--- Esperando 15s para cuidar la cuota ---")
            time.sleep(15)

        except Exception as e:
            print(f" [X] Error: {e}")
            if "429" in str(e):
                print("Limite de cuota alcanzado. Espera un minuto.")
                break

    print("\n--- Tarea finalizada ---")

if __name__ == "__main__":
    iniciar_reto()