from datetime import datetime
import io
import json
import base64
import re
from turtle import pd
from typing import Dict, List
import unicodedata
import requests
from PIL import Image


import xml.etree.ElementTree as ET
from config import (
    BASE_URL,
    BEARER_TOKEN,
    DEFAULT_JPEG_QUALITY,
    INDEX_URL,
    LIST_URL,
    # MODO_DEV,
    DUMMY_IMAGES,
    NS,
    THE_BUCKET,
    IMAGES_FILE,
    UPLOAD_URL,
)


# ============================================================
# 🔧 Función: descarga y reduce imagen
# ============================================================
def fetch_downscale_to_data_url(
    url: str, max_w: int = 1600, jpeg_quality: int = DEFAULT_JPEG_QUALITY
) -> str:
    """Descarga, reduce tamaño y devuelve imagen como Data URL (JPEG)."""
    if DUMMY_IMAGES:
        return url
    response = requests.get(url, timeout=60)
    response.raise_for_status()
    img = Image.open(io.BytesIO(response.content)).convert("RGB")

    if img.width > max_w:
        new_h = int(img.height * (max_w / img.width))
        img = img.resize((max_w, new_h), Image.LANCZOS)

    buffer = io.BytesIO()
    img.save(buffer, format="JPEG", quality=jpeg_quality, optimize=True)
    b64 = base64.b64encode(buffer.getvalue()).decode("ascii")
    return f"data:image/jpeg;base64,{b64}"


######
# =====================================
# 🥾 Función: asignar ícono HTML a una actividad
# =====================================
def activity_emoji(activity_name: str) -> str:
    """
    Devuelve un ícono HTML (imagen) correspondiente a una actividad conocida.
    Si no hay coincidencia, devuelve un ícono genérico (pin).

    Args:
        activity_name (str): Nombre o descripción de la actividad.

    Returns:
        str: Etiqueta <img> con ícono representativo.
    """
    icon_map = {
        "hike": '<img src="https://img.icons8.com/?size=25&id=9844&format=png" alt="hike">',
        "ruins": '<img src="https://img.icons8.com/?size=25&id=3PHQT0wWQtBY&format=png" alt="ruins">',
        "flight": '<img src="https://img.icons8.com/ios-filled/25/000000/airplane-take-off.png" alt="flight">',
        "hotel": '<img src="https://img.icons8.com/ios-filled/25/000000/bed.png" alt="hotel">',
        "transport": '<img src="https://img.icons8.com/ios-filled/25/000000/bus.png" alt="transport">',
        "breakfast": '<img src="https://img.icons8.com/ios-filled/25/000000/meal.png" alt="breakfast">',
        "dinner": '<img src="https://img.icons8.com/ios-filled/25/000000/meal.png" alt="dinner">',
        "sunrise": '<img src="https://img.icons8.com/ios-filled/25/000000/sunrise.png" alt="sunrise">',
        "museum": '<img src="https://img.icons8.com/?size=25&id=9887&format=png" alt="museum">',
    }

    activity_name = activity_name.lower()
    for key, icon_html in icon_map.items():
        if key in activity_name:
            return icon_html

    # Ícono genérico por defecto
    return (
        '<img src="https://img.icons8.com/?size=25&id=61010&format=png" alt="activity">'
    )


def generate_activity_emojis(trip_json: dict) -> dict:
    # Generar imágenes por lugar
    activity_emojis = {}

    import json

    with open("data.json", "w") as f:
        json.dump(trip_json, f, ensure_ascii=False, indent=4)
    field = "original_destinations"

    for place in trip_json[field]:  # AQUI
        # Actividades contexto
        acts = [
            act.split(" – ")[1]
            for day in trip_json["itinerary"]
            for act in day["text"]
            if act.startswith(place)
        ]
        acts = ";".join(acts)

        for day in trip_json["itinerary"]:
            for act in day["text"]:
                if act.startswith(place):
                    activity_emojis[act] = activity_emoji(act)
    print(f" > activity_emojis: {activity_emojis}")
    print("=" * 10)
    return trip_json


