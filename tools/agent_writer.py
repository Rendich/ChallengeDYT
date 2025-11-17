from datetime import datetime

from langchain_ollama.llms import OllamaLLM
from langchain_core.prompts import ChatPromptTemplate
from ollama import ChatResponse, chat

from config import MODEL, MODO_DEV, SEED_MODEL, TEMPERATURE_MODEL
import json


model = OllamaLLM(model=MODEL)


# ============================================================
# ✍️ IA: generación de textos
# ============================================================

SYSTEM_PROMPT = """
Eres un redactor de marketing turístico experto.
Genera textos breves y evocadores sin emojis ni formato.
"""

context_template = ChatPromptTemplate.from_messages(
    [
        ("system", SYSTEM_PROMPT),
        (
            "user",
            "Redacta un texto inspirador (máx. 20 palabras) sobre este LUGAR: {details}",
        ),
    ]
)

include_template = ChatPromptTemplate.from_messages(
    [
        ("system", SYSTEM_PROMPT),
        ("user", "Genera una lista <ul><li></li></ul> atractiva basada en: {details}"),
    ]
)

title_template = ChatPromptTemplate.from_messages(
    [
        ("system", SYSTEM_PROMPT),
        ("user", "Genera un título atractivo con los lugares: {details}"),
    ]
)


def log_ollama_event(event_type: str, content: str):
    """
    Registra en consola eventos de llamadas a Ollama con timestamp.
    """
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    separator = "-" * 60
    print(f"\n[{ts}] {event_type.upper()}\n{separator}\n{content}\n{separator}\n")


def generar_texto_ollama(prompt: str, format: str = None) -> str:
    """
    Genera texto usando Ollama (v1.0.0) con soporte para SYSTEM_PROMPT
    y logging detallado en consola.
    """
    if MODO_DEV:
        return f"""TEXTO para PROMPT {prompt[:20]}"""

    try:
        # Construcción de mensajes con system prompt
        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": prompt},
        ]

        # log_ollama_event("PROMPT", f"SYSTEM_PROMPT:\n{config.SYSTEM_PROMPT}\n\nUSER_PROMPT:\n{prompt}")
        if format:
            # Llamada a Ollama
            response: ChatResponse = chat(
                model=MODEL,
                messages=messages,
                options={"temperature": TEMPERATURE_MODEL, "seed": SEED_MODEL + 1},
                format=format,
            )
        else:
            # Llamada a Ollama
            response: ChatResponse = chat(
                model=MODEL,
                messages=messages,
                options={"temperature": TEMPERATURE_MODEL, "seed": SEED_MODEL + 1},
            )

        # Extracción del contenido
        content = getattr(response.message, "content", None)
        if content:
            content = content.strip()
            if content.startswith('"') and content.endswith('"'):
                content = content[1:-1]
            log_ollama_event("RESPONSE", content)
            return content
        else:
            log_ollama_event("RESPONSE_EMPTY", "⚠️ Ollama no devolvió contenido.")
            return "⚠️ Ollama no devolvió contenido."

    except Exception as e:
        error_msg = f"⚠️ Error llamando a Ollama: {e}"
        log_ollama_event("ERROR", error_msg)
        return error_msg


# Función para generar el título
def generate_copy_front_page(viaje_json: dict) -> str:
    if MODO_DEV:
        return "generate_copy_front_page"
    n_words: int = 10
    PROMPT_FRONT_PAGE = f"""
    Genera UN TÍTULO corto (**{n_words} palabras máximo**) y atractivo para un viaje basado en la siguiente información del viaje. 
    El tono debe ser cálido, conciso y premium, orientado a la venta, destacando lo más importante del destino sin mencionar precios ni vendedores. 
    El TÍTULO no debe exceder las {n_words} palabras, y debe ser claro y concreto.

    **Datos del viaje:**
    {json.dumps(viaje_json, ensure_ascii=False, indent=2)}

    **Instrucciones:**  
    - Utiliza un tono cálido y amigable, pero premium.  
    - Resalta lo más atractivo del destino, actividades o características del viaje sin hacer promesas de precios o vendedores.
    - Hazlo corto, **{n_words} palabras máximo**, concreto y persuasivo.  
    - DA SOLO LA RESPUESTA.
    """

    # Generar el título utilizando la herramienta de generación de texto (como Ollama)
    return generar_texto_ollama(PROMPT_FRONT_PAGE)


