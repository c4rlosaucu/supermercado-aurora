"""Servicios de productos.

VERSIÓN DE EJEMPLO (stub): devuelve datos fijos para que la interfaz y la IA puedan
desarrollarse en paralelo. Se reemplaza por la versión real con los mismos nombres de
funciones y la misma forma de respuesta (ver docs/contrato_services.md).
"""

_PRODUCTOS = [
    {"id": 1, "nombre": "Leche entera 1 L", "categoria": "Lácteos", "precio": 4200, "costo": 3100,
     "stock_minimo": 30, "proveedor_id": 1, "activo": 1},
    {"id": 6, "nombre": "Arroz 1 kg", "categoria": "Granos", "precio": 4800, "costo": 3500,
     "stock_minimo": 25, "proveedor_id": 2, "activo": 1},
    {"id": 13, "nombre": "Banano 1 kg", "categoria": "Frescos", "precio": 3800, "costo": 2500,
     "stock_minimo": 25, "proveedor_id": 3, "activo": 1},
    {"id": 18, "nombre": "Huevos x30", "categoria": "Frescos", "precio": 19800, "costo": 15800,
     "stock_minimo": 12, "proveedor_id": 3, "activo": 1},
    {"id": 23, "nombre": "Papel higiénico x12", "categoria": "Aseo", "precio": 18900, "costo": 14000,
     "stock_minimo": 8, "proveedor_id": 4, "activo": 1},
    {"id": 26, "nombre": "Agua sin gas 600 ml", "categoria": "Bebidas", "precio": 2200, "costo": 1400,
     "stock_minimo": 30, "proveedor_id": 5, "activo": 1},
]


def _validar(datos: dict) -> None:
    if not str(datos.get("nombre", "")).strip():
        raise ValueError("El nombre del producto no puede estar vacío.")
    if int(datos.get("precio", 0)) <= 0:
        raise ValueError("El precio debe ser mayor que 0.")
    if int(datos.get("costo", 0)) >= int(datos["precio"]):
        raise ValueError("El costo debe ser menor que el precio.")


def listar_productos(texto: str | None = None) -> list[dict]:
    """Lista los productos; si se da `texto`, filtra por nombre."""
    if not texto:
        return [dict(p) for p in _PRODUCTOS]
    return [dict(p) for p in _PRODUCTOS if texto.lower() in p["nombre"].lower()]


def crear_producto(datos: dict) -> dict:
    """Crea un producto y lo devuelve con su id. Lanza ValueError si los datos no son válidos."""
    _validar(datos)
    return {"id": 99, "activo": 1, **datos}


def actualizar_producto(id: int, datos: dict) -> dict:
    """Actualiza un producto existente. Lanza ValueError si los datos no son válidos."""
    _validar(datos)
    return {"id": id, "activo": 1, **datos}


def desactivar_producto(id: int) -> dict:
    """'Elimina' un producto desactivándolo (no se borra para conservar el historial de ventas)."""
    return {"id": id, "activo": 0}
