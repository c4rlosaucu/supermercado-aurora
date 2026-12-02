"""Servicios de inventario: existencias por sucursal y productos bajo el stock mínimo."""
from services._comun import conexion, entero, filas, validar_sucursal


def stock_por_sucursal(sucursal_id: int | None = None) -> list[dict]:
    """Existencias de los productos activos por sucursal (todas, o solo la indicada)."""
    with conexion() as c:
        if sucursal_id is not None:
            sucursal_id = entero(sucursal_id, "La sucursal")
            validar_sucursal(c, sucursal_id)
        return filas(c.execute(
            "SELECT i.sucursal_id, s.nombre AS sucursal, i.producto_id, p.nombre AS producto,"
            " i.stock, p.stock_minimo"
            " FROM inventario i"
            " JOIN producto p ON p.id = i.producto_id"
            " JOIN sucursal s ON s.id = i.sucursal_id"
            " WHERE p.activo = 1 AND (? IS NULL OR i.sucursal_id = ?)"
            " ORDER BY s.nombre, p.nombre",
            (sucursal_id, sucursal_id),
        ))


def productos_bajo_minimo(sucursal_id: int | None = None) -> list[dict]:
    """Productos activos con stock menor o igual al mínimo, con el faltante (mínimo - stock).

    Ordenados del mayor al menor faltante.
    """
    bajos = [
        {**fila, "faltante": fila["stock_minimo"] - fila["stock"]}
        for fila in stock_por_sucursal(sucursal_id)
        if fila["stock"] <= fila["stock_minimo"]
    ]
    return sorted(bajos, key=lambda f: (-f["faltante"], f["sucursal"], f["producto"]))