# Función para generar el subtítulo
def generate_copy_subtitle0(viaje_json: dict) -> str:
    if MODO_DEV:
        return "generate_copy_SUBTITLE"

    n_words: int = 20
    PROMPT_SUBTITLE = f"""
    Genera UN SUBTÍTULO corto (**{n_words} palabras máximo**) y atractivo para un viaje basado en la siguiente información del viaje. 
    El tono debe ser cálido, conciso y premium, orientado a la venta, destacando lo más importante del destino sin mencionar precios ni vendedores. 
    El SUBTÍTULO no debe exceder las {n_words} palabras, y debe ser claro y concreto.

    **Datos del viaje:**
    {json.dumps(viaje_json, ensure_ascii=False, indent=2)}

    **Instrucciones:**  
    - Utiliza un tono cálido y amigable, pero premium.  
    - Resalta lo más atractivo del destino, actividades o características del viaje sin hacer promesas de precios o vendedores.
    - Hazlo corto, **{n_words} palabras máximo**, concreto y persuasivo.  
    - DA SOLO LA RESPUESTA.
    """

    # Generar el título utilizando la herramienta de generación de texto (como Ollama)
    return generar_texto_ollama(PROMPT_SUBTITLE)


# Función para generar el subtítulo
def generate_copy_subtitle(viaje_json: dict) -> str:
    n_words: int = 50
    PROMPT_SUBTITLE = f"""
    Genera UN SUBTÍTULO corto (máximo {n_words} palabras) y atractivo para un viaje, basado exclusivamente en la información proporcionada.

    El tono debe ser cálido, conciso y premium, orientado a la venta, destacando lo esencial del destino sin mencionar precios, vendedores ni elementos ajenos al contenido.

    **Datos del viaje:**
    {json.dumps(viaje_json, ensure_ascii=False, indent=2)}

    **Instrucciones obligatorias:**
    - Produce SOLO texto plano.  
    - NO uses emojis, emoticonos, símbolos decorativos ni signos innecesarios.  
    - Mantén un tono cálido, amigable y premium.  
    - Destaca lo más atractivo del destino y actividades sin exagerar ni inventar.  
    - El subtítulo debe ser concreto, claro y persuasivo.  
    - Máximo {n_words} palabras.  
    - NO incluyas explicaciones, listas, títulos ni comentarios.  
    - **Escribe únicamente el subtítulo final.**

    **Formato de salida:**
    [solo el subtítulo, en texto plano, sin emojis, máximo {n_words} palabras]
    """
    # Generar el título utilizando la herramienta de generación de texto (como Ollama)
    return generar_texto_ollama(PROMPT_SUBTITLE)


# Función para generar el día a día.
def generate_copy_trip_overview0(viaje_json: dict) -> str:
    if MODO_DEV:
        return "generate_copy_trip_overview"
    n_words: int = 60
    PROMPT_TRIP_OVERVIEW = f"""
### Rol del modelo
Eres un asistente experto en redacción de itinerarios de viaje, especializado en generar descripciones cálidas, precisas y fieles a los datos entregados.
Genera un resumen de máximo {60} palabras para este día:

{json.dumps(viaje_json, ensure_ascii=False, indent=2)}

"""
    # Generar el título utilizando la herramienta de generación de texto (como Ollama)
    return generar_texto_ollama(PROMPT_TRIP_OVERVIEW)


