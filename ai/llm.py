import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()


def generar(prompt: str, system_instruction: str = "", herramientas: list | None = None) -> str | None:
    """Llama a Gemini con o sin herramientas. Devuelve None si falta API key o falla."""
    api_key = os.getenv("LLM_API_KEY", "").strip()
    modelo = os.getenv("LLM_MODEL", "").strip() or "gemini-3.5-flash-lite"

    if not api_key:
        return None

    try:
        client = genai.Client(
            api_key=api_key,
            http_options=types.HttpOptions(timeout=15000),
        )
        config = types.GenerateContentConfig(
            temperature=0.2,
            system_instruction=system_instruction or None,
            tools=herramientas if herramientas else None,
        )
        respuesta = client.models.generate_content(
            model=modelo,
            contents=prompt,
            config=config,
        )
        return (respuesta.text or "").strip() or None
    except Exception:
        return None