"""Pruebas del servicio de ventas."""
from datetime import date

import pytest

from db.connection import FECHA_FIN_DEMO, FECHA_INICIO_DEMO
from services import (
    listar_clientes,
    listar_productos,
    listar_sucursales,
    registrar_venta,
    stock_por_sucursal,
    tendencia_ventas,
    ventas_por_producto,
    ventas_por_sucursal,
)

PERIODO = (FECHA_INICIO_DEMO, FECHA_FIN_DEMO)


def _stock(sucursal_id, producto_id):
    return next(f["stock"] for f in stock_por_sucursal(sucursal_id) if f["producto_id"] == producto_id)


def _producto_con_stock(sucursal_id=1, minimo=5):
    fila = next(f for f in stock_por_sucursal(sucursal_id) if f["stock"] >= minimo)
    precio = next(p["precio"] for p in listar_productos() if p["id"] == fila["producto_id"])
    return fila["producto_id"], fila["stock"], precio


def test_catalogos(base):
    assert [s["nombre"] for s in listar_sucursales()] == ["Aurora Centro", "Aurora Norte", "Aurora Sur"]
    assert len(listar_clientes()) == 40


def test_registrar_venta_descuenta_stock_y_calcula_total(base, sql):
    producto_id, stock, precio = _producto_con_stock()
    resultado = registrar_venta(1, None, [{"producto_id": producto_id, "cantidad": 2}])
    assert resultado["total"] == 2 * precio
    assert _stock(1, producto_id) == stock - 2
    assert sql.uno("SELECT total FROM venta WHERE id = ?", (resultado["venta_id"],)) == 2 * precio
    assert sql.uno("SELECT fecha FROM venta WHERE id = ?", (resultado["venta_id"],)) == date.today().isoformat()
    assert sql.uno("SELECT COUNT(*) FROM venta") == 301


def test_registrar_venta_guarda_precio_y_costo_del_momento(base, sql):
    producto_id, _, precio = _producto_con_stock()
    venta = registrar_venta(1, None, [{"producto_id": producto_id, "cantidad": 1}])["venta_id"]
    costo = next(p["costo"] for p in listar_productos() if p["id"] == producto_id)
    assert sql("SELECT precio_unitario, costo_unitario FROM venta_detalle WHERE venta_id = ?", (venta,)) == [(precio, costo)]


def test_registrar_venta_suma_items_repetidos(base):
    producto_id, stock, precio = _producto_con_stock()
    resultado = registrar_venta(1, None, [{"producto_id": producto_id, "cantidad": 1},
                                          {"producto_id": producto_id, "cantidad": 2}])
    assert resultado["total"] == 3 * precio
    assert _stock(1, producto_id) == stock - 3


def test_registrar_venta_con_fecha_y_cliente(base, sql):
    producto_id, _, _ = _producto_con_stock()
    cliente = listar_clientes()[0]["id"]
    venta = registrar_venta(1, cliente, [{"producto_id": producto_id, "cantidad": 1}], fecha="2026-10-15")["venta_id"]
    assert sql("SELECT fecha, cliente_id FROM venta WHERE id = ?", (venta,)) == [("2026-10-15", cliente)]


def test_stock_insuficiente_no_guarda_nada(base, sql):
    ok_id, ok_stock, _ = _producto_con_stock()
    otro = next(f for f in stock_por_sucursal(1) if f["producto_id"] != ok_id)
    antes = (sql.uno("SELECT COUNT(*) FROM venta"), sql.uno("SELECT COUNT(*) FROM venta_detalle"))
    with pytest.raises(ValueError, match="Stock insuficiente"):
        registrar_venta(1, None, [{"producto_id": ok_id, "cantidad": 1},
                                  {"producto_id": otro["producto_id"], "cantidad": otro["stock"] + 1}])
    assert (sql.uno("SELECT COUNT(*) FROM venta"), sql.uno("SELECT COUNT(*) FROM venta_detalle")) == antes
    assert _stock(1, ok_id) == ok_stock


def test_registrar_venta_genera_alerta_bajo_minimo(base):
    fila = next(f for f in stock_por_sucursal(1) if f["stock"] > f["stock_minimo"] > 0)
    resultado = registrar_venta(1, None, [{"producto_id": fila["producto_id"], "cantidad": fila["stock"] - fila["stock_minimo"]}])
    assert [a["producto_id"] for a in resultado["alertas"]] == [fila["producto_id"]]
    assert resultado["alertas"][0]["stock"] == fila["stock_minimo"]


