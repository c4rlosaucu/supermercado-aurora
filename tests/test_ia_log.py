"""Pruebas del registro de respuestas de la IA."""
import re

import pytest

from services import listar_ia_log, registrar_ia_log, ultimo_ia_log


def test_registrar_y_leer_el_ultimo(base):
    log_id = registrar_ia_log("chatbot", "¿Qué falta?", ["productos_bajo_minimo"], "Faltan 8 productos.")
    ultimo = ultimo_ia_log("chatbot")
    assert ultimo["id"] == log_id
    assert ultimo["entrada"] == "¿Qué falta?"
    assert ultimo["funciones_usadas"] == "productos_bajo_minimo"
    assert ultimo["respuesta"] == "Faltan 8 productos."
    assert re.fullmatch(r"\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}", ultimo["fecha"])


def test_funciones_usadas_acepta_lista_texto_o_nada(base):
    registrar_ia_log("chatbot", "a", ["calcular_kpis", "ventas_por_producto"], "r1")
    assert ultimo_ia_log("chatbot")["funciones_usadas"] == "calcular_kpis, ventas_por_producto"
    registrar_ia_log("chatbot", "b", "calcular_kpis", "r2")
    assert ultimo_ia_log("chatbot")["funciones_usadas"] == "calcular_kpis"
    registrar_ia_log("agente_inventario", None, None, "Hallazgos")
    ultimo = ultimo_ia_log("agente_inventario")
    assert ultimo["entrada"] is None and ultimo["funciones_usadas"] is None


def test_ultimo_es_por_origen_y_none_si_no_hay(base):
    assert ultimo_ia_log("agente_comercial") is None
    registrar_ia_log("agente_inventario", None, None, "Inventario v1")
    registrar_ia_log("agente_inventario", None, None, "Inventario v2")
    registrar_ia_log("chatbot", "x", None, "otra cosa")
    assert ultimo_ia_log("agente_inventario")["respuesta"] == "Inventario v2"
    assert ultimo_ia_log("agente_comercial") is None


def test_listar_orden_filtro_y_limite(base):
    for i in range(5):
        registrar_ia_log("chatbot", f"p{i}", None, f"r{i}")
    registrar_ia_log("agente_comercial", None, None, "comercial")
    todos = listar_ia_log()
    assert [r["respuesta"] for r in todos][:2] == ["comercial", "r4"]
    assert len(listar_ia_log("chatbot")) == 5
    assert len(listar_ia_log("chatbot", limite=2)) == 2
    assert listar_ia_log("agente_inventario") == []


@pytest.mark.parametrize("args, mensaje", [
    (("otro", "x", None, "r"), "origen"),
    (("chatbot", "x", None, ""), "vacía"),
    (("chatbot", "x", None, "   "), "vacía"),
    (("chatbot", "x", None, None), "vacía"),
])
def test_registrar_rechaza_datos_invalidos(base, args, mensaje):
    with pytest.raises(ValueError, match=mensaje):
        registrar_ia_log(*args)
    assert listar_ia_log() == []


def test_consultas_rechazan_datos_invalidos(base):
    with pytest.raises(ValueError, match="origen"):
        ultimo_ia_log("otro")
    with pytest.raises(ValueError, match="origen"):
        listar_ia_log("otro")
    with pytest.raises(ValueError, match="mayor que 0"):
        listar_ia_log(limite=0)
