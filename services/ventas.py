"""Servicios de ventas, clientes y sucursales.

VERSIÓN DE EJEMPLO (stub): devuelve datos fijos. Ver docs/contrato_services.md.
"""

_PRECIOS = {1: 4200, 6: 4800, 13: 3800, 18: 19800, 23: 18900, 26: 2200}

_SUCURSALES = [
    {"id": 1, "nombre": "Aurora Centro", "ciudad": "Bogotá"},
    {"id": 2, "nombre": "Aurora Norte", "ciudad": "Bogotá"},
    {"id": 3, "nombre": "Aurora Sur", "ciudad": "Bogotá"},
]
_CLIENTES = [
    {"id": 1, "nombre": "Camila Gómez", "email": "cliente01@ejemplo.com"},
    {"id": 2, "nombre": "Santiago Rodríguez", "email": "cliente02@ejemplo.com"},
    {"id": 3, "nombre": "Valentina Martínez", "email": "cliente03@ejemplo.com"},
]


def listar_sucursales() -> list[dict]:
    return [dict(s) for s in _SUCURSALES]


def listar_clientes() -> list[dict]:
    return [dict(c) for c in _CLIENTES]


def registrar_venta(sucursal_id: int, cliente_id: int | None, items: list[dict]) -> dict:
    """Registra una venta, descuenta el stock y devuelve {"venta_id", "total"}.

    `items` es una lista de {"producto_id": int, "cantidad": int}.
    `cliente_id` puede ser None (cliente no registrado).
    Lanza ValueError si no hay ítems, si una cantidad no es un entero mayor que 0
    o (en la versión real) si el stock no alcanza.
    """
    if not items:
        raise ValueError("La venta debe tener al menos un producto.")
    total = 0
    for item in items:
        cantidad = item.get("cantidad")
        if not isinstance(cantidad, int) or cantidad <= 0:
            raise ValueError("La cantidad debe ser un número entero mayor que 0.")
        total += _PRECIOS.get(item["producto_id"], 5000) * cantidad
    return {"venta_id": 301, "total": total}


def ventas_por_producto(desde: str, hasta: str, sucursal_id: int | None = None) -> list[dict]:
    """Unidades vendidas e ingresos por producto en el periodo, de mayor a menor ingreso."""
    return [
        {"producto_id": 18, "producto": "Huevos x30", "unidades": 95, "ingresos": 1881000},
        {"producto_id": 6, "producto": "Arroz 1 kg", "unidades": 210, "ingresos": 1008000},
        {"producto_id": 1, "producto": "Leche entera 1 L", "unidades": 230, "ingresos": 966000},
    ]


def ventas_por_sucursal(desde: str, hasta: str) -> list[dict]:
    """Número de ventas e ingresos por sucursal en el periodo."""
    return [
        {"sucursal_id": 1, "sucursal": "Aurora Centro", "ventas": 133, "ingresos": 5191700},
        {"sucursal_id": 2, "sucursal": "Aurora Norte", "ventas": 102, "ingresos": 3580200},
        {"sucursal_id": 3, "sucursal": "Aurora Sur", "ventas": 65, "ingresos": 2716200},
    ]


def tendencia_ventas(desde: str, hasta: str, sucursal_id: int | None = None) -> list[dict]:
    """Ventas e ingresos por día en el periodo, en orden de fecha."""
    return [
        {"fecha": "2026-11-28", "ventas": 5, "ingresos": 190500},
        {"fecha": "2026-11-29", "ventas": 6, "ingresos": 231000},
        {"fecha": "2026-11-30", "ventas": 4, "ingresos": 152300},
    ]
