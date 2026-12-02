"""Pruebas del servicio de inventario."""
import pytest

from services import desactivar_producto, listar_productos, productos_bajo_minimo, stock_por_sucursal


def test_stock_por_sucursal_cubre_todas_las_combinaciones(base):
    filas = stock_por_sucursal()
    assert len(filas) == 3 * 30
    assert {"sucursal_id", "sucursal", "producto_id", "producto", "stock", "stock_minimo"} <= set(filas[0])


def test_stock_filtra_por_sucursal(base):
    filas = stock_por_sucursal(1)
    assert len(filas) == 30 and {f["sucursal_id"] for f in filas} == {1}


def test_stock_omite_productos_inactivos(base):
    producto = listar_productos()[0]
    desactivar_producto(producto["id"])
    assert producto["id"] not in {f["producto_id"] for f in stock_por_sucursal()}


def test_sucursal_inexistente(base):
    with pytest.raises(ValueError, match="sucursal"):
        stock_por_sucursal(99)
    with pytest.raises(ValueError, match="sucursal"):
        productos_bajo_minimo(99)


def test_bajo_minimo_coincide_con_sql_independiente(base, sql):
    esperado = sql.uno(
        "SELECT COUNT(*) FROM inventario i JOIN producto p ON p.id = i.producto_id"
        " WHERE p.activo = 1 AND i.stock <= p.stock_minimo"
    )
    bajos = productos_bajo_minimo()
    assert len(bajos) == esperado == 8
    assert all(b["stock"] <= b["stock_minimo"] for b in bajos)
    assert all(b["faltante"] == b["stock_minimo"] - b["stock"] for b in bajos)
    faltantes = [b["faltante"] for b in bajos]
    assert faltantes == sorted(faltantes, reverse=True)


def test_bajo_minimo_por_sucursal_es_parte_del_total(base):
    por_sucursal = sum(len(productos_bajo_minimo(s)) for s in (1, 2, 3))
    assert por_sucursal == len(productos_bajo_minimo())
