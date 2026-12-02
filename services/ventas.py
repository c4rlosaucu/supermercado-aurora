"""Servicios de ventas, clientes y sucursales."""
from datetime import date

from services._comun import (
    conexion,
    entero,
    fecha_iso,
    filas,
    periodo,
    validar_items,
    validar_sucursal,
)


def listar_sucursales() -> list[dict]:
    with conexion() as c:
        return filas(c.execute("SELECT id, nombre, ciudad FROM sucursal ORDER BY id"))


def listar_clientes() -> list[dict]:
    with conexion() as c:
        return filas(c.execute("SELECT id, nombre, email FROM cliente ORDER BY nombre"))


def registrar_venta(
    sucursal_id: int,
    cliente_id: int | None,
    items: list[dict],
    fecha: str | None = None,
) -> dict:
    """Registra una venta, descuenta el stock y devuelve {"venta_id", "total", "alertas"}.

    `items` es una lista de {"producto_id": int, "cantidad": int}; los productos repetidos se suman.
    `cliente_id` puede ser None (cliente no registrado). `fecha` es opcional (por defecto, hoy).
    `alertas` lista los productos que quedaron en o por debajo del stock mínimo tras la venta.

    La operación es atómica: si algo falla (por ejemplo, stock insuficiente), no se guarda nada.
    Lanza ValueError con un mensaje claro si los datos no son válidos.
    """
    sucursal_id = entero(sucursal_id, "La sucursal")
    cantidades = validar_items(items, "La venta")
    fecha_venta = fecha_iso(fecha, "La fecha de la venta") if fecha else date.today().isoformat()

    with conexion() as c:
        sucursal = validar_sucursal(c, sucursal_id)
        if cliente_id is not None:
            cliente_id = entero(cliente_id, "El cliente")
            if c.execute("SELECT 1 FROM cliente WHERE id = ?", (cliente_id,)).fetchone() is None:
                raise ValueError(f"No existe el cliente con id {cliente_id}.")

        productos = {}
        for producto_id in cantidades:
            fila = c.execute(
                "SELECT id, nombre, precio, costo, stock_minimo, activo FROM producto WHERE id = ?",
                (producto_id,),
            ).fetchone()
            if fila is None:
                raise ValueError(f"No existe el producto con id {producto_id}.")
            if not fila["activo"]:
                raise ValueError(f"El producto '{fila['nombre']}' está inactivo y no se puede vender.")
            productos[producto_id] = fila

        total = sum(cantidades[pid] * productos[pid]["precio"] for pid in cantidades)

        with c:  # transacción: se confirma al salir o se revierte si hay una excepción
            cursor = c.execute(
                "INSERT INTO venta (fecha, sucursal_id, cliente_id, total) VALUES (?, ?, ?, ?)",
                (fecha_venta, sucursal_id, cliente_id, total),
            )
            venta_id = cursor.lastrowid
            for producto_id, cantidad in cantidades.items():
                p = productos[producto_id]
                c.execute(
                    "INSERT INTO venta_detalle (venta_id, producto_id, cantidad, precio_unitario,"
                    " costo_unitario) VALUES (?, ?, ?, ?, ?)",
                    (venta_id, producto_id, cantidad, p["precio"], p["costo"]),
                )
                descontado = c.execute(
                    "UPDATE inventario SET stock = stock - ?"
                    " WHERE sucursal_id = ? AND producto_id = ? AND stock >= ?",
                    (cantidad, sucursal_id, producto_id, cantidad),
                )
                if descontado.rowcount == 0:
                    fila = c.execute(
                        "SELECT stock FROM inventario WHERE sucursal_id = ? AND producto_id = ?",
                        (sucursal_id, producto_id),
                    ).fetchone()
                    disponible = fila["stock"] if fila else 0
                    raise ValueError(
                        f"Stock insuficiente de '{p['nombre']}' en {sucursal}: "
                        f"disponible {disponible}, solicitado {cantidad}."
                    )

        alertas = []
        for producto_id in cantidades:
            fila = c.execute(
                "SELECT stock FROM inventario WHERE sucursal_id = ? AND producto_id = ?",
                (sucursal_id, producto_id),
            ).fetchone()
            stock_minimo = productos[producto_id]["stock_minimo"]
            if fila is not None and fila["stock"] <= stock_minimo:
                alertas.append({
                    "producto_id": producto_id,
                    "producto": productos[producto_id]["nombre"],
                    "stock": fila["stock"],
                    "stock_minimo": stock_minimo,
                })
    return {"venta_id": venta_id, "total": total, "alertas": alertas}


def ventas_por_producto(desde: str, hasta: str, sucursal_id: int | None = None) -> list[dict]:
    """Unidades vendidas e ingresos por producto en el periodo, de mayor a menor ingreso."""
    d, h, _ = periodo(desde, hasta)
    with conexion() as c:
        if sucursal_id is not None:
            sucursal_id = entero(sucursal_id, "La sucursal")
            validar_sucursal(c, sucursal_id)
        return filas(c.execute(
            "SELECT p.id AS producto_id, p.nombre AS producto, SUM(d.cantidad) AS unidades,"
            " SUM(d.cantidad * d.precio_unitario) AS ingresos"
            " FROM venta_detalle d"
            " JOIN venta v ON v.id = d.venta_id"
            " JOIN producto p ON p.id = d.producto_id"
            " WHERE v.fecha BETWEEN ? AND ? AND (? IS NULL OR v.sucursal_id = ?)"
            " GROUP BY p.id, p.nombre"
            " ORDER BY ingresos DESC, p.nombre",
            (d, h, sucursal_id, sucursal_id),
        ))


def ventas_por_sucursal(desde: str, hasta: str) -> list[dict]:
    """Número de ventas e ingresos por sucursal en el periodo (todas las sucursales aparecen)."""
    d, h, _ = periodo(desde, hasta)
    with conexion() as c:
        return filas(c.execute(
            "SELECT s.id AS sucursal_id, s.nombre AS sucursal, COUNT(v.id) AS ventas,"
            " COALESCE(SUM(v.total), 0) AS ingresos"
            " FROM sucursal s"
            " LEFT JOIN venta v ON v.sucursal_id = s.id AND v.fecha BETWEEN ? AND ?"
            " GROUP BY s.id, s.nombre"
            " ORDER BY ingresos DESC, s.nombre",
            (d, h),
        ))


def tendencia_ventas(desde: str, hasta: str, sucursal_id: int | None = None) -> list[dict]:
    """Ventas e ingresos por día (solo los días con ventas), en orden de fecha."""
    d, h, _ = periodo(desde, hasta)
    with conexion() as c:
        if sucursal_id is not None:
            sucursal_id = entero(sucursal_id, "La sucursal")
            validar_sucursal(c, sucursal_id)
        return filas(c.execute(
            "SELECT fecha, COUNT(*) AS ventas, SUM(total) AS ingresos"
            " FROM venta"
            " WHERE fecha BETWEEN ? AND ? AND (? IS NULL OR sucursal_id = ?)"
            " GROUP BY fecha ORDER BY fecha",
            (d, h, sucursal_id, sucursal_id),
        ))
