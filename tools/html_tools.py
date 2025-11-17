from langchain.tools import tool
from jinja2 import Environment, FileSystemLoader
from config import TEMPLATE_DIR, HTML_FILE, TEMPLATE_FILE
from pathlib import Path
from tools.image_tools import images_action_tool
from utils.logger import log_error, log_to_ui
import json


@tool
async def generate_html_tool(trip_json: str) -> str:
    """Genera HTML usando Jinja2 a partir de un JSON."""
    try:
        trip_json = await images_action_tool.ainvoke(trip_json)

        trip_json = json.loads(trip_json)

        log_to_ui(f"➡️ Generando HTML en {HTML_FILE}")
        env = Environment(loader=FileSystemLoader(TEMPLATE_DIR))
        template = env.get_template(TEMPLATE_FILE)
        html_output = template.render(trip_json=trip_json)
        Path(HTML_FILE).write_text(html_output, encoding="utf-8")
        log_to_ui("✅ HTML generado correctamente")
        return str(HTML_FILE)
    except Exception as e:
        return json.dumps({"error": log_error(e, "generate_html_tool")})
