"""Servicios de compras a proveedores: pedidos de reposición y su recepción."""
from datetime import date

from services._comun import conexion, entero, filas, validar_items, validar_sucursal

_ESTADOS = ("pendiente", "recibido")


def listar_proveedores() -> list[dict]:
    with conexion() as c:
        return filas(c.execute("SELECT id, nombre, contacto, telefono FROM proveedor ORDER BY id"))


def crear_pedido_compra(proveedor_id: int, sucursal_id: int, items: list[dict]) -> int:
    """Crea un pedido en estado 'pendiente' y devuelve su id.

    `items` es una lista de {"producto_id": int, "cantidad": int}; los repetidos se suman.
    Todos los productos deben ser del proveedor indicado.
    """
    proveedor_id = entero(proveedor_id, "El proveedor")
    sucursal_id = entero(sucursal_id, "La sucursal")
    cantidades = validar_items(items, "El pedido")

    with conexion() as c:
        if c.execute("SELECT 1 FROM proveedor WHERE id = ?", (proveedor_id,)).fetchone() is None:
            raise ValueError(f"No existe el proveedor con id {proveedor_id}.")
        validar_sucursal(c, sucursal_id)
        for producto_id in cantidades:
            fila = c.execute(
                "SELECT nombre, proveedor_id, activo FROM producto WHERE id = ?", (producto_id,)
            ).fetchone()
            if fila is None:
                raise ValueError(f"No existe el producto con id {producto_id}.")
            if not fila["activo"]:
                raise ValueError(f"El producto '{fila['nombre']}' está inactivo.")
            if fila["proveedor_id"] != proveedor_id:
                raise ValueError(f"El producto '{fila['nombre']}' no es de este proveedor.")

        with c:
            cursor = c.execute(
                "INSERT INTO pedido_compra (proveedor_id, sucursal_id, estado, fecha_creacion)"
                " VALUES (?, ?, 'pendiente', ?)",
                (proveedor_id, sucursal_id, date.today().isoformat()),
            )
            pedido_id = cursor.lastrowid
            c.executemany(
                "INSERT INTO pedido_detalle (pedido_id, producto_id, cantidad) VALUES (?, ?, ?)",
                [(pedido_id, pid, cantidad) for pid, cantidad in cantidades.items()],
            )
    return pedido_id


def recibir_pedido(pedido_id: int) -> dict:
    """Marca el pedido como recibido y suma sus cantidades al stock de la sucursal.

    Lanza ValueError si el pedido no existe o ya fue recibido.
    """
    pedido_id = entero(pedido_id, "El id del pedido")
    with conexion() as c:
        pedido = c.execute(
            "SELECT id, sucursal_id, estado FROM pedido_compra WHERE id = ?", (pedido_id,)
        ).fetchone()
        if pedido is None:
            raise ValueError(f"No existe el pedido con id {pedido_id}.")
        if pedido["estado"] == "recibido":
            raise ValueError(f"El pedido {pedido_id} ya fue recibido.")

        with c:
            c.execute(
                "INSERT INTO inventario (sucursal_id, producto_id, stock)"
                " SELECT ?, producto_id, cantidad FROM pedido_detalle WHERE pedido_id = ?"
                " ON CONFLICT (sucursal_id, producto_id) DO UPDATE SET stock = stock + excluded.stock",
                (pedido["sucursal_id"], pedido_id),
            )
            c.execute(
                "UPDATE pedido_compra SET estado = 'recibido', fecha_recepcion = ? WHERE id = ?",
                (date.today().isoformat(), pedido_id),
            )
    return {"pedido_id": pedido_id, "estado": "recibido"}


def listar_pedidos(estado: str | None = None) -> list[dict]:
    """Pedidos a proveedores, del más reciente al más antiguo, cada uno con sus `items`.

    `estado` puede ser 'pendiente' o 'recibido'; sin él se devuelven todos.
    """
    if estado is not None and estado not in _ESTADOS:
        raise ValueError("El estado debe ser 'pendiente' o 'recibido'.")
    with conexion() as c:
        pedidos = filas(c.execute(
            "SELECT p.id, p.proveedor_id, pr.nombre AS proveedor, p.sucursal_id,"
            " s.nombre AS sucursal, p.estado, p.fecha_creacion, p.fecha_recepcion"
            " FROM pedido_compra p"
            " JOIN proveedor pr ON pr.id = p.proveedor_id"
            " JOIN sucursal s ON s.id = p.sucursal_id"
            " WHERE (? IS NULL OR p.estado = ?)"
            " ORDER BY p.fecha_creacion DESC, p.id DESC",
            (estado, estado),
        ))
        detalles = filas(c.execute(
            "SELECT d.pedido_id, d.producto_id, pr.nombre AS producto, d.cantidad"
            " FROM pedido_detalle d JOIN producto pr ON pr.id = d.producto_id"
            " WHERE d.pedido_id IN (SELECT id FROM pedido_compra WHERE (? IS NULL OR estado = ?))"
            " ORDER BY d.id",
            (estado, estado),
        ))
    por_pedido: dict[int, list[dict]] = {}
    for d in detalles:
        por_pedido.setdefault(d["pedido_id"], []).append(
            {"producto_id": d["producto_id"], "producto": d["producto"], "cantidad": d["cantidad"]}
        )
    for pedido in pedidos:
        pedido["items"] = por_pedido.get(pedido["id"], [])
    return pedidos
