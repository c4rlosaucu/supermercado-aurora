"""Pruebas del cálculo de KPI, verificadas contra SQL escrito de forma independiente."""
import pytest

from db.connection import FECHA_FIN_DEMO, FECHA_INICIO_DEMO
from services import calcular_kpis, listar_pedidos, listar_productos, productos_bajo_minimo, registrar_venta, stock_por_sucursal

D, H = FECHA_INICIO_DEMO, FECHA_FIN_DEMO
LLAVES = {"ventas_totales", "ticket_promedio", "nivel_agotamiento", "margen_bruto",
          "productos_baja_rotacion", "clientes_recurrentes", "pedidos_pendientes"}


def test_valores_de_referencia_del_seed(base):
    k = calcular_kpis(D, H)
    assert set(k) == LLAVES
    assert k["ventas_totales"] == 11488100
    assert k["ticket_promedio"] == 38294
    assert k["margen_bruto"] == 26.0
    assert k["nivel_agotamiento"] == 2.2
    assert k["clientes_recurrentes"] == 34
    assert k["pedidos_pendientes"] == 3


def test_ventas_totales_y_ticket_contra_sql(base, sql):
    k = calcular_kpis(D, H)
    assert k["ventas_totales"] == sql.uno("SELECT SUM(total) FROM venta")
    assert k["ticket_promedio"] == round(sql.uno("SELECT AVG(total) FROM venta"))


def test_margen_contra_sql(base, sql):
    ingresos, costos = sql("SELECT SUM(cantidad * precio_unitario), SUM(cantidad * costo_unitario) FROM venta_detalle")[0]
    assert calcular_kpis(D, H)["margen_bruto"] == round((ingresos - costos) / ingresos * 100, 1)


def test_agotamiento_contra_sql(base, sql):
    total = sql.uno("SELECT COUNT(*) FROM inventario i JOIN producto p ON p.id = i.producto_id WHERE p.activo = 1")
    agotados = sql.uno("SELECT COUNT(*) FROM inventario i JOIN producto p ON p.id = i.producto_id WHERE p.activo = 1 AND i.stock = 0")
    assert calcular_kpis(D, H)["nivel_agotamiento"] == round(agotados / total * 100, 1)
    assert agotados == sum(1 for f in stock_por_sucursal() if f["stock"] == 0)


def test_clientes_recurrentes_contra_sql(base, sql):
    esperado = sql.uno("SELECT COUNT(*) FROM (SELECT cliente_id FROM venta WHERE cliente_id IS NOT NULL GROUP BY cliente_id HAVING COUNT(*) >= 2)")
    assert calcular_kpis(D, H)["clientes_recurrentes"] == esperado


def test_baja_rotacion_incluye_los_productos_disenados(base, sql):
    """Kumis y Suavizante están diseñados con baja rotación; deben contarse."""
    umbral = 5 * 91 / 30
    esperado = sql.uno(
        "SELECT COUNT(*) FROM producto p WHERE p.activo = 1 AND (SELECT COALESCE(SUM(d.cantidad), 0)"
        " FROM venta_detalle d WHERE d.producto_id = p.id) < ?", (umbral,)
    )
    k = calcular_kpis(D, H)
    assert k["productos_baja_rotacion"] == esperado
    assert esperado >= 2


def test_pedidos_pendientes_coincide_con_listar_pedidos(base):
    assert calcular_kpis(D, H)["pedidos_pendientes"] == len(listar_pedidos("pendiente"))


def test_filtro_por_sucursal_suma_al_total(base):
    por_sucursal = [calcular_kpis(D, H, s) for s in (1, 2, 3)]
    assert sum(k["ventas_totales"] for k in por_sucursal) == calcular_kpis(D, H)["ventas_totales"]
    assert sum(k["pedidos_pendientes"] for k in por_sucursal) == 3


def test_periodo_sin_ventas(base):
    k = calcular_kpis("2020-01-01", "2020-01-31")
    assert k["ventas_totales"] == 0 and k["ticket_promedio"] == 0 and k["margen_bruto"] == 0.0
    assert k["clientes_recurrentes"] == 0


def test_periodo_invalido_y_sucursal_inexistente(base):
    with pytest.raises(ValueError, match="posterior"):
        calcular_kpis(H, D)
    with pytest.raises(ValueError, match="sucursal"):
        calcular_kpis(D, H, 99)


def test_una_venta_nueva_se_refleja_en_los_kpi(base):
    antes = calcular_kpis(D, "2030-12-31")
    fila = next(f for f in stock_por_sucursal(1) if f["stock"] >= 2)
    precio = next(p["precio"] for p in listar_productos() if p["id"] == fila["producto_id"])
    registrar_venta(1, None, [{"producto_id": fila["producto_id"], "cantidad": 2}])
    despues = calcular_kpis(D, "2030-12-31")
    assert despues["ventas_totales"] == antes["ventas_totales"] + 2 * precio


def test_consistencia_con_productos_bajo_minimo(base):
    assert len(productos_bajo_minimo()) == 8
