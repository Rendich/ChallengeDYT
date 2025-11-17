from langchain.tools import tool
import pandas as pd
import json
from config import HERO_IMAGE

from utils.utils import generate_activity_emojis, normalize_text
from utils.logger import log_error, log_to_ui
from utils.utils import months_between


@tool
async def csv_to_json_tool(csv_path: str) -> str:
    """Convierte un CSV de itinerarios a JSON estructurado para IA."""
    try:
        log_to_ui("➡️ CSV → JSON")
        df = pd.read_csv(csv_path, encoding="utf-8")

        required_cols = {"trip_id", "start_date", "end_date", "place", "item", "detail"}
        missing = required_cols - set(df.columns)
        if missing:
            raise ValueError(f"Faltan columnas requeridas: {', '.join(missing)}")

        # Derivar 'months' basado en start_date y end_date
        if {"start_date", "end_date"}.issubset(df.columns):
            df["months"] = df.apply(
                lambda row: months_between(row["start_date"], row["end_date"]),
                axis=1,
            )

        df["start_date"] = pd.to_datetime(df["start_date"], errors="coerce")
        df["end_date"] = pd.to_datetime(df["end_date"], errors="coerce")
        start_date, end_date = df["start_date"].min(), df["end_date"].max()
        df["place"] = df["place"].str.strip()

        df["activity_text"] = df.apply(
            lambda r: f"{r['item']} en {r['place']}: {r['detail']}", axis=1
        )

        itinerary = []
        for day in pd.date_range(start=start_date, end=end_date):
            day_str = day.strftime("%Y-%m-%d")
            mask = (df["start_date"] <= day) & (df["end_date"] >= day)
            activities = df.loc[mask, "activity_text"].dropna().tolist() or [
                "Día libre"
            ]
            itinerary.append({"day": day_str, "text": activities})

        # total_days = (end_date - start_date).days + 1
        # Obtener meses y lugares únicos
        df_grouped = (
            df.groupby("place", as_index=False).agg(
                {"months": lambda m: sorted(set(sum(m, [])))}
            )  # 'sum' concatena listas
        )
        place_and_months_list = df_grouped.to_dict(orient="records")

        trip_json = {
            "title": "Dip Your Trip - Compelling visual proposal",
            "hero_image": HERO_IMAGE,
            "original_content": str(df.to_dict(orient="records")),
            "destinations": [
                normalize_text(p) for p in df["place"].dropna().unique().tolist()
            ],
            "original_destinations": df["place"].dropna().unique().tolist(),
            "bullets": [f"INCLUYE {i}" for i in range(5)],
            "itinerary": itinerary,
            "place_and_months_list": place_and_months_list,
            "start_date": start_date.strftime("%Y-%m-%d"),
            "end_date": end_date.strftime("%Y-%m-%d"),
        }

        log_to_ui("✅ CSV → JSON completado correctamente")

        return json.dumps(trip_json)

    except Exception as e:
        return json.dumps({"error": log_error(e, "csv_to_json_tool")})
