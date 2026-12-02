"""Pruebas del servicio de productos."""
import pytest

from services import (
    actualizar_producto,
    crear_producto,
    desactivar_producto,
    listar_productos,
    listar_proveedores,
)


def _datos(**cambios):
    datos = {"nombre": "Galletas de prueba", "categoria": "Snacks", "precio": 3000,
             "costo": 2000, "stock_minimo": 5, "proveedor_id": 1}
    datos.update(cambios)
    return datos


def test_listar_productos_trae_los_30(base):
    productos = listar_productos()
    assert len(productos) == 30
    assert {"id", "nombre", "categoria", "precio", "costo", "stock_minimo", "proveedor_id", "activo"} <= set(productos[0])
    assert [p["nombre"] for p in productos] == sorted(p["nombre"] for p in productos)


def test_buscar_ignora_tildes_y_mayusculas(base):
    assert listar_productos("KUMIS")
    assert all("kumis" in p["nombre"].lower() for p in listar_productos("kumis"))
    assert listar_productos("zzz-no-existe") == []


def test_crear_producto_queda_con_stock_cero_en_todas_las_sucursales(base, sql):
    nuevo = crear_producto(_datos())
    assert nuevo["id"] > 30 and nuevo["activo"] == 1
    filas = sql("SELECT stock FROM inventario WHERE producto_id = ?", (nuevo["id"],))
    assert len(filas) == 3 and all(f[0] == 0 for f in filas)
    assert len(listar_productos()) == 31


@pytest.mark.parametrize("cambios, mensaje", [
    ({"nombre": "  "}, "nombre"),
    ({"categoria": ""}, "categoría"),
    ({"precio": 0}, "precio"),
    ({"precio": -5}, "precio"),
    ({"precio": "abc"}, "precio"),
    ({"costo": -1}, "costo"),
    ({"costo": 3000}, "menor que el precio"),
    ({"costo": 4000}, "menor que el precio"),
    ({"stock_minimo": -2}, "stock mínimo"),
    ({"proveedor_id": 999}, "proveedor"),
])
def test_crear_producto_rechaza_datos_invalidos(base, cambios, mensaje):
    with pytest.raises(ValueError, match=mensaje):
        crear_producto(_datos(**cambios))
    assert len(listar_productos()) == 30


def test_crear_producto_rechaza_nombre_repetido(base):
    existente = listar_productos()[0]["nombre"]
    with pytest.raises(ValueError, match="Ya existe"):
        crear_producto(_datos(nombre=existente))
    assert len(listar_productos()) == 30


def test_actualizar_producto_cambia_solo_lo_enviado(base):
    original = listar_productos()[0]
    nuevo_precio = original["precio"] + 100
    actualizado = actualizar_producto(original["id"], {"precio": nuevo_precio})
    assert actualizado["precio"] == nuevo_precio
    assert actualizado["nombre"] == original["nombre"]
    assert actualizado["costo"] == original["costo"]


def test_actualizar_valida_con_los_datos_resultantes(base):
    original = listar_productos()[0]
    with pytest.raises(ValueError, match="menor que el precio"):
        actualizar_producto(original["id"], {"precio": original["costo"]})
    assert listar_productos()[0]["precio"] == original["precio"]


def test_actualizar_producto_inexistente(base):
    with pytest.raises(ValueError, match="No existe"):
        actualizar_producto(9999, {"precio": 5000})


def test_desactivar_y_reactivar(base):
    producto = listar_productos()[0]
    assert desactivar_producto(producto["id"]) == {"id": producto["id"], "activo": 0}
    assert next(p for p in listar_productos() if p["id"] == producto["id"])["activo"] == 0
    assert actualizar_producto(producto["id"], {"activo": 1})["activo"] == 1


def test_desactivar_inexistente(base):
    with pytest.raises(ValueError, match="No existe"):
        desactivar_producto(9999)


def test_listar_proveedores(base):
    proveedores = listar_proveedores()
    assert len(proveedores) == 5
    assert {"id", "nombre"} <= set(proveedores[0])
