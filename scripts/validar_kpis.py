"""Compara cada KPI de services.calcular_kpis con un cálculo manual en SQL.

Uso (desde la raíz del proyecto, con la base ya sembrada):
    python scripts/validar_kpis.py                 # periodo de demostración, todas las sucursales
    python scripts/validar_kpis.py 2026-10-01 2026-10-31 2     # periodo y sucursal (opcional)

Las consultas manuales leen las tablas directamente y NO usan funciones de services/, de modo que
la coincidencia demuestra que cada KPI se calcula a partir de los datos almacenados.
"""
import sqlite3
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from db.connection import FECHA_FIN_DEMO, FECHA_INICIO_DEMO, ruta_base_datos  # noqa: E402
from services import calcular_kpis  # noqa: E402
from services.kpis import UMBRAL_UNIDADES_POR_30_DIAS  # noqa: E402

# Cada consulta recibe (desde, hasta, sucursal, sucursal, ...) según sus marcadores "?".
# "(? IS NULL OR campo = ?)" significa: sin filtro de sucursal si el valor es NULL.
CONSULTAS = {
    "ventas_totales": (
        "Suma de venta.total del periodo",
        "SELECT COALESCE(SUM(total), 0) FROM venta"
        " WHERE fecha BETWEEN ? AND ? AND (? IS NULL OR sucursal_id = ?)",
    ),
    "ticket_promedio": (
        "Ventas totales / número de ventas",
        "SELECT COALESCE(SUM(total) * 1.0 / COUNT(*), 0) FROM venta"
        " WHERE fecha BETWEEN ? AND ? AND (? IS NULL OR sucursal_id = ?)",
    ),
    "nivel_agotamiento": (
        "Pares producto-sucursal con stock 0 / pares activos x 100",
        "SELECT COALESCE(SUM(CASE WHEN i.stock = 0 THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 0)"
        " FROM inventario i JOIN producto p ON p.id = i.producto_id"
        " WHERE p.activo = 1 AND (? IS NULL OR i.sucursal_id = ?)",
    ),
    "margen_bruto": (
        "(Ventas - costo de lo vendido) / ventas x 100",
        "SELECT COALESCE((SUM(d.cantidad * d.precio_unitario) - SUM(d.cantidad * d.costo_unitario))"
        " * 100.0 / SUM(d.cantidad * d.precio_unitario), 0)"
        " FROM venta_detalle d JOIN venta v ON v.id = d.venta_id"
        " WHERE v.fecha BETWEEN ? AND ? AND (? IS NULL OR v.sucursal_id = ?)",
    ),
    "productos_baja_rotacion": (
        "Productos activos con menos unidades vendidas que el umbral",
        "SELECT COUNT(*) FROM ("
        " SELECT p.id FROM producto p"
        " LEFT JOIN (SELECT d.producto_id, d.cantidad FROM venta_detalle d"
        "            JOIN venta v ON v.id = d.venta_id"
        "            WHERE v.fecha BETWEEN ? AND ? AND (? IS NULL OR v.sucursal_id = ?)) x"
        "   ON x.producto_id = p.id"
        " WHERE p.activo = 1 GROUP BY p.id HAVING COALESCE(SUM(x.cantidad), 0) < ?)",
    ),
    "clientes_recurrentes": (
        "Clientes con más de una compra en el periodo",
        "SELECT COUNT(DISTINCT a.cliente_id) FROM venta a JOIN venta b"
        "   ON a.cliente_id = b.cliente_id AND a.id < b.id"
        " WHERE a.fecha BETWEEN ? AND ? AND b.fecha BETWEEN ? AND ?"
        " AND (? IS NULL OR a.sucursal_id = ?) AND (? IS NULL OR b.sucursal_id = ?)",
    ),
    "pedidos_pendientes": (
        "Pedidos en estado pendiente",
        "SELECT COUNT(*) FROM pedido_compra WHERE estado = 'pendiente'"
        " AND (? IS NULL OR sucursal_id = ?)",
    ),
}

REDONDEO = {"ticket_promedio": 0, "nivel_agotamiento": 1, "margen_bruto": 1}


def _parametros(kpi, desde, hasta, sucursal):
    if kpi in ("ventas_totales", "ticket_promedio", "margen_bruto"):
        return (desde, hasta, sucursal, sucursal)
    if kpi in ("nivel_agotamiento", "pedidos_pendientes"):
        return (sucursal, sucursal)
    if kpi == "clientes_recurrentes":
        return (desde, hasta, desde, hasta, sucursal, sucursal, sucursal, sucursal)
    dias = (date.fromisoformat(hasta) - date.fromisoformat(desde)).days + 1
    return (desde, hasta, sucursal, sucursal, UMBRAL_UNIDADES_POR_30_DIAS * dias / 30)


def validar(desde=FECHA_INICIO_DEMO, hasta=FECHA_FIN_DEMO, sucursal=None) -> bool:
    """Imprime la comparación y devuelve True si los 7 KPI coinciden."""
    servicio = calcular_kpis(desde, hasta, sucursal)
    filas = []
    with sqlite3.connect(ruta_base_datos()) as c:
        for kpi, (_, sql) in CONSULTAS.items():
            manual = c.execute(sql, _parametros(kpi, desde, hasta, sucursal)).fetchone()[0]
            manual = round(manual, REDONDEO[kpi]) if kpi in REDONDEO else manual
            if kpi in REDONDEO and REDONDEO[kpi] == 0:
                manual = int(manual)
            filas.append((kpi, servicio[kpi], manual, servicio[kpi] == manual))

    donde = f"sucursal {sucursal}" if sucursal else "todas las sucursales"
    print(f"Validación de KPI: {desde} a {hasta}, {donde}")
    print(f"Base de datos: {ruta_base_datos()}\n")
    print(f"{'KPI':<26}{'Aplicación':>14}{'Cálculo manual':>16}   Resultado")
    print("-" * 70)
    for kpi, valor_servicio, valor_manual, coincide in filas:
        print(f"{kpi:<26}{valor_servicio:>14}{valor_manual:>16}   {'COINCIDE' if coincide else 'DIFERENTE'}")
    print("-" * 70)
    todos = all(f[3] for f in filas)
    print("Resultado: los 7 KPI coinciden." if todos else "Resultado: HAY DIFERENCIAS, revisar.")

    print("\nConsultas SQL del cálculo manual:")
    for kpi, (formula, sql) in CONSULTAS.items():
        print(f"\n[{kpi}] {formula}\n  {sql}")
    return todos


if __name__ == "__main__":
    argumentos = sys.argv[1:]
    desde_ = argumentos[0] if len(argumentos) > 0 else FECHA_INICIO_DEMO
    hasta_ = argumentos[1] if len(argumentos) > 1 else FECHA_FIN_DEMO
    sucursal_ = int(argumentos[2]) if len(argumentos) > 2 else None
    sys.exit(0 if validar(desde_, hasta_, sucursal_) else 1)
