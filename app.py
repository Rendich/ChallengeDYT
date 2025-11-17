import asyncio
import gradio as gr
from datetime import datetime
from config import CSV_FILE, MODO_DEV
from utils.logger import log_error, log_to_ui
from tools.csv_to_json import csv_to_json_tool
from tools.copy_tools import copy_tool
from tools.html_tools import generate_html_tool
from tools.pdf_tools import generate_pdf_tool


async def main(csv_path=None):
    """Pipeline completo: CSV → JSON → IA → HTML → PDF"""
    try:
        ts_start = datetime.now()
        csv_path = csv_path or CSV_FILE
        yield log_to_ui(f"🚀 Iniciando flujo para {csv_path}")

        result_pdf = await (
            csv_to_json_tool | copy_tool | generate_html_tool | generate_pdf_tool
        ).ainvoke({"csv_path": str(csv_path)})

        yield log_to_ui(f"\n🏁 PDF final generado → {result_pdf}")
        yield log_to_ui(f"Duración total: {datetime.now() - ts_start}\n")

    except Exception as e:
        yield log_error(e, "main_pipeline")


if MODO_DEV:
    # Ejecuta el generador asíncrono correctamente
    async def run_main():
        async for message in main():
            print(message)  # Muestra o maneja el mensaje según sea necesario

    asyncio.run(run_main())  # Llama correctamente al generador asíncrono


else:
    with gr.Blocks() as demo:
        csv_input = gr.File(label="Sube un CSV", file_types=[".csv"])
        logbox = gr.Textbox(label="Progreso", lines=20)
        csv_input.upload(fn=main, inputs=csv_input, outputs=logbox)

    demo.launch(share=True)
