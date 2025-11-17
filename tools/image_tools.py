import pandas as pd
from typing import Any, Dict
from langchain.tools import tool
import json
from config import (
    IMG_LIMIT,
)
from utils import normalize_text, load_image_index, fetch_downscale_to_data_url
from utils.logger import log_to_ui


@tool
async def images_action_tool(trip_json: str) -> str:
    """
    Enriquece un viaje con imágenes filtradas, hero y galería optimizada.
    Args:
        trip_json (str): JSON del viaje.
    Returns:
        str: JSON del viaje enriquecido.
    """

    trip_data: Dict[str, Any] = json.loads(trip_json)
    pm_list = trip_data["place_and_months_list"]
    log_to_ui("➡️ Eligiendo imágenes")

    # --- Cargar índice ---
    df = pd.DataFrame(load_image_index())

    # --- Normalización base ---
    for col in ("place", "region", "country"):
        df[f"normalized_{col}"] = df[col].apply(normalize_text)

    results = []

    # --- Filtrado para todos los places ---
    for pm in pm_list:
        place_norm = normalize_text(pm["place"])
        months_set = set(pm["months"])

        df_months = df[
            df["img_months"].apply(lambda lst: any(m in months_set for m in lst))
        ]

        matches = pd.concat(
            [
                df_months[df_months[f"normalized_{c}"] == place_norm]
                for c in ("place", "region", "country")
            ],
            ignore_index=True,
        )
        matches["original_place"] = pm["place"]

        results.append(matches)

    # --- Unificar y deduplicar ---
    merged = pd.concat(results, ignore_index=True)
    merged["img_months"] = merged["img_months"].apply(tuple)
    merged = merged.drop_duplicates().reset_index(drop=True)
    merged["img_months"] = merged["img_months"].apply(list)
    # merged["original_place"] = merged["place"].apply(list)

    # --- HERO ---
    df_hero = merged[merged["orientation"] == "landscape"].head(1)

    if not df_hero.empty:
        trip_data["hero_image"] = fetch_downscale_to_data_url(df_hero.iloc[0]["url"])
        merged = merged.drop(index=df_hero.index).reset_index(drop=True)

    # Si no queda nada para galería
    if merged.empty:
        trip_data["gallery"] = []
        log_to_ui("⚠️ Galería Vacía")
        return json.dumps(trip_data, ensure_ascii=False)

    # --- Ranking para diversificación de actividades y filtrado límite ---
    merged["rank"] = merged.groupby("activity").cumcount() + 1
    merged = merged.sort_values(["rank", "activity"]).head(IMG_LIMIT)

    # --- Procesar URLs ---
    merged["url2"] = merged["url"].apply(fetch_downscale_to_data_url)

    # --- Preparar salida ---
    trip_data["gallery"] = merged.to_dict(orient="records")
    log_to_ui("✅ Imágenes elegidas correctamente")

    return json.dumps(trip_data, ensure_ascii=False)
