"""Gestión de datos: productos (crear, editar, desactivar) y consulta de proveedores y clientes."""
import pandas as pd
import streamlit as st

from db.connection import ruta_base_datos
from services import (
    actualizar_producto,
    crear_producto,
    desactivar_producto,
    listar_clientes,
    listar_productos,
    listar_proveedores,
)

PRECIO = st.column_config.NumberColumn(format="$ %d")

st.title("Gestión de datos")

if not ruta_base_datos().exists():
    st.error("Todavía no existe la base de datos. Ejecuta `python db/seed.py` y recarga la página.")
    st.stop()


def avisar(mensaje: str) -> None:
    """Guarda un mensaje de éxito para mostrarlo después de recargar la página."""
    st.session_state["aviso_gestion"] = mensaje
    st.rerun()


if "aviso_gestion" in st.session_state:
    st.success(st.session_state.pop("aviso_gestion"))

proveedores = listar_proveedores()
nombre_proveedor = {p["id"]: p["nombre"] for p in proveedores}
productos = listar_productos()

tab_productos, tab_proveedores, tab_clientes = st.tabs(["Productos", "Proveedores", "Clientes"])

# ---------------------------------------------------------------- Productos
with tab_productos:
    col_texto, col_inactivos = st.columns([3, 1])
    texto = col_texto.text_input("Buscar por nombre", key="buscar_producto")
    ver_inactivos = col_inactivos.checkbox("Mostrar inactivos", key="ver_inactivos")

    visibles = [
        p for p in listar_productos(texto)
        if ver_inactivos or p["activo"]
    ]
    if visibles:
        tabla = pd.DataFrame([
            {
                "Nombre": p["nombre"],
                "Categoría": p["categoria"],
                "Precio": p["precio"],
                "Costo": p["costo"],
                "Stock mínimo": p["stock_minimo"],
                "Proveedor": nombre_proveedor.get(p["proveedor_id"], "—"),
                "Estado": "Activo" if p["activo"] else "Inactivo",
            }
            for p in visibles
        ])
        st.dataframe(
            tabla,
            hide_index=True,
            use_container_width=True,
            column_config={"Precio": PRECIO, "Costo": PRECIO},
        )
        st.caption(f"{len(visibles)} producto(s)")
    else:
        st.info("No hay productos que coincidan con la búsqueda.")

    st.divider()
    st.subheader("Crear producto")
    st.caption("El producto nuevo empieza con stock 0 en todas las sucursales. Para darle existencias, registra un pedido de compra y recíbelo.")
    with st.form("crear_producto", clear_on_submit=True):
        c1, c2 = st.columns(2)
        nombre = c1.text_input("Nombre")
        categoria = c2.text_input("Categoría")
        c3, c4, c5 = st.columns(3)
        precio = c3.number_input("Precio de venta (COP)", min_value=0, step=100, value=0)
        costo = c4.number_input("Costo (COP)", min_value=0, step=100, value=0)
        stock_minimo = c5.number_input("Stock mínimo", min_value=0, step=1, value=0)
        proveedor_id = st.selectbox(
            "Proveedor", options=list(nombre_proveedor), format_func=nombre_proveedor.get
        )
        if st.form_submit_button("Crear producto"):
            try:
                nuevo = crear_producto({
                    "nombre": nombre, "categoria": categoria, "precio": precio, "costo": costo,
                    "stock_minimo": stock_minimo, "proveedor_id": proveedor_id,
                })
            except ValueError as error:
                st.error(str(error))
            else:
                avisar(f"Producto «{nuevo['nombre']}» creado.")

    st.divider()
    st.subheader("Editar, desactivar o reactivar")
    if productos:
        por_id = {p["id"]: p for p in productos}
        pid = st.selectbox(
            "Producto",
            options=list(por_id),
            format_func=lambda i: por_id[i]["nombre"] + ("" if por_id[i]["activo"] else " (inactivo)"),
            key="producto_a_editar",
        )
        seleccionado = por_id[pid]
        with st.form(f"editar_producto_{pid}"):
            c1, c2 = st.columns(2)
            e_nombre = c1.text_input("Nombre", value=seleccionado["nombre"])
            e_categoria = c2.text_input("Categoría", value=seleccionado["categoria"])
            c3, c4, c5 = st.columns(3)
            e_precio = c3.number_input("Precio de venta (COP)", min_value=0, step=100, value=int(seleccionado["precio"]))
            e_costo = c4.number_input("Costo (COP)", min_value=0, step=100, value=int(seleccionado["costo"]))
            e_minimo = c5.number_input("Stock mínimo", min_value=0, step=1, value=int(seleccionado["stock_minimo"]))
            ids_proveedores = list(nombre_proveedor)
            e_proveedor = st.selectbox(
                "Proveedor",
                options=ids_proveedores,
                index=ids_proveedores.index(seleccionado["proveedor_id"]),
                format_func=nombre_proveedor.get,
            )
            if st.form_submit_button("Guardar cambios"):
                try:
                    actualizar_producto(pid, {
                        "nombre": e_nombre, "categoria": e_categoria, "precio": e_precio,
                        "costo": e_costo, "stock_minimo": e_minimo, "proveedor_id": e_proveedor,
                    })
                except ValueError as error:
                    st.error(str(error))
                else:
                    avisar(f"Producto «{e_nombre.strip()}» actualizado.")

        if seleccionado["activo"]:
            st.caption("Desactivar oculta el producto de ventas y de inventario, pero conserva su historial.")
            if st.button("Desactivar producto", key=f"desactivar_{pid}"):
                try:
                    desactivar_producto(pid)
                except ValueError as error:
                    st.error(str(error))
                else:
                    avisar(f"Producto «{seleccionado['nombre']}» desactivado.")
        elif st.button("Reactivar producto", key=f"reactivar_{pid}"):
            try:
                actualizar_producto(pid, {"activo": 1})
            except ValueError as error:
                st.error(str(error))
            else:
                avisar(f"Producto «{seleccionado['nombre']}» reactivado.")

# -------------------------------------------------------------- Proveedores
with tab_proveedores:
    activos_por_proveedor: dict[int, int] = {}
    for p in productos:
        if p["activo"]:
            activos_por_proveedor[p["proveedor_id"]] = activos_por_proveedor.get(p["proveedor_id"], 0) + 1
    st.dataframe(
        pd.DataFrame([
            {
                "Proveedor": p["nombre"],
                "Contacto": p["contacto"],
                "Teléfono": p["telefono"],
                "Productos activos": activos_por_proveedor.get(p["id"], 0),
            }
            for p in proveedores
        ]),
        hide_index=True,
        use_container_width=True,
    )

# ----------------------------------------------------------------- Clientes
with tab_clientes:
    buscado = st.text_input("Buscar cliente por nombre", key="buscar_cliente").strip().casefold()
    clientes = [c for c in listar_clientes() if buscado in c["nombre"].casefold()]
    if clientes:
        st.dataframe(
            pd.DataFrame([{"Cliente": c["nombre"], "Correo": c["email"]} for c in clientes]),
            hide_index=True,
            use_container_width=True,
        )
        st.caption(f"{len(clientes)} cliente(s)")
    else:
        st.info("No hay clientes que coincidan con la búsqueda.")
