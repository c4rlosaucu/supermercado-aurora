from datetime import date
from services import (
    listar_productos,
    listar_proveedores,
    listar_sucursales,
    stock_por_sucursal,
    productos_bajo_minimo,
    listar_pedidos,
    ventas_por_producto,
    ventas_por_sucursal,
    calcular_kpis,
)

FECHA_INICIO_DEMO = "2026-09-02"
FECHA_FIN_DEMO = "2026-11-30"

_TRAZA_ACTUAL: list[str] = []


def reiniciar_traza() -> None:
    _TRAZA_ACTUAL.clear()


def obtener_traza() -> list[str]:
    return list(dict.fromkeys(_TRAZA_ACTUAL))


def _fechas_por_defecto(desde: str, hasta: str) -> tuple[str, str]:
    desde_val = desde.strip() if desde else FECHA_INICIO_DEMO
    hasta_val = hasta.strip() if hasta else max(date.today().isoformat(), FECHA_FIN_DEMO)
    return desde_val, hasta_val


def consultar_productos(texto: str = "") -> list[dict]:
    """Lista los productos del supermercado (incluye activos=1 e inactivos=0). Filtra por texto si se indica."""
    _TRAZA_ACTUAL.append("listar_productos")
    return listar_productos(texto=texto or None)


def consultar_sucursales() -> list[dict]:
    """Lista todas las sucursales registradas en el sistema."""
    _TRAZA_ACTUAL.append("listar_sucursales")
    return listar_sucursales()


def consultar_proveedores() -> list[dict]:
    """Lista los proveedores registrados."""
    _TRAZA_ACTUAL.append("listar_proveedores")
    return listar_proveedores()


def consultar_stock(sucursal_id: int = 0) -> list[dict]:
    """Consulta el stock actual y mínimo por producto activo y sucursal. Usa sucursal_id=0 para todas."""
    _TRAZA_ACTUAL.append("stock_por_sucursal")
    return stock_por_sucursal(sucursal_id=sucursal_id or None)


def consultar_productos_bajo_minimo(sucursal_id: int = 0) -> list[dict]:
    """Devuelve productos con riesgo de agotamiento (stock menor o igual al mínimo) y su faltante."""
    _TRAZA_ACTUAL.append("productos_bajo_minimo")
    return productos_bajo_minimo(sucursal_id=sucursal_id or None)


def consultar_pedidos(estado: str = "") -> list[dict]:
    """Lista pedidos de compra a proveedores. Filtra por estado ('pendiente' o 'recibido') si se indica."""
    _TRAZA_ACTUAL.append("listar_pedidos")
    return listar_pedidos(estado=estado or None)


def consultar_ventas_por_producto(desde: str = "", hasta: str = "", sucursal_id: int = 0) -> list[dict]:
    """Obtiene unidades vendidas e ingresos por producto en el periodo AAAA-MM-DD."""
    _TRAZA_ACTUAL.append("ventas_por_producto")
    d, h = _fechas_por_defecto(desde, hasta)
    return ventas_por_producto(d, h, sucursal_id=sucursal_id or None)


def consultar_ventas_por_sucursal(desde: str = "", hasta: str = "") -> list[dict]:
    """Obtiene ingresos totales y número de ventas por sucursal en el periodo AAAA-MM-DD."""
    _TRAZA_ACTUAL.append("ventas_por_sucursal")
    d, h = _fechas_por_defecto(desde, hasta)
    return ventas_por_sucursal(d, h)


def consultar_kpis(desde: str = "", hasta: str = "", sucursal_id: int = 0) -> dict:
    """Calcula los 7 KPI del supermercado: ventas totales, ticket promedio, agotamiento, margen bruto, baja rotación, clientes recurrentes y pedidos pendientes."""
    _TRAZA_ACTUAL.append("calcular_kpis")
    d, h = _fechas_por_defecto(desde, hasta)
    return calcular_kpis(d, h, sucursal_id=sucursal_id or None)


HERRAMIENTAS_CHATBOT = [
    consultar_productos,
    consultar_sucursales,
    consultar_proveedores,
    consultar_stock,
    consultar_productos_bajo_minimo,
    consultar_pedidos,
    consultar_ventas_por_producto,
    consultar_ventas_por_sucursal,
    consultar_kpis,
]