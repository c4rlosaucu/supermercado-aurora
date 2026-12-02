"""Pruebas de la página de gestión (se ejecuta la página como lo haría Streamlit, sin abrir el navegador)."""
from pathlib import Path

from streamlit.testing.v1 import AppTest

from services import listar_productos

PAGINA = str(Path(__file__).resolve().parents[1] / "pages" / "2_Gestion.py")


def _abrir():
    at = AppTest.from_file(PAGINA, default_timeout=30)
    at.run()
    assert not at.exception
    return at


def _boton(at, etiqueta):
    return next(b for b in at.button if b.label == etiqueta)


def _llenar_creacion(at, nombre, categoria, precio, costo):
    at.text_input[1].set_value(nombre)      # [0] es el buscador de la pestaña
    at.text_input[2].set_value(categoria)
    at.number_input[0].set_value(precio)
    at.number_input[1].set_value(costo)


def test_la_pagina_carga_con_los_datos(base):
    at = _abrir()
    assert len(at.tabs) == 3
    assert len(at.dataframe) >= 3  # productos, proveedores y clientes


def test_sin_base_de_datos_muestra_aviso(tmp_path, monkeypatch):
    monkeypatch.setenv("DB_PATH", str(tmp_path / "no_existe.db"))
    at = AppTest.from_file(PAGINA, default_timeout=30).run()
    assert not at.exception
    assert "seed.py" in at.error[0].value


def test_crear_producto_valido(base):
    at = _abrir()
    _llenar_creacion(at, "Producto de prueba", "Pruebas", 5000, 3000)
    _boton(at, "Crear producto").click().run()
    assert not at.exception and not at.error
    assert "creado" in at.success[0].value
    assert any(p["nombre"] == "Producto de prueba" for p in listar_productos())


def test_crear_producto_con_costo_mayor_al_precio_muestra_error(base):
    at = _abrir()
    _llenar_creacion(at, "Producto malo", "Pruebas", 3000, 5000)
    _boton(at, "Crear producto").click().run()
    assert "menor que el precio" in at.error[0].value
    assert not any(p["nombre"] == "Producto malo" for p in listar_productos())


def test_crear_producto_sin_nombre_muestra_error(base):
    at = _abrir()
    _llenar_creacion(at, "", "Pruebas", 5000, 3000)
    _boton(at, "Crear producto").click().run()
    assert "nombre" in at.error[0].value


def test_editar_precio(base):
    primero = listar_productos()[0]
    at = _abrir()
    # los number_input de edición vienen después de los 3 de creación
    at.number_input[3].set_value(primero["precio"] + 100)
    _boton(at, "Guardar cambios").click().run()
    assert not at.exception and not at.error
    assert listar_productos()[0]["precio"] == primero["precio"] + 100


def test_desactivar_y_reactivar(base):
    primero = listar_productos()[0]
    at = _abrir()
    _boton(at, "Desactivar producto").click().run()
    assert not at.exception
    assert listar_productos()[0]["activo"] == 0

    at = _abrir()  # el primero de la lista sigue siendo ese producto, ahora inactivo
    _boton(at, "Reactivar producto").click().run()
    assert not at.exception
    assert next(p for p in listar_productos() if p["id"] == primero["id"])["activo"] == 1