# Función para generar el día a día.
def generate_copy_trip_overview(viaje_json: dict) -> str:
    if MODO_DEV:
        return "generate_copy_trip_overview"
    n_words: int = 60
    PROMPT_TRIP_OVERVIEW = f"""
    ### Rol del modelo
    Eres un asistente experto en redacción de itinerarios de viaje. Tu tarea es generar una descripción cálida, clara y fiel a los datos entregados.

    Genera un único párrafo descriptivo de máximo {n_words} palabras sobre este día, basado estrictamente en la información proporcionada.

    **Datos del viaje:**
    {json.dumps(viaje_json, ensure_ascii=False, indent=2)}

    **Instrucciones obligatorias:**
    - NO incluyas títulos, encabezados, etiquetas ni frases como "Resumen del día".
    - NO uses listas, viñetas, introducciones ni explicaciones.
    - Escribe únicamente la descripción final, en un único párrafo.
    - Mantén un tono cálido, preciso y orientado a destacar lo esencial.
    - No inventes información que no esté en los datos.

    **Formato de salida:**
    [solo un párrafo descriptivo, en texto plano, máximo {n_words} palabras]
    """

    # Generar el título utilizando la herramienta de generación de texto (como Ollama)
    return generar_texto_ollama(PROMPT_TRIP_OVERVIEW)


# Función para generar el título
def generate_copy_whats_included(viaje_json: dict) -> str:
    if MODO_DEV:
        return "generate_copy_whats_included"
    PROMPT_WHATS_INCLUDED = f"""
### Rol
Eres un asistente experto en viajes.  
Tu tarea es analizar el JSON del itinerario y crear una lista HTML con lo que incluye el viaje.

### Instrucciones
1. Agrupa elementos similares (como vuelos, noches de hotel, excursiones).
2. Cada ítem debe ser claro y tener **máximo 10 palabras**.
3. Usa solo los datos del JSON, no inventes ni supongas nada.
4. Responde con **máximo 20 ítems**.
5. Usa **HTML válido**:
   <ul>
     <li>Texto del ítem</li>
   </ul>
6. No pongas texto fuera del bloque <ul>...</ul>.
7. Si no hay datos, deja el bloque vacío.

### Datos del viaje

{json.dumps(viaje_json, ensure_ascii=False, indent=2)}

Ejemplo de salida:
<ul>
  <li>2 vuelos internos (Santiago - Puerto Varas, Puerto Varas - Puerto Natales)</li>
  <li>5 noches de alojamiento en hoteles locales</li>
  <li>Excursión guiada al Parque Nacional Torres del Paine</li>
  <li>Desayuno diario incluido</li>
  <li>Traslados aeropuerto-hotel</li>
</ul>

Salida
"""

    return (
        generar_texto_ollama(PROMPT_WHATS_INCLUDED)
        .replace("```html", "")
        .replace("```", "")
    )


def generate_copy_context(viaje_json: dict) -> str:
    if MODO_DEV:
        return "generate_copy_context"
    PROMPT_CONTEXT = f"""
Redacta **2 párrafos breves y distintos** sobre el siguiente viaje, basadas en la información proporcionada.  
Cada párrafo debe tener un máximo total de **40 palabras**.  
El tono debe ser **cálido, evocador y premium**, inspirado en experiencias y sensaciones únicas.

**Formato de salida (OBLIGATORIO):**
- Devuelve exclusivamente el siguiente formato HTML:
  <span>[primer párrafo]</span><br>
  <span>[segundo párrafo]</span>
- No agregues títulos, numeraciones, encabezados, ni texto enriquecido ni etiquetas.  
- No uses Markdown ni símbolos especiales (#, *, -, etc.).

**Contenido:**
- No menciones el nombre del destino ni lugares específicos.  
- No incluyas precios, descuentos ni vendedores.  
- Usa un lenguaje fluido, emocional y elegante, centrado en lo más atractivo del viaje.

**Datos del viaje:**
{json.dumps(viaje_json, ensure_ascii=False, indent=2)}
"""

    # Generar el título utilizando la herramienta de generación de texto (como Ollama)
    return (
        generar_texto_ollama(PROMPT_CONTEXT).replace("```json", "").replace("```", "")
    )
