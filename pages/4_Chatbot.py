import streamlit as st
from ai.chatbot import responder_pregunta

st.set_page_config(page_title="Chatbot ERP", layout="wide")
st.title("Chatbot Empresarial — SuperMercado Aurora")
st.caption("Consulta datos reales del ERP en lenguaje natural. Todas las respuestas son generadas a partir de los servicios del sistema.")

if "historial_chat" not in st.session_state:
    st.session_state.historial_chat = []

for msg in st.session_state.historial_chat:
    with st.chat_message(msg["rol"]):
        st.markdown(msg["contenido"])
        if msg["rol"] == "assistant":
            st.caption(f"Respuesta generada por IA ({msg['modo']}) | Funciones usadas: {', '.join(msg['funciones']) or 'ninguna'}")

if pregunta := st.chat_input("Ej: ¿Qué productos presentan riesgo de agotamiento?"):
    st.session_state.historial_chat.append({"rol": "user", "contenido": pregunta})
    with st.chat_message("user"):
        st.markdown(pregunta)

    with st.chat_message("assistant"):
        with st.spinner("Consultando el sistema..."):
            res = responder_pregunta(pregunta)
        st.markdown(res["respuesta"])
        st.caption(f"Respuesta generada por IA ({res['modo']}) | Funciones usadas: {', '.join(res['funciones_usadas']) or 'ninguna'}")

    st.session_state.historial_chat.append({
        "rol": "assistant",
        "contenido": res["respuesta"],
        "modo": res["modo"],
        "funciones": res["funciones_usadas"],
    })