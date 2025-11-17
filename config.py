from pathlib import Path
import os
from datetime import datetime

MODO_DEV = False  # variable auxiliar para acelerar el testing en desarrollo
DUMMY_IMAGES = False  # para pruebas con imagenes originalmente chicas

# ============================================================
# 📂 Configuración de rutas
# ============================================================
BASE_DIR = Path(__file__).parent
TEMPLATE_DIR = BASE_DIR / "templates"
TEMPLATE_FILE = "base.html"
TEMPLATE_PATH = TEMPLATE_DIR / TEMPLATE_FILE

DATA_DIR = BASE_DIR / "data"

CSV_FILE = DATA_DIR / "input.csv"
HTML_FILE = DATA_DIR / "salida.html"
PDF_FILE = (
    DATA_DIR / f"propuesta {datetime.today().strftime('%Y-%m-%d %H_%M_%S')}.pdf"
    if not MODO_DEV
    else DATA_DIR / "propuesta.pdf"
)
IMAGES_FILE = DATA_DIR / "images.json"

IMAGES_CACHE_DIR = BASE_DIR / "imgs"

HERO_IMAGE = "https://fastly.picsum.photos/id/377/1200/675.jpg?hmac=9tX092GsrhDwe-KVMC-QaO5qibDr9_hAxPnp0KxbQro"

# =====================================
# 🔧 CONFIGURACIÓN GLOBAL Y UTILIDADES
# =====================================
THE_BUCKET: str = "dyt-challenge-images"
BASE_URL: str = f"https://storage.googleapis.com/{THE_BUCKET}/"
INDEX_URL: str = BASE_URL + "images.json"
LIST_URL: str = BASE_URL + "?delimiter=/"
NS: dict = {"s3": "http://doc.s3.amazonaws.com/2006-03-01"}

BEARER_TOKEN: str = os.getenv("CHALLENGE_TOKEN", "supersecret")
UPLOAD_URL: str = os.getenv(
    "UPLOAD_URL", "https://pdf-upload-mld2s2qvcq-uc.a.run.app/upload"
)


MODEL = "qwen2.5:1.5b"
BASE_URL_MODEL = "http://localhost:11434"
API_KEY_MODEL = "ollama"
TEMPERATURE_MODEL = 0
SEED_MODEL = 14
# ============================================================
# Otros
# ============================================================

DEFAULT_JPEG_QUALITY = 30

TEMPLATE_DEMO = "Responde {texto} "
IMG_LIMIT: int = 3
