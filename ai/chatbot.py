from ai.llm import generar
from ai.logs import registrar_log
from ai.tools import (
    HERRAMIENTAS_CHATBOT,
    reiniciar_traza,
    obtener_traza,
    consultar_ventas_por_producto,
    consultar_productos_bajo_minimo,
    consultar_ventas_por_sucursal,
    consultar_pedidos,
    consultar_kpis,
)

MENSAJE_SIN_INFO = "No tengo información suficiente en el sistema para responder eso."

SYSTEM_PROMPT_CHATBOT = f"""
Eres el asistente de datos del ERP SuperMercado Aurora.
Reglas estrictas:
1. Responde SOLO usando los resultados de las funciones disponibles. Nunca inventes cifras, productos, sucursales ni datos externos.
2. Si la pregunta es sobre temas ajenos al sistema (clima, sueldos, noticias) o sobre una sucursal/entidad que no existe en los datos devueltos, responde exactamente:
"{MENSAJE_SIN_INFO}"
3. Presenta los montos en pesos colombianos (COP) de forma clara y concisa en español.
"""


def _respaldo_sin_api(pregunta: str) -> str:
    """Respaldo determinista por palabras clave usando directamente services/."""
    p = pregunta.lower()

    if any(k in p for k in ["mayor volumen", "más vendidos", "mas vendidos", "top producto"]):
        datos = sorted(consultar_ventas_por_producto(), key=lambda x: x.get("unidades", 0), reverse=True)[:5]
        if not datos:
            return MENSAJE_SIN_INFO
        lineas = [f"- {d['producto']}: {d.get('unidades', 0)} uds (${d.get('ingresos', 0):,} COP)" for d in datos]
        return "Productos con mayor volumen de ventas (modo respaldo sin API):\n" + "\n".join(lineas)

    if any(k in p for k in ["agotamiento", "bajo mínimo", "bajo minimo", "reponer", "stock bajo"]):
        datos = consultar_productos_bajo_minimo()
        if not datos:
            return "Actualmente no hay productos bajo el stock mínimo."
        lineas = [f"- {d['producto']} ({d['sucursal']}): stock {d['stock']}, mínimo {d['stock_minimo']} (faltante: {d['faltante']})" for d in datos[:10]]
        return "Productos con riesgo de agotamiento (modo respaldo sin API):\n" + "\n".join(lineas)

    if any(k in p for k in ["menor nivel de ventas", "sucursal", "menos vende"]):
        datos = sorted(consultar_ventas_por_sucursal(), key=lambda x: x.get("ingresos", 0))
        if not datos:
            return MENSAJE_SIN_INFO
        menor = datos[0]
        return f"La sucursal con menor nivel de ventas es **{menor['sucursal']}** con ${menor.get('ingresos', 0):,} COP en {menor.get('ventas', 0)} ventas (modo respaldo sin API)."

    if any(k in p for k in ["proveedor", "pedido", "pendiente"]):
        datos = consultar_pedidos(estado="pendiente")
        if not datos:
            return "No hay pedidos de compra pendientes en este momento."
        lineas = [f"- Pedido #{d['id']} | Proveedor: {d['proveedor']} | Sucursal: {d['sucursal']} | Fecha: {d['fecha_creacion']}" for d in datos]
        return "Pedidos pendientes a proveedores (modo respaldo sin API):\n" + "\n".join(lineas)

    if any(k in p for k in ["ticket promedio", "clientes recurrentes", "baja rotación", "baja rotacion", "margen", "kpi"]):
        kpis = consultar_kpis()
        return (
            "Resumen de KPI del periodo (modo respaldo sin API):\n"
            f"- Ventas totales: ${kpis.get('ventas_totales', 0):,} COP\n"
            f"- Ticket promedio: ${kpis.get('ticket_promedio', 0):,} COP\n"
            f"- Nivel de agotamiento: {kpis.get('nivel_agotamiento', 0)}%\n"
            f"- Margen bruto: {kpis.get('margen_bruto', 0)}%\n"
            f"- Productos de baja rotación: {kpis.get('productos_baja_rotacion', 0)}\n"
            f"- Clientes recurrentes: {kpis.get('clientes_recurrentes', 0)}\n"
            f"- Pedidos pendientes: {kpis.get('pedidos_pendientes', 0)}"
        )

    return MENSAJE_SIN_INFO


def responder_pregunta(pregunta: str) -> dict:
    """Procesa una consulta del usuario, registra en ia_log y devuelve respuesta + metadatos."""
    reiniciar_traza()
    respuesta = generar(
        prompt=pregunta,
        system_instruction=SYSTEM_PROMPT_CHATBOT,
        herramientas=HERRAMIENTAS_CHATBOT,
    )
    modo = "Gemini API"

    if respuesta is None:
        reiniciar_traza()
        respuesta = _respaldo_sin_api(pregunta)
        modo = "Respaldo sin API"

    funciones = obtener_traza()
    registrar_log("chatbot", pregunta, funciones, respuesta)
    return {
        "respuesta": respuesta,
        "funciones_usadas": funciones,
        "modo": modo,
    }