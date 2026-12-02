from services import productos_bajo_minimo, stock_por_sucursal
from ai.llm import generar
from ai.logs import registrar_log


def ejecutar_agente_inventario(sucursal_id: int | None = None) -> dict:
    """Prioriza reposición por mayor faltante, sugiere cantidades y guarda en ia_log."""
    bajo_minimo = productos_bajo_minimo(sucursal_id=sucursal_id)
    stock_total = stock_por_sucursal(sucursal_id=sucursal_id)

    # Priorizar: primero agotados (stock == 0), luego mayor faltante
    priorizados = sorted(
        bajo_minimo,
        key=lambda x: (0 if x.get("stock", 0) == 0 else 1, -x.get("faltante", 0)),
    )

    recomendaciones = []
    for item in priorizados:
        faltante = item.get("faltante", 0)
        stock_min = item.get("stock_minimo", 0)
        # Criterio: cubrir el faltante más un colchón del 50% del stock mínimo
        sugerido = faltante + max(1, int(stock_min * 0.5))
        recomendaciones.append({
            "producto": item["producto"],
            "sucursal": item["sucursal"],
            "stock_actual": item["stock"],
            "stock_minimo": stock_min,
            "faltante": faltante,
            "cantidad_sugerida": sugerido,
        })

    if not recomendaciones:
        texto = "No se detectaron productos bajo el stock mínimo. No se requiere reposición urgente."
        registrar_log("agente_inventario", f"sucursal_id={sucursal_id}", ["productos_bajo_minimo", "stock_por_sucursal"], texto)
        return {"analisis": texto, "datos": [], "modo": "Reglas"}

    prompt = (
        "Redacta un informe breve y accionable como Analista de Inventario de SuperMercado Aurora.\n"
        f"Total de registros evaluados en inventario: {len(stock_total)}.\n"
        f"Productos prioritarios para reposición (ordenados por riesgo de agotamiento y mayor faltante): {recomendaciones[:10]}\n"
        "Explica el criterio de priorización (agotados primero, luego mayor faltante; cantidad sugerida = faltante + 50% del mínimo) "
        "y enumera los productos en riesgo claramente por su nombre exacto."
    )
    texto = generar(prompt, system_instruction="Eres un analista de inventario. Usa solo los datos provistos, en español.")
    modo = "Gemini API"

    if texto is None:
        modo = "Respaldo sin API"
        lineas = [
            f"- **{r['producto']}** ({r['sucursal']}): stock {r['stock_actual']} / mín {r['stock_minimo']} -> sugerido reponer **{r['cantidad_sugerida']} uds**."
            for r in recomendaciones[:10]
        ]
        texto = (
            "**Análisis de Inventario (modo respaldo sin API)**\n\n"
            "Criterio: se priorizan primero los productos agotados (stock 0) y luego los de mayor faltante. "
            "La cantidad sugerida cubre el faltante más un margen de seguridad del 50% del stock mínimo.\n\n"
            + "\n".join(lineas)
        )

    registrar_log(
        origen="agente_inventario",
        entrada=f"Análisis de inventario (sucursal_id={sucursal_id})",
        funciones_usadas=["productos_bajo_minimo", "stock_por_sucursal"],
        respuesta=texto,
    )
    return {"analisis": texto, "datos": recomendaciones, "modo": modo}