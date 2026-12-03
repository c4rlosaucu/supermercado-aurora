import pytest

from ai import llm, chatbot, agente_inventario, agente_comercial
from ai.logs import ultima_recomendacion_inventario

# Cada prueba usa una base temporal sembrada (fixture `base`), no la aurora.db real.
pytestmark = pytest.mark.usefixtures("base")


def test_llm_sin_api_key_devuelve_none(monkeypatch):
    monkeypatch.setenv("LLM_API_KEY", "")
    assert llm.generar("Hola") is None


def test_chatbot_respaldo_responde_kpi(monkeypatch):
    monkeypatch.setattr(chatbot, "generar", lambda *args, **kwargs: None)
    res = chatbot.responder_pregunta("¿Cuál es el ticket promedio del periodo?")
    assert res["modo"] == "Respaldo sin API"
    assert "38,294" in res["respuesta"]
    assert "calcular_kpis" in res["funciones_usadas"]


def test_chatbot_respaldo_sin_informacion(monkeypatch):
    monkeypatch.setattr(chatbot, "generar", lambda *args, **kwargs: None)
    res = chatbot.responder_pregunta("¿Cuál es el sueldo de un empleado?")
    assert res["respuesta"] == chatbot.MENSAJE_SIN_INFO


def test_agentes_interactuan_por_ia_log(monkeypatch):
    monkeypatch.setattr(agente_inventario, "generar", lambda *args, **kwargs: None)
    monkeypatch.setattr(agente_comercial, "generar", lambda *args, **kwargs: None)

    res_inv = agente_inventario.ejecutar_agente_inventario()
    assert res_inv["analisis"]
    assert ultima_recomendacion_inventario() is not None

    res_com = agente_comercial.ejecutar_agente_comercial()
    assert res_com["uso_inventario"] is True
    assert res_com["analisis"]