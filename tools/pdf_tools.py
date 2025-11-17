from langchain.tools import tool
from pathlib import Path
from playwright.async_api import async_playwright
from config import MODO_DEV, PDF_FILE
from utils.logger import log_error, log_to_ui
import json

from utils.utils import upload_pdf


@tool
async def generate_pdf_tool(html_path: str) -> str:
    """Convierte HTML en PDF (A4 apaisado)."""
    try:
        log_to_ui(f"➡️ Generando PDF desde {html_path}")
        html_content = Path(html_path).read_text(encoding="utf-8")

        async with async_playwright() as p:
            browser = await p.chromium.launch()
            page = await browser.new_page()
            await page.set_content(html_content, wait_until="networkidle")
            pdf_bytes = await page.pdf(
                path=PDF_FILE,
                format="A4",
                landscape=True,
                print_background=True,
                margin={
                    "top": "1.5cm",
                    "bottom": "1.5cm",
                    "left": "1.5cm",
                    "right": "1.5cm",
                },
            )
            await browser.close()

        log_to_ui("✅ PDF generado correctamente")
        ###

        if not MODO_DEV:
            log_to_ui("[info] uploading…")
            resp = upload_pdf(
                pdf_bytes,
                candidate_id="RicardoRendich",
                file_name="salida.pdf",
                proposal_id="gallery-demo",
            )
            log_to_ui("[ok] uploaded")
            log_to_ui("GCS URI:" + resp.get("gcs_uri"))
            log_to_ui("URL    :" + resp.get("url"))
            if resp.get("expires_at"):
                log_to_ui("Expires:" + resp["expires_at"])

        ###
        return str(PDF_FILE)

    except Exception as e:
        return json.dumps({"error": log_error(e, "generate_pdf_tool")})
