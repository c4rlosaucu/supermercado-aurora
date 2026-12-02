"""Cálculo de los KPI del dashboard.

VERSIÓN DE EJEMPLO (stub): devuelve los valores del periodo completo de demostración.
Ver docs/kpis.md para la definición y fórmula de cada KPI.
"""


def calcular_kpis(desde: str, hasta: str, sucursal_id: int | None = None) -> dict:
    """Devuelve un diccionario con los 7 KPI del periodo (y de la sucursal, si se indica)."""
    return {
        "ventas_totales": 11488100,
        "ticket_promedio": 38293,
        "nivel_agotamiento": 2.2,
        "margen_bruto": 26.0,
        "productos_baja_rotacion": 2,
        "clientes_recurrentes": 34,
        "pedidos_pendientes": 3,
    }
