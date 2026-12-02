"""Servicios de compras a proveedores.

VERSIÓN DE EJEMPLO (stub): devuelve datos fijos. Ver docs/contrato_services.md.
"""

_PROVEEDORES = [
    {"id": 1, "nombre": "Lácteos del Valle", "contacto": "Marta Ríos", "telefono": "3001110001"},
    {"id": 2, "nombre": "Granos Andinos", "contacto": "Jorge Peña", "telefono": "3001110002"},
    {"id": 3, "nombre": "Distribuidora Fresca", "contacto": "Lucía Mora", "telefono": "3001110003"},
    {"id": 4, "nombre": "Aseo Hogar", "contacto": "Andrés Cruz", "telefono": "3001110004"},
    {"id": 5, "nombre": "Bebidas Cordillera", "contacto": "Paula Soto", "telefono": "3001110005"},
]

_PEDIDOS = [
    {"id": 6, "proveedor_id": 1, "proveedor": "Lácteos del Valle", "sucursal_id": 2,
     "sucursal": "Aurora Norte", "estado": "pendiente", "fecha_creacion": "2026-11-27",
     "fecha_recepcion": None},
    {"id": 7, "proveedor_id": 3, "proveedor": "Distribuidora Fresca", "sucursal_id": 3,
     "sucursal": "Aurora Sur", "estado": "pendiente", "fecha_creacion": "2026-11-28",
     "fecha_recepcion": None},
    {"id": 5, "proveedor_id": 5, "proveedor": "Bebidas Cordillera", "sucursal_id": 2,
     "sucursal": "Aurora Norte", "estado": "recibido", "fecha_creacion": "2026-11-05",
     "fecha_recepcion": "2026-11-08"},
]


def listar_proveedores() -> list[dict]:
    return [dict(p) for p in _PROVEEDORES]


def crear_pedido_compra(proveedor_id: int, sucursal_id: int, items: list[dict]) -> int:
    """Crea un pedido en estado 'pendiente' y devuelve su id.

    `items` es una lista de {"producto_id": int, "cantidad": int}.
    Lanza ValueError si no hay ítems o una cantidad no es un entero mayor que 0.
    """
    if not items:
        raise ValueError("El pedido debe tener al menos un producto.")
    for item in items:
        cantidad = item.get("cantidad")
        if not isinstance(cantidad, int) or cantidad <= 0:
            raise ValueError("La cantidad debe ser un número entero mayor que 0.")
    return 9


def recibir_pedido(pedido_id: int) -> dict:
    """Marca el pedido como recibido y suma el stock (en la versión real)."""
    return {"pedido_id": pedido_id, "estado": "recibido"}


def listar_pedidos(estado: str | None = None) -> list[dict]:
    """Pedidos a proveedores; `estado` puede ser 'pendiente' o 'recibido'."""
    return [dict(p) for p in _PEDIDOS if estado in (None, p["estado"])]
