"""Servicios de inventario.

VERSIÓN DE EJEMPLO (stub): devuelve datos fijos. Ver docs/contrato_services.md.
"""

_STOCK = [
    {"sucursal_id": 1, "sucursal": "Aurora Centro", "producto_id": 6, "producto": "Arroz 1 kg",
     "stock": 8, "stock_minimo": 25},
    {"sucursal_id": 1, "sucursal": "Aurora Centro", "producto_id": 1, "producto": "Leche entera 1 L",
     "stock": 74, "stock_minimo": 30},
    {"sucursal_id": 2, "sucursal": "Aurora Norte", "producto_id": 1, "producto": "Leche entera 1 L",
     "stock": 0, "stock_minimo": 30},
    {"sucursal_id": 2, "sucursal": "Aurora Norte", "producto_id": 26, "producto": "Agua sin gas 600 ml",
     "stock": 88, "stock_minimo": 30},
    {"sucursal_id": 3, "sucursal": "Aurora Sur", "producto_id": 18, "producto": "Huevos x30",
     "stock": 0, "stock_minimo": 12},
    {"sucursal_id": 3, "sucursal": "Aurora Sur", "producto_id": 13, "producto": "Banano 1 kg",
     "stock": 9, "stock_minimo": 25},
]


def stock_por_sucursal(sucursal_id: int | None = None) -> list[dict]:
    """Existencias de cada producto por sucursal (todas, o solo la indicada)."""
    return [dict(f) for f in _STOCK if sucursal_id in (None, f["sucursal_id"])]


def productos_bajo_minimo(sucursal_id: int | None = None) -> list[dict]:
    """Productos con stock menor o igual al mínimo, con el faltante respecto al mínimo."""
    return [
        {**f, "faltante": f["stock_minimo"] - f["stock"]}
        for f in stock_por_sucursal(sucursal_id)
        if f["stock"] <= f["stock_minimo"]
    ]
