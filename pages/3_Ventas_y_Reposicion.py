"""Ventas y reposición (Persona B): venta -> descuento de stock -> alerta -> pedido -> recepción."""
import pandas as pd
import streamlit as st

from ui_helpers import (
    a_df, agregar_a_carrito, carrito, cargar_services, fmt_cop, items_del_carrito,
    mapa_opciones, mostrar_error, primera_columna, vaciar_carrito, valor,
)

st.set_page_config(page_title="Ventas y reposición · Aurora", page_icon="🛒", layout="wide")
servicios = cargar_services()

st.title("🛒 Ventas y reposición")
st.caption("Flujo completo: venta → descuento de stock → alerta de stock mínimo → pedido al proveedor → recepción.")

CLIENTE_OCASIONAL = "Cliente ocasional (sin registrar)"

try:
    sucursales = servicios.listar_sucursales()
    clientes = servicios.listar_clientes()
    proveedores = servicios.listar_proveedores()
    productos = [p for p in servicios.listar_productos() if p.get("activo", 1)]
except Exception as error:  # noqa: BLE001
    mostrar_error(error)
    st.stop()

mapa_sucursal = mapa_opciones(sucursales, ("nombre",))
mapa_cliente = mapa_opciones(clientes, ("nombre",))
mapa_proveedor = mapa_opciones(proveedores, ("nombre",))
mapa_producto = {f"{p['nombre']} — {fmt_cop(p.get('precio'))}": p["id"] for p in productos}
nombre_de = {p["id"]: p["nombre"] for p in productos}
precio_de = {p["id"]: p.get("precio") for p in productos}


def filtrar_productos(df: pd.DataFrame, ids: list) -> pd.DataFrame:
    """Deja solo las filas de los productos indicados (por id o, si no hay id, por nombre)."""
    col_id = primera_columna(df, "producto_id", "id_producto")
    if col_id:
        return df[df[col_id].isin(ids)]
    col_nombre = primera_columna(df, "producto", "nombre")
    if col_nombre:
        return df[df[col_nombre].isin([nombre_de.get(i) for i in ids])]
    return df.iloc[0:0]


def mostrar_carrito(clave: str, con_precio: bool) -> None:
    filas = []
    for producto_id, cantidad in carrito(clave).items():
        fila = {"Producto": nombre_de.get(producto_id, producto_id), "Cantidad": cantidad}
        if con_precio:
            fila["Precio unitario"] = fmt_cop(precio_de.get(producto_id))
        filas.append(fila)
    if filas:
        st.dataframe(pd.DataFrame(filas), hide_index=True, width="stretch")
    else:
        st.caption("El carrito está vacío.")


tab_venta, tab_reposicion = st.tabs(["1. Registrar venta", "2. Reposición de inventario"])

# =============================== VENTA ===============================
with tab_venta:
    c1, c2 = st.columns(2)
    sucursal_venta = c1.selectbox("Sucursal", list(mapa_sucursal), key="venta_sucursal")
    cliente_venta = c2.selectbox("Cliente", [CLIENTE_OCASIONAL] + list(mapa_cliente), key="venta_cliente")

    a, b, c = st.columns([3, 1, 1])
    producto_venta = a.selectbox("Producto", list(mapa_producto), key="venta_producto")
    cantidad_venta = b.number_input("Cantidad", min_value=1, value=1, step=1, key="venta_cantidad")
    c.write("")
    if c.button("➕ Agregar", key="venta_agregar"):
        agregar_a_carrito("carrito_venta", mapa_producto[producto_venta], cantidad_venta)

    st.markdown("**Carrito**")
    mostrar_carrito("carrito_venta", con_precio=True)

    b1, b2 = st.columns([1, 1])
    if b1.button("✅ Registrar venta", type="primary", key="venta_registrar"):
        items = items_del_carrito("carrito_venta")
        if not items:
            st.error("Agrega al menos un producto al carrito antes de registrar la venta.")
        else:
            sucursal_id = mapa_sucursal[sucursal_venta]
            cliente_id = None if cliente_venta == CLIENTE_OCASIONAL else mapa_cliente[cliente_venta]
            try:
                resultado = servicios.registrar_venta(sucursal_id, cliente_id, items)
                vendidos = [i["producto_id"] for i in items]
                stock = filtrar_productos(a_df(servicios.stock_por_sucursal(sucursal_id)), vendidos)
                alertas = filtrar_productos(a_df(servicios.productos_bajo_minimo(sucursal_id)), vendidos)
            except Exception as error:  # noqa: BLE001
                mostrar_error(error)  # una venta fallida no deja nada guardado (lo garantiza services/)
            else:
                vaciar_carrito("carrito_venta")
                st.session_state["ultima_venta"] = {
                    "venta_id": valor(resultado, "venta_id", "id"),
                    "total": valor(resultado, "total"),
                    "sucursal": sucursal_venta,
                    "stock": stock,
                    "alertas": alertas,
                }
    if b2.button("🗑️ Vaciar carrito", key="venta_vaciar"):
        vaciar_carrito("carrito_venta")
        st.rerun()

    ultima = st.session_state.get("ultima_venta")
    if ultima:
        st.success(f"Venta #{ultima['venta_id']} registrada en {ultima['sucursal']}. Total: {fmt_cop(ultima['total'])}")
        st.markdown("**Stock resultante de los productos vendidos**")
        st.dataframe(ultima["stock"], hide_index=True, width="stretch")
        if ultima["alertas"].empty:
            st.caption("Ningún producto vendido quedó por debajo del stock mínimo.")
        else:
            st.warning("⚠️ Alerta de stock mínimo: estos productos quedaron en o bajo el mínimo. "
                       "Crea un pedido en la pestaña de reposición.")
            st.dataframe(ultima["alertas"], hide_index=True, width="stretch")

# =============================== REPOSICIÓN ===============================
with tab_reposicion:
    st.markdown("#### Productos bajo el stock mínimo")
    revisar = st.selectbox("Sucursal a revisar", ["Todas"] + list(mapa_sucursal), key="repos_filtro")
    try:
        bajo = a_df(servicios.productos_bajo_minimo(None if revisar == "Todas" else mapa_sucursal[revisar]))
    except Exception as error:  # noqa: BLE001
        mostrar_error(error)
        bajo = pd.DataFrame()
    if bajo.empty:
        st.success("Ningún producto está por debajo del stock mínimo.")
    else:
        st.dataframe(bajo, hide_index=True, width="stretch")

    st.markdown("#### Crear pedido a un proveedor")
    p1, p2 = st.columns(2)
    proveedor_pedido = p1.selectbox("Proveedor", list(mapa_proveedor), key="pedido_proveedor")
    opciones_suc = list(mapa_sucursal)
    indice = opciones_suc.index(revisar) if revisar in opciones_suc else 0
    sucursal_pedido = p2.selectbox("Sucursal que recibe", opciones_suc, index=indice, key="pedido_sucursal")

    a, b, c = st.columns([3, 1, 1])
    producto_pedido = a.selectbox("Producto", list(mapa_producto), key="pedido_producto")
    cantidad_pedido = b.number_input("Cantidad", min_value=1, value=10, step=1, key="pedido_cantidad")
    c.write("")
    if c.button("➕ Agregar", key="pedido_agregar"):
        agregar_a_carrito("carrito_pedido", mapa_producto[producto_pedido], cantidad_pedido)

    mostrar_carrito("carrito_pedido", con_precio=False)
    q1, q2 = st.columns([1, 1])
    if q1.button("📦 Crear pedido", type="primary", key="pedido_crear"):
        items = items_del_carrito("carrito_pedido")
        if not items:
            st.error("Agrega al menos un producto al pedido.")
        else:
            try:
                pedido_id = servicios.crear_pedido_compra(
                    mapa_proveedor[proveedor_pedido], mapa_sucursal[sucursal_pedido], items
                )
            except Exception as error:  # noqa: BLE001
                mostrar_error(error)
            else:
                vaciar_carrito("carrito_pedido")
                st.session_state["ultimo_pedido"] = (
                    f"Pedido #{valor(pedido_id, 'pedido_id', 'id', defecto=pedido_id)} creado en estado pendiente "
                    f"para {proveedor_pedido}."
                )
    if q2.button("🗑️ Vaciar pedido", key="pedido_vaciar"):
        vaciar_carrito("carrito_pedido")
        st.rerun()
    if st.session_state.get("ultimo_pedido"):
        st.success(st.session_state["ultimo_pedido"])

    st.markdown("#### Pedidos pendientes de recepción")
    try:
        pendientes = servicios.listar_pedidos("pendiente")
    except Exception as error:  # noqa: BLE001
        mostrar_error(error)
        pendientes = []
    if not pendientes:
        st.info("No hay pedidos pendientes.")
    else:
        st.dataframe(a_df(pendientes), hide_index=True, width="stretch")
        etiquetas = {
            f"#{valor(p, 'id', 'pedido_id')} — {valor(p, 'proveedor', 'proveedor_nombre', defecto='')} → "
            f"{valor(p, 'sucursal', 'sucursal_nombre', defecto='')}": valor(p, "id", "pedido_id")
            for p in pendientes
        }
        elegido = st.selectbox("Pedido a recibir", list(etiquetas), key="pedido_recibir_sel")
        if st.button("✅ Marcar como recibido", key="pedido_recibir"):
            try:
                servicios.recibir_pedido(etiquetas[elegido])
            except Exception as error:  # noqa: BLE001
                mostrar_error(error)
            else:
                st.session_state["ultima_recepcion"] = f"{elegido.split(' — ')[0]} recibido: el stock fue actualizado."
                st.rerun()
    if st.session_state.get("ultima_recepcion"):
        st.success(st.session_state["ultima_recepcion"] + " Revisa el Dashboard: los KPI ya reflejan el cambio.")
