"""Utilidades de interfaz (Persona B).

Solo dan formato y leen datos de forma tolerante. No calculan KPI ni tocan la
base de datos: todo número sale de las funciones de services/.
"""
from __future__ import annotations

from datetime import date, timedelta
from typing import Any

import pandas as pd
import streamlit as st

DIAS_PERIODO_DEFECTO = 90


# ---------- Formato (pesos colombianos, separador de miles con punto) ----------
def fmt_num(valor: Any, decimales: int = 0) -> str:
    try:
        texto = f"{float(valor):,.{decimales}f}"
    except (TypeError, ValueError):
        return "—"
    return texto.replace(",", "X").replace(".", ",").replace("X", ".")


def fmt_cop(valor: Any) -> str:
    texto = fmt_num(valor)
    return texto if texto == "—" else f"$ {texto}"


def fmt_pct(valor: Any, decimales: int = 1) -> str:
    texto = fmt_num(valor, decimales)
    return texto if texto == "—" else f"{texto} %"


# ---------- Lectura tolerante de resultados de services/ ----------
def a_df(filas: Any) -> pd.DataFrame:
    return pd.DataFrame(list(filas) if filas else [])


def primera_columna(df: pd.DataFrame, *candidatas: str) -> str | None:
    for nombre in candidatas:
        if nombre in df.columns:
            return nombre
    return None


def columna_numerica(df: pd.DataFrame, *preferidas: str) -> str | None:
    elegida = primera_columna(df, *preferidas)
    if elegida:
        return elegida
    numericas = list(df.select_dtypes("number").columns)
    return numericas[0] if numericas else None


def columna_texto(df: pd.DataFrame, *preferidas: str) -> str | None:
    elegida = primera_columna(df, *preferidas)
    if elegida:
        return elegida
    for nombre in df.columns:
        if not pd.api.types.is_numeric_dtype(df[nombre]):
            return nombre
    return None


def valor(fila: Any, *claves: str, defecto: Any = None) -> Any:
    if not isinstance(fila, dict):
        return defecto
    for clave in claves:
        if clave in fila and fila[clave] is not None:
            return fila[clave]
    return defecto


def mapa_opciones(filas: list[dict], claves_nombre: tuple[str, ...]) -> dict[str, Any]:
    """Convierte una lista de diccionarios en {texto visible: id} para un selectbox."""
    return {
        str(valor(f, *claves_nombre, defecto="(sin nombre)")): valor(f, "id", f"{claves_nombre[0]}_id")
        for f in filas
    }


# ---------- Errores y dependencias ----------
def mostrar_error(error: Exception) -> None:
    """ValueError = error de negocio (mensaje en español, se muestra tal cual)."""
    if isinstance(error, ValueError):
        st.error(str(error))
    else:
        st.error("Ocurrió un error inesperado. Inténtalo de nuevo o avisa al equipo.")
        st.caption(f"Detalle técnico: {error}")


FUNCIONES_CONTRATO = (
    "listar_productos", "listar_proveedores", "listar_clientes", "listar_sucursales",
    "stock_por_sucursal", "productos_bajo_minimo", "registrar_venta", "crear_pedido_compra",
    "recibir_pedido", "listar_pedidos", "ventas_por_producto", "ventas_por_sucursal",
    "tendencia_ventas", "calcular_kpis",
)


def cargar_services():
    """Importa services/ y comprueba que existan las funciones del contrato.

    Las páginas usan `services.<función>`, así que A debe exportarlas en services/__init__.py.
    """
    try:
        import services
    except ImportError:
        services = None
    faltan = [f for f in FUNCIONES_CONTRATO if not hasattr(services, f)] if services else list(FUNCIONES_CONTRATO)
    if faltan:
        st.warning(
            "Todavía no están disponibles estas funciones de `services/`: " + ", ".join(f"`{f}`" for f in faltan)
            + ". Haz `git pull` cuando la Persona A las publique (y que las exporte en `services/__init__.py`)."
        )
        st.stop()
    return services


# ---------- Filtros del dashboard ----------
def filtros_sidebar(servicios):
    """Devuelve (desde, hasta, sucursal_id, nombre_sucursal). Fechas AAAA-MM-DD."""
    st.sidebar.header("Filtros")
    hoy = date.today()
    rango = st.sidebar.date_input(
        "Periodo",
        value=(hoy - timedelta(days=DIAS_PERIODO_DEFECTO - 1), hoy),
        max_value=hoy,
        key="filtro_periodo",
    )
    if not isinstance(rango, (tuple, list)) or len(rango) != 2:
        st.sidebar.info("Selecciona la fecha inicial y la final.")
        st.stop()
    desde, hasta = rango
    opciones = {"Todas las sucursales": None}
    opciones.update(mapa_opciones(servicios.listar_sucursales(), ("nombre",)))
    nombre = st.sidebar.selectbox("Sucursal", list(opciones), key="filtro_sucursal")
    return desde.isoformat(), hasta.isoformat(), opciones[nombre], nombre


# ---------- Carritos (venta y pedido) guardados en session_state ----------
def carrito(clave: str) -> dict:
    return st.session_state.setdefault(clave, {})


def agregar_a_carrito(clave: str, producto_id: Any, cantidad: int) -> None:
    c = carrito(clave)
    c[producto_id] = c.get(producto_id, 0) + int(cantidad)


def vaciar_carrito(clave: str) -> None:
    st.session_state[clave] = {}


def items_del_carrito(clave: str) -> list[dict]:
    return [{"producto_id": p, "cantidad": c} for p, c in carrito(clave).items()]
