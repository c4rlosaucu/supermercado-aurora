"""Lógica de negocio. Única capa que accede a la base de datos.

La interfaz (pages/) y la IA (ai/) solo llaman estas funciones.
"""
from services.compras import (
    crear_pedido_compra,
    listar_pedidos,
    listar_proveedores,
    recibir_pedido,
)
from services.ia_log import listar_ia_log, registrar_ia_log, ultimo_ia_log
from services.inventario import productos_bajo_minimo, stock_por_sucursal
from services.kpis import calcular_kpis
from services.productos import (
    actualizar_producto,
    crear_producto,
    desactivar_producto,
    listar_productos,
)
from services.ventas import (
    listar_clientes,
    listar_sucursales,
    registrar_venta,
    tendencia_ventas,
    ventas_por_producto,
    ventas_por_sucursal,
)

__all__ = [
    "actualizar_producto",
    "calcular_kpis",
    "crear_pedido_compra",
    "crear_producto",
    "desactivar_producto",
    "listar_clientes",
    "listar_ia_log",
    "listar_pedidos",
    "listar_productos",
    "listar_proveedores",
    "listar_sucursales",
    "productos_bajo_minimo",
    "recibir_pedido",
    "registrar_ia_log",
    "registrar_venta",
    "stock_por_sucursal",
    "tendencia_ventas",
    "ultimo_ia_log",
    "ventas_por_producto",
    "ventas_por_sucursal",
]
