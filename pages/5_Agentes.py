import streamlit as st
import pandas as pd
from ai.agente_inventario import ejecutar_agente_inventario
from ai.agente_comercial import ejecutar_agente_comercial
from ai.logs import listar_logs

st.set_page_config(page_title="Agentes Inteligentes", layout="wide")
st.title("Agentes Inteligentes y Trazabilidad")
st.info("Los agentes analizan datos reales y proponen recomendaciones. No ejecutan pedidos ni cambios automáticos.")

col1, col2 = st.columns(2)

with col1:
    st.subheader("Agente 1: Analista de Inventario")
    if st.button("Ejecutar Agente de Inventario", use_container_width=True):
        with st.spinner("Analizando inventario..."):
            res_inv = ejecutar_agente_inventario()
        st.warning("Respuesta generada por IA — Requiere validación humana")
        st.markdown(res_inv["analisis"])
        if res_inv["datos"]:
            st.dataframe(pd.DataFrame(res_inv["datos"]), use_container_width=True)

with col2:
    st.subheader("Agente 2: Analista Comercial")
    if st.button("Ejecutar Agente Comercial", use_container_width=True):
        with st.spinner("Analizando ventas y alertas de inventario..."):
            res_com = ejecutar_agente_comercial()
        st.warning("Respuesta generada por IA — Requiere validación humana")
        if res_com["uso_inventario"]:
            st.success("Interacción activa: este análisis consultó la última alerta del Agente de Inventario en ia_log.")
        else:
            st.info("Ejecuta primero el Agente de Inventario para activar el cruce de productos en riesgo.")
        st.markdown(res_com["analisis"])

st.divider()
st.subheader("Registro de trazabilidad (ia_log)")
logs = listar_logs(limite=30)
if logs:
    st.dataframe(pd.DataFrame(logs), use_container_width=True)
else:
    st.caption("Aún no hay interacciones registradas.")