def get_metadata_object(object_name: str) -> Dict:
    """
    Obtiene los metadatos de un objeto en un bucket de Google Cloud Storage.

    Args:
        object_name (str): Nombre del archivo u objeto en el bucket.

    Returns:
        dict: Diccionario con la metadata del objeto (vacío si no existe).
    """
    meta_url = (
        f"https://storage.googleapis.com/storage/v1/b/{THE_BUCKET}/o/"
        f"{object_name}?fields=metadata"
    )
    response = requests.get(meta_url, timeout=5)
    if response.status_code == 200:
        return response.json().get("metadata", {})
    return {}


def to_kebab_case(text: str) -> str:
    """
    Convierte un texto a kebab-case con soporte para:
    - Acentos y 'ñ'
    - Espacios múltiples → '-'
    - Elimina caracteres no válidos
    """
    if not isinstance(text, str):
        text = str(text)
    text = unicodedata.normalize("NFD", text)
    text = "".join(
        c for c in text if unicodedata.category(c) != "Mn" or c.lower() == "ñ"
    )
    text = text.lower().strip()
    text = re.sub(r"[^a-z0-9ñ]+", " ", text)
    text = re.sub(r"\s+", "-", text)
    return text.strip("-")


def from_kebab_case(text: str) -> str:
    """
    Convierte un texto en kebab-case a formato legible (capitalizado).
    - Reemplaza guiones por espacios.
    - Capitaliza cada palabra.
    - Si la entrada es inválida o vacía, devuelve una cadena vacía.
    """

    if not isinstance(text, str) or not text.strip():
        return ""

    words = text.strip().split("-")
    clean_words = [w.capitalize() for w in words if w]

    return " ".join(clean_words)


def normalize_text(text: str) -> str:
    """
    Normaliza texto para facilitar comparaciones (sin acentos, en minúsculas y sin caracteres especiales).

    Args:
        text (str): Texto de entrada.

    Returns:
        str: Texto normalizado (minúsculas, sin acentos, con espacios reemplazados por guiones bajos).
    """
    if not isinstance(text, str):
        return ""
    text = unicodedata.normalize("NFKD", text.strip().lower())
    text = "".join(c for c in text if not unicodedata.combining(c))
    return re.sub(r"[\s\-\.\+]+", "_", text)


# =====================================
# 📸 Función: carga índice de imágenes
# =====================================
def load_image_index() -> list:
    """
    Carga la lista de imágenes desde config.IMAGES_FILE si existe,
    o recupera el listado del bucket vía XML como fallback.

    Retorna:
        list: Lista de diccionarios con información de cada imagen.
    """
    # -----------------------------
    # Intentar usar índice remoto JSON
    # -----------------------------
    try:
        r = requests.get(INDEX_URL, timeout=5)
        if r.status_code == 200:
            print(f"✅ Usando índice {IMAGES_FILE} desde URL")
            return r.json()
    except requests.RequestException:
        pass

    # -----------------------------
    # Intentar usar JSON local
    # -----------------------------
    import os

    if os.path.exists(IMAGES_FILE):
        print(f"✅ Usando JSON local: {IMAGES_FILE}")
        with open(IMAGES_FILE, "r", encoding="utf-8") as f:
            return json.load(f)

    # -----------------------------
    # Fallback: listado XML del bucket
    # -----------------------------
    print(f"⚠️ No se encontró {IMAGES_FILE}, usando listado XML del bucket")
    try:
        r = requests.get(LIST_URL, timeout=10)
        r.raise_for_status()
        root = ET.fromstring(r.text)
    except requests.RequestException as e:
        print(f"❌ Error al obtener listado XML: {e}")
        return []

    contents = root.findall("s3:Contents", NS)
    images = []

    for item in contents:
        key = item.find("s3:Key", NS).text
        if not key.lower().endswith((".jpg", ".jpeg", ".png", ".webp")):
            continue

        size = int(item.find("s3:Size", NS).text)
        last_modified = item.find("s3:LastModified", NS).text

        # Generar título legible a partir del nombre de archivo
        title = re.sub(r"[-_]", " ", key).split(".")[0].title()

        # Orientación basada en nombre
        orientation = (
            "landscape"
            if any(w in key.lower() for w in ["land", "wide"])
            else "portrait"
        )

        # Obtener metadata desde GCS
        metadata = get_metadata_object(key)
        place = metadata.get("place", "")
        region = metadata.get("region", "")
        if region == "central-zone":
            region = "central"

        country = metadata.get("country", "")
        activity = metadata.get("activity", "")
        if activity == "flyfishing":
            activity = "fly-fishing"
        elif activity == "kayac":
            activity = "kayaking"

        season = metadata.get("season", "january,february,march,april,may,june,july,august,september,october,november,december")
        images.append(
            {
                "filename": key,
                "url": BASE_URL + key,
                "gcs_uri": f"gs://{THE_BUCKET}/{key}",
                "title": title,
                "orientation": orientation,
                "size": size,
                "last_modified": last_modified,
                "season": season,
                "img_months": season.split(","),
                "place": place,
                "region": region,
                "country": country,
                "activity": activity,
            }
        )

    print(f"📸 Encontradas {len(images)} imágenes en el bucket.")

    # Guardar JSON local para futuros usos
    try:
        with open(IMAGES_FILE, "w", encoding="utf-8") as f:
            json.dump(images, f, indent=2, ensure_ascii=False)
        print(f"✅ Guardado {IMAGES_FILE}")
    except Exception as e:
        print(f"❌ Error al guardar {IMAGES_FILE}: {e}")

    return images


