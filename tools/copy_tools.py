from langchain.tools import tool
import json
from tools.agent_writer import (
    generate_copy_context,
    generate_copy_front_page,
    generate_copy_subtitle,
    generate_copy_trip_overview,
    generate_copy_whats_included,
)
from utils.logger import log_to_ui


def enrich_trip_with_ai(trip: dict) -> dict:
    """Agrega textos generados con IA al viaje."""

    log_to_ui("➡️ 1 Iniciando COPY title_AI")
    trip["title_AI"] = generate_copy_front_page(trip["original_content"])
    trip["subtitle_AI"] = generate_copy_subtitle(trip["original_content"])
    log_to_ui("✅ 1 COPY title_AI completado correctamente")

    log_to_ui("➡️ 2 Iniciando COPY overview_AI")
    trip["overview_AI"] = [
        generate_copy_trip_overview(day) for day in trip["itinerary"]
    ]
    log_to_ui("✅ 2 COPY overview_AI completado correctamente")

    log_to_ui("➡️ 3 Iniciando COPY bullets_AI")
    trip["bullets_AI"] = generate_copy_whats_included(trip["itinerary"])
    log_to_ui("✅ 3 COPY bullets_AI completado correctamente")

    log_to_ui("➡️ 4 Iniciando COPY context_AI")
    trip["context_AI"] = [
        [p, generate_copy_context(p)] for p in trip["original_destinations"]
    ]
    log_to_ui("✅ 4 COPY context_AI completado correctamente")

    return trip


@tool
async def copy_tool(trip_json: str) -> str:
    """Genera textos enriquecidos con IA para el viaje y sus destinos."""
    trip_json = json.loads(trip_json)
    log_to_ui("➡️ Iniciando COPY")
    trip_json = enrich_trip_with_ai(trip_json)
    log_to_ui("✅ Cada COPY completado correctamente")
    return json.dumps(trip_json)
