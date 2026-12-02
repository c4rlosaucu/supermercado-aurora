"""Cálculo de los 7 KPI del dashboard. La definición de cada uno está en docs/kpis.md."""
from services._comun import conexion, entero, periodo, validar_sucursal

# Un producto tiene baja rotación si vende menos de 5 unidades por cada 30 días del periodo.
UMBRAL_UNIDADES_POR_30_DIAS = 5


def calcular_kpis(desde: str, hasta: str, sucursal_id: int | None = None) -> dict:
    """Devuelve un diccionario con los 7 KPI del periodo (y de la sucursal, si se indica).

    `nivel_agotamiento` y `pedidos_pendientes` reflejan el estado actual y no dependen del periodo.
    """
    d, h, dias = periodo(desde, hasta)
    with conexion() as c:
        if sucursal_id is not None:
            sucursal_id = entero(sucursal_id, "La sucursal")
            validar_sucursal(c, sucursal_id)
        s = sucursal_id

        ventas = c.execute(
            "SELECT COALESCE(SUM(total), 0) AS total, COUNT(*) AS n FROM venta"
            " WHERE fecha BETWEEN ? AND ? AND (? IS NULL OR sucursal_id = ?)",
            (d, h, s, s),
        ).fetchone()

        margen = c.execute(
            "SELECT COALESCE(SUM(det.cantidad * det.precio_unitario), 0) AS ingresos,"
            " COALESCE(SUM(det.cantidad * det.costo_unitario), 0) AS costos"
            " FROM venta_detalle det JOIN venta v ON v.id = det.venta_id"
            " WHERE v.fecha BETWEEN ? AND ? AND (? IS NULL OR v.sucursal_id = ?)",
            (d, h, s, s),
        ).fetchone()

        inventario = c.execute(
            "SELECT COUNT(*) AS total, COALESCE(SUM(i.stock = 0), 0) AS agotados"
            " FROM inventario i JOIN producto p ON p.id = i.producto_id"
            " WHERE p.activo = 1 AND (? IS NULL OR i.sucursal_id = ?)",
            (s, s),
        ).fetchone()

        umbral = UMBRAL_UNIDADES_POR_30_DIAS * dias / 30
        baja_rotacion = c.execute(
            "SELECT COUNT(*) FROM producto p WHERE p.activo = 1 AND ("
            " SELECT COALESCE(SUM(det.cantidad), 0)"
            " FROM venta_detalle det JOIN venta v ON v.id = det.venta_id"
            " WHERE det.producto_id = p.id AND v.fecha BETWEEN ? AND ?"
            " AND (? IS NULL OR v.sucursal_id = ?)) < ?",
            (d, h, s, s, umbral),
        ).fetchone()[0]

        recurrentes = c.execute(
            "SELECT COUNT(*) FROM ("
            " SELECT cliente_id FROM venta"
            " WHERE cliente_id IS NOT NULL AND fecha BETWEEN ? AND ?"
            " AND (? IS NULL OR sucursal_id = ?)"
            " GROUP BY cliente_id HAVING COUNT(*) > 1)",
            (d, h, s, s),
        ).fetchone()[0]

        pendientes = c.execute(
            "SELECT COUNT(*) FROM pedido_compra WHERE estado = 'pendiente'"
            " AND (? IS NULL OR sucursal_id = ?)",
            (s, s),
        ).fetchone()[0]

    ventas_totales = ventas["total"]
    ticket = round(ventas_totales / ventas["n"]) if ventas["n"] else 0
    margen_bruto = (
        round((margen["ingresos"] - margen["costos"]) / margen["ingresos"] * 100, 1)
        if margen["ingresos"] else 0.0
    )
    agotamiento = (
        round(inventario["agotados"] / inventario["total"] * 100, 1) if inventario["total"] else 0.0
    )
    return {
        "ventas_totales": ventas_totales,
        "ticket_promedio": ticket,
        "nivel_agotamiento": agotamiento,
        "margen_bruto": margen_bruto,
        "productos_baja_rotacion": baja_rotacion,
        "clientes_recurrentes": recurrentes,
        "pedidos_pendientes": pendientes,
    }
