from datetime import date
from services import ventas_por_producto, ventas_por_sucursal, calcular_kpis
from ai.llm import generar
from ai.logs import registrar_log, ultima_recomendacion_inventario

FECHA_INICIO_DEMO = "2026-09-02"
FECHA_FIN_DEMO = "2026-11-30"


def ejecutar_agente_comercial(desde: str | None = None, hasta: str | None = None) -> dict:
    """Analiza ventas y KPI, lee la alerta del agente de inventario y propone acciones comerciales."""
    desde = desde or FECHA_INICIO_DEMO
    hasta = hasta or max(date.today().isoformat(), FECHA_FIN_DEMO)

    v_prod = ventas_por_producto(desde, hasta)
    v_suc = ventas_por_sucursal(desde, hasta)
    kpis = calcular_kpis(desde, hasta)
    log_inv = ultima_recomendacion_inventario()

    texto_inventario = log_inv["respuesta"] if log_inv else "Sin análisis previo del agente de inventario."

    # Excluir productos mencionados en la última alerta de inventario
    productos_en_riesgo = [p["producto"] for p in v_prod if p["producto"].lower() in texto_inventario.lower()]
    seguros_para_promo = [p for p in v_prod if p["producto"] not in productos_en_riesgo]
    baja_venta_seguros = sorted(seguros_para_promo, key=lambda x: x.get("unidades", 0))[:5]
    top_ventas = sorted(v_prod, key=lambda x: x.get("ingresos", 0), reverse=True)[:5]

    prompt = (
        "Actúa como Analista Comercial de SuperMercado Aurora.\n"
        f"Periodo: {desde} a {hasta}.\n"
        f"KPI del periodo: {kpis}\n"
        f"Ventas por sucursal: {v_suc}\n"
        f"Top productos por ingresos: {top_ventas}\n"
        f"Última recomendación del Agente de Inventario (NO promocionar estos productos): {texto_inventario}\n"
        f"Productos seguros con bajas ventas candidatos a promoción: {baja_venta_seguros}\n"
        "Instrucciones: 1) Cita los KPI usados. 2) Menciona explícitamente qué productos excluiste por alerta del Agente de Inventario. "
        "3) Propón 3 acciones comerciales concretas."
    )
    texto = generar(prompt, system_instruction="Eres un analista comercial. Usa solo los datos provistos, en español.")
    modo = "Gemini API"

    if texto is None:
        modo = "Respaldo sin API"
        excluidos = ", ".join(productos_en_riesgo) if productos_en_riesgo else "ninguno identificado"
        candidatos = ", ".join(p["producto"] for p in baja_venta_seguros) or "sin datos"
        texto = (
            f"**Análisis Comercial ({desde} a {hasta}) — modo respaldo sin API**\n\n"
            f"- **KPI consultados:** Ventas totales ${kpis.get('ventas_totales', 0):,} COP | "
            f"Ticket promedio ${kpis.get('ticket_promedio', 0):,} COP | "
            f"Margen bruto {kpis.get('margen_bruto', 0)}% | "
            f"Baja rotación: {kpis.get('productos_baja_rotacion', 0)} productos.\n"
            f"- **Coordinación con Agente de Inventario:** se excluyen de promociones por riesgo de agotamiento: {excluidos}.\n"
            f"- **Acción sugerida:** activar descuentos o combos en productos con baja salida y stock disponible ({candidatos}) "
            f"y reforzar campañas en la sucursal con menores ingresos."
        )

    registrar_log(
        origen="agente_comercial",
        entrada=f"Análisis comercial ({desde} a {hasta})",
        funciones_usadas=["ventas_por_producto", "ventas_por_sucursal", "calcular_kpis", "ia_log:agente_inventario"],
        respuesta=texto,
    )
    return {
        "analisis": texto,
        "uso_inventario": log_inv is not None,
        "excluidos": productos_en_riesgo,
        "modo": modo,
    }