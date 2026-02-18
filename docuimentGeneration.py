import pandas as pd
from docx import Document
import os

def generar_archivos_sucios():
    # Crear carpeta para los datos si no existe
    if not os.path.exists('datos_sucios'):
        os.makedirs('datos_sucios')
    
    print("--- Generando archivos de prueba 'sucios' ---")

    # 1. EL TXT (Simulando un OCR de factura mal hecho)
    # Mezclamos símbolos, saltos de línea y datos clave perdidos entre ruido.
    with open("datos_sucios/factura_ocr_001.txt", "w", encoding="utf-8") as f:
        f.write("""
        ### RECEPTOR: PROVEEDORA INDUSTRIAL TUXPAN ###
        RFC: PITX990101-AAA | Folio: _88291_
        Fecha: 2026/02/12  T:10:00:15
        *--------------------------------------------*
        CONCEPTO: Pago por servicios de mantenimiento
        de servidores y respaldo en la nube.
        SUBTOTAL: $ 1,724.14
        IVA (16%): $ 275.86
        TOTAL: 2000.00 MXN
        *--------------------------------------------*
        Gracias por su preferencia. Emitido en Jalisco.
        """)
    print("TXT generado.")

    doc = Document()
    doc.add_heading('Ticket de Soporte #882', 0)
    p = doc.add_paragraph(
        "Hola equipo de ventas. Soy la Lic. Claudia Mendoza de 'Alimentos del Sur'. "
        "Les escribo porque el pedido que recibimos el 14 de febrero de 2026 "
        "vino incompleto. El monto total que pagamos fue de $4,500.50 y falta la mitad "
        "de la mercancía. Esto es una Queja formal y necesito que se revise a la brevedad. "
        "Adjunto el comprobante de transferencia."
    )
    doc.save("datos_sucios/queja_cliente_final.docx")
    print("Word generado.")

    # 3. EL EXCEL (Simulando un reporte con celdas "regadas")
    # En lugar de una tabla limpia, los datos están en posiciones incómodas.
    data = [
        ["REPORTE SEMANAL", None, None, "ESTADO: ACTIVO"],
        [None, None, None, None],
        ["CLIENTE:", "Constructora del Valle", None, "TIPO: Venta"],
        [None, None, "FECHA:", "2026-02-15"],
        ["MONTO:", 12500.99, "MONEDA:", "MXN"],
        [None, "Obs: Entrega pendiente en Ciudad Guzmán", None, None]
    ]
    df = pd.DataFrame(data)
    df.to_excel("datos_sucios/reporte_desordenado.xlsx", index=False, header=False)
    print("Excel generado.")

    print("\n[LISTO] Todos los archivos están en la carpeta /datos_sucios")

if __name__ == "__main__":
    generar_archivos_sucios()