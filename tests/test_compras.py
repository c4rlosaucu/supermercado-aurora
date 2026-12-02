"""Pruebas del servicio de compras a proveedores."""
import pytest

from services import (
    crear_pedido_compra,
    listar_pedidos,
    listar_productos,
    recibir_pedido,
    stock_por_sucursal,
)


def _stock(sucursal_id, producto_id):
    return next(f["stock"] for f in stock_por_sucursal(sucursal_id) if f["producto_id"] == producto_id)


def _productos_de(proveedor_id, n=2):
    return [p for p in listar_productos() if p["proveedor_id"] == proveedor_id and p["activo"]][:n]


def test_listar_pedidos_del_seed(base):
    pedidos = listar_pedidos()
    assert len(pedidos) == 8
    assert len(listar_pedidos("pendiente")) == 3
    assert len(listar_pedidos("recibido")) == 5
    assert all(p["items"] for p in pedidos)
    assert {"id", "proveedor", "sucursal", "estado", "fecha_creacion", "items"} <= set(pedidos[0])


def test_estado_invalido(base):
    with pytest.raises(ValueError, match="estado"):
        listar_pedidos("cancelado")


def test_crear_pedido_queda_pendiente_sin_tocar_el_stock(base):
    a, b = _productos_de(1)
    antes = _stock(1, a["id"])
    pedido_id = crear_pedido_compra(1, 1, [{"producto_id": a["id"], "cantidad": 10}, {"producto_id": b["id"], "cantidad": 5}])
    nuevo = next(p for p in listar_pedidos("pendiente") if p["id"] == pedido_id)
    assert nuevo["estado"] == "pendiente" and len(nuevo["items"]) == 2
    assert len(listar_pedidos("pendiente")) == 4
    assert _stock(1, a["id"]) == antes


def test_recibir_pedido_suma_stock_y_cambia_estado(base):
    a, b = _productos_de(1)
    antes_a, antes_b = _stock(2, a["id"]), _stock(2, b["id"])
    pedido_id = crear_pedido_compra(1, 2, [{"producto_id": a["id"], "cantidad": 10}, {"producto_id": b["id"], "cantidad": 5}])
    assert recibir_pedido(pedido_id) == {"pedido_id": pedido_id, "estado": "recibido"}
    assert _stock(2, a["id"]) == antes_a + 10
    assert _stock(2, b["id"]) == antes_b + 5
    recibido = next(p for p in listar_pedidos("recibido") if p["id"] == pedido_id)
    assert recibido["fecha_recepcion"]


def test_recibir_dos_veces_no_duplica_stock(base):
    a = _productos_de(1, 1)[0]
    pedido_id = crear_pedido_compra(1, 1, [{"producto_id": a["id"], "cantidad": 10}])
    recibir_pedido(pedido_id)
    despues = _stock(1, a["id"])
    with pytest.raises(ValueError, match="ya fue recibido"):
        recibir_pedido(pedido_id)
    assert _stock(1, a["id"]) == despues


def test_recibir_pedido_inexistente(base):
    with pytest.raises(ValueError, match="No existe"):
        recibir_pedido(9999)


def test_recibir_pedido_pendiente_del_seed_actualiza_pendientes(base):
    pendiente = listar_pedidos("pendiente")[0]
    recibir_pedido(pendiente["id"])
    assert len(listar_pedidos("pendiente")) == 2


@pytest.mark.parametrize("args, mensaje", [
    ((99, 1, [{"producto_id": 1, "cantidad": 1}]), "proveedor"),
    ((1, 99, [{"producto_id": 1, "cantidad": 1}]), "sucursal"),
    ((1, 1, []), "al menos un producto"),
    ((1, 1, [{"producto_id": 1, "cantidad": 0}]), "mayor que 0"),
    ((1, 1, [{"producto_id": 9999, "cantidad": 1}]), "producto"),
])
def test_crear_pedido_rechaza_datos_invalidos(base, args, mensaje):
    with pytest.raises(ValueError, match=mensaje):
        crear_pedido_compra(*args)
    assert len(listar_pedidos()) == 8


def test_producto_de_otro_proveedor(base):
    ajeno = next(p for p in listar_productos() if p["proveedor_id"] != 1)
    with pytest.raises(ValueError, match="no es de este proveedor"):
        crear_pedido_compra(1, 1, [{"producto_id": ajeno["id"], "cantidad": 1}])
    assert len(listar_pedidos()) == 8
