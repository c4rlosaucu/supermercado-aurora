import streamlit as st
from ai.agente_inventario import ejecutar_agente_inventario
from ai.agente_comercial import ejecutar_agente_comercial
from ai.logs import listar_logs

st.set_page_config(page_title="Agentes Inteligentes", layout="wide")
st.title("Agentes Inteligentes y Trazabilidad")
st.info("Los agentes analizan datos reales y proponen recomendaciones. No ejecutan pedidos ni cambios automáticos.")


def _mostrar_tabla(filas: list[dict]) -> None:
    """Muestra una lista de diccionarios con st.dataframe o en tabla Markdown si pandas está bloqueado."""
    if not filas:
        return
    try:
        st.dataframe(filas, width="stretch")
    except ImportError:
        columnas = list(filas[0].keys())
        encabezado = "| " + " | ".join(str(c) for c in columnas) + " |"
        separador = "| " + " | ".join("---" for _ in columnas) + " |"
        cuerpo = []
        for fila in filas:
            valores = []
            for c in columnas:
                texto = str(fila.get(c, "") or "").replace("\n", " ").replace("|", "/")
                if len(texto) > 120:
                    texto = texto[:117] + "..."
                valores.append(texto)
            cuerpo.append("| " + " | ".join(valores) + " |")
        st.markdown("\n".join([encabezado, separador] + cuerpo))


col1, col2 = st.columns(2)

with col1:
    st.subheader("Agente 1: Analista de Inventario")
    if st.button("Ejecutar Agente de Inventario", width="stretch"):
        with st.spinner("Analizando inventario..."):
            res_inv = ejecutar_agente_inventario()
        st.warning("Respuesta generada por IA — Requiere validación humana")
        st.markdown(res_inv["analisis"])
        if res_inv["datos"]:
            _mostrar_tabla(res_inv["datos"])

with col2:
    st.subheader("Agente 2: Analista Comercial")
    if st.button("Ejecutar Agente Comercial", width="stretch"):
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
    _mostrar_tabla(logs)
else:
    st.caption("Aún no hay interacciones registradas.")