####


def months_between(start: str, end: str) -> List[str]:
    """
    Devuelve una lista de meses (en inglés, lowercase) entre dos fechas (inclusive).
    Si las fechas son inválidas o vacías, devuelve una lista vacía.
    Compatible con formatos tipo 'YYYY-MM-DD' o 'YYYY-MM'.
    """

    def parse_date(date_str: str):
        if not date_str:
            return None
        for fmt in ("%Y-%m-%d", "%Y-%m"):
            try:
                return datetime.strptime(date_str, fmt)
            except ValueError:
                continue
        return None

    start_dt = parse_date(start)
    end_dt = parse_date(end)
    if not start_dt or not end_dt:
        return []

    # Asegurar orden cronológico
    if start_dt > end_dt:
        start_dt, end_dt = end_dt, start_dt

    months = []
    year, month = start_dt.year, start_dt.month

    while (year < end_dt.year) or (year == end_dt.year and month <= end_dt.month):
        month_name = datetime(year, month, 1).strftime("%B").lower()
        months.append(month_name)

        # avanzar un mes
        month += 1
        if month > 12:
            month = 1
            year += 1

    return months


def months_between0(start: str, end: str) -> List[str]:
    """
    Devuelve una lista de meses (en inglés, lowercase) entre dos fechas (inclusive).
    Si las fechas son inválidas o vacías, devuelve una lista vacía.
    Compatible con formatos tipo 'YYYY-MM-DD' o 'YYYY-MM'.
    """

    MONTHS_EN = [
        "january",
        "february",
        "march",
        "april",
        "may",
        "june",
        "july",
        "august",
        "september",
        "october",
        "november",
        "december",
    ]

    if not start or not end:
        print("FALTA!!!")
        return []

    try:
        start_dt = pd.to_datetime(start, errors="coerce")
        end_dt = pd.to_datetime(end, errors="coerce")

        if pd.isna(start_dt) or pd.isna(end_dt):
            return []

        # Asegurar orden cronológico
        if start_dt > end_dt:
            start_dt, end_dt = end_dt, start_dt

        months = []
        current = datetime(start_dt.year, start_dt.month, 1)
        end_month = datetime(end_dt.year, end_dt.month, 1)

        # Bucle inclusivo
        while current <= end_month:
            months.append(MONTHS_EN[current.month - 1])
            next_month = 1 if current.month == 12 else current.month + 1
            next_year = current.year + (1 if current.month == 12 else 0)
            current = datetime(next_year, next_month, 1)

        return months

    except Exception:
        return []


def upload_pdf(
    pdf_bytes,
    candidate_id="tester",
    file_name="patagonia-demo.pdf",
    proposal_id="gallery-demo",
):
    import requests

    files = {"pdf": (file_name, pdf_bytes, "application/pdf")}
    params = {
        "candidate_id": candidate_id,
        "file_name": file_name,
        "proposal_id": proposal_id,
    }
    headers = {"Authorization": f"Bearer {BEARER_TOKEN}"}
    r = requests.post(
        UPLOAD_URL, params=params, files=files, headers=headers, timeout=120
    )
    r.raise_for_status()
    return r.json()
