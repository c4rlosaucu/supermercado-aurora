"""Pruebas de la base de datos de demostración."""
import sqlite3
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from db import seed  # noqa: E402


@pytest.fixture(scope="module")
def conexion(tmp_path_factory):
    ruta = tmp_path_factory.mktemp("datos") / "prueba.db"
    mp = pytest.MonkeyPatch()
    mp.setenv("DB_PATH", str(ruta))
    seed.main()
    conn = sqlite3.connect(ruta)
    conn.execute("PRAGMA foreign_keys = ON")
    yield conn
    conn.close()
    mp.undo()


def _uno(conexion, sql):
    return conexion.execute(sql).fetchone()[0]


def test_cantidad_de_registros(conexion):
    assert _uno(conexion, "SELECT COUNT(*) FROM sucursal") == 3
    assert _uno(conexion, "SELECT COUNT(*) FROM producto") == 30
    assert _uno(conexion, "SELECT COUNT(*) FROM proveedor") == 5
    assert _uno(conexion, "SELECT COUNT(*) FROM cliente") == 40
    assert _uno(conexion, "SELECT COUNT(*) FROM venta") == 300


def test_valores_de_control(conexion):
    """Si estos números cambian, el seed ya no produce los mismos datos para todos."""
    assert _uno(conexion, "SELECT SUM(total) FROM venta") == 11488100


def test_total_de_cada_venta_es_la_suma_de_su_detalle(conexion):
    malas = _uno(
        conexion,
        "SELECT COUNT(*) FROM venta v WHERE v.total != "
        "(SELECT SUM(cantidad * precio_unitario) FROM venta_detalle WHERE venta_id = v.id)",
    )
    assert malas == 0


def test_integridad_referencial(conexion):
    assert conexion.execute("PRAGMA foreign_key_check").fetchall() == []


def test_hay_casos_para_los_kpi_y_los_agentes(conexion):
    assert _uno(conexion, "SELECT COUNT(*) FROM inventario i JOIN producto p ON p.id = i.producto_id "
                          "WHERE i.stock <= p.stock_minimo") > 0
    assert _uno(conexion, "SELECT COUNT(*) FROM inventario WHERE stock = 0") > 0
    assert _uno(conexion, "SELECT COUNT(*) FROM pedido_compra WHERE estado = 'pendiente'") > 0


def test_el_stock_no_puede_ser_negativo(conexion):
    with pytest.raises(sqlite3.IntegrityError):
        conexion.execute("UPDATE inventario SET stock = -1 WHERE sucursal_id = 1 AND producto_id = 1")


def test_el_costo_debe_ser_menor_que_el_precio(conexion):
    with pytest.raises(sqlite3.IntegrityError):
        conexion.execute(
            "INSERT INTO producto (nombre, categoria, precio, costo, proveedor_id) "
            "VALUES ('Producto malo', 'Prueba', 1000, 1500, 1)"
        )
