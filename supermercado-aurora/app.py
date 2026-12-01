"""Entrada de la aplicación SuperMercado Aurora.

Streamlit lista automáticamente los archivos de la carpeta pages/ en el menú lateral.
"""
import streamlit as st

st.set_page_config(page_title="SuperMercado Aurora", layout="wide")

st.title("SuperMercado Aurora")
st.caption("ERP ligero con IA para una cadena de supermercados ficticia")

st.markdown(
    """
Usa el menú lateral para entrar a cada módulo:

- **Dashboard**: KPI, gráficos y filtros por periodo y sucursal.
- **Gestión**: productos, proveedores y clientes.
- **Ventas y reposición**: registro de ventas, alertas de stock y pedidos a proveedores.
- **Chatbot**: preguntas en lenguaje natural sobre los datos del sistema.
- **Agentes**: analista de inventario y analista comercial.
"""
)

st.info("Todos los datos de esta aplicación son ficticios.")