@pytest.mark.parametrize("args, mensaje", [
    ((99, None, [{"producto_id": 1, "cantidad": 1}]), "sucursal"),
    ((1, 9999, [{"producto_id": 1, "cantidad": 1}]), "cliente"),
    ((1, None, []), "al menos un producto"),
    ((1, None, [{"producto_id": 1, "cantidad": 0}]), "mayor que 0"),
    ((1, None, [{"producto_id": 1, "cantidad": -3}]), "mayor que 0"),
    ((1, None, [{"producto_id": 1, "cantidad": "x"}]), "entero"),
    ((1, None, [{"producto_id": 9999, "cantidad": 1}]), "producto"),
    ((1, None, [{"cantidad": 1}]), "producto_id"),
])
def test_registrar_venta_rechaza_datos_invalidos(base, sql, args, mensaje):
    with pytest.raises(ValueError, match=mensaje):
        registrar_venta(*args)
    assert sql.uno("SELECT COUNT(*) FROM venta") == 300


def test_no_vende_productos_inactivos(base):
    from services import desactivar_producto
    producto_id, _, _ = _producto_con_stock()
    desactivar_producto(producto_id)
    with pytest.raises(ValueError, match="inactivo"):
        registrar_venta(1, None, [{"producto_id": producto_id, "cantidad": 1}])


def test_fecha_invalida(base):
    producto_id, _, _ = _producto_con_stock()
    with pytest.raises(ValueError, match="AAAA-MM-DD"):
        registrar_venta(1, None, [{"producto_id": producto_id, "cantidad": 1}], fecha="15/10/2026")


def test_ventas_por_sucursal_suma_el_total(base, sql):
    filas = ventas_por_sucursal(*PERIODO)
    assert len(filas) == 3
    assert sum(f["ventas"] for f in filas) == 300
    assert sum(f["ingresos"] for f in filas) == sql.uno("SELECT SUM(total) FROM venta") == 11488100
    ingresos = [f["ingresos"] for f in filas]
    assert ingresos == sorted(ingresos, reverse=True)


def test_ventas_por_producto_coincide_con_detalle(base, sql):
    filas = ventas_por_producto(*PERIODO)
    assert sum(f["ingresos"] for f in filas) == sql.uno("SELECT SUM(cantidad * precio_unitario) FROM venta_detalle")
    assert sum(f["unidades"] for f in filas) == sql.uno("SELECT SUM(cantidad) FROM venta_detalle")
    ingresos = [f["ingresos"] for f in filas]
    assert ingresos == sorted(ingresos, reverse=True)


def test_ventas_por_producto_filtra_sucursal(base, sql):
    filas = ventas_por_producto(*PERIODO, sucursal_id=2)
    esperado = sql.uno(
        "SELECT SUM(d.cantidad * d.precio_unitario) FROM venta_detalle d"
        " JOIN venta v ON v.id = d.venta_id WHERE v.sucursal_id = 2"
    )
    assert sum(f["ingresos"] for f in filas) == esperado


def test_tendencia_ordenada_y_completa(base, sql):
    filas = tendencia_ventas(*PERIODO)
    fechas = [f["fecha"] for f in filas]
    assert fechas == sorted(fechas) and len(fechas) == len(set(fechas))
    assert sum(f["ventas"] for f in filas) == 300
    assert sum(f["ingresos"] for f in filas) == 11488100


def test_periodo_acotado(base, sql):
    filas = tendencia_ventas("2026-10-01", "2026-10-31")
    esperado = sql.uno("SELECT COUNT(*) FROM venta WHERE fecha BETWEEN '2026-10-01' AND '2026-10-31'")
    assert sum(f["ventas"] for f in filas) == esperado
    assert 0 < esperado < 300


def test_periodo_invalido(base):
    with pytest.raises(ValueError, match="posterior"):
        ventas_por_sucursal("2026-11-30", "2026-09-02")
    with pytest.raises(ValueError, match="AAAA-MM-DD"):
        tendencia_ventas("ayer", "hoy")


def test_acepta_objetos_date(base):
    assert ventas_por_sucursal(date(2026, 9, 2), date(2026, 11, 30)) == ventas_por_sucursal(*PERIODO)
