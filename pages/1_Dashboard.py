"""Dashboard gerencial (Persona B). Todo número sale de services/; aquí no se recalcula nada."""
import plotly.express as px
import streamlit as st

from ui_helpers import (
    a_df, cargar_services, columna_numerica, columna_texto, filtros_sidebar,
    fmt_cop, fmt_num, fmt_pct, mostrar_error, primera_columna,
)

st.set_page_config(page_title="Dashboard · Aurora", page_icon="📊", layout="wide")
servicios = cargar_services()

st.title("📊 Dashboard gerencial")

# (clave en calcular_kpis, nombre, formato, definición/fórmula que se muestra al pasar el cursor)
KPIS = [
    ("ventas_totales", "Ventas totales", "cop", "Suma del total de las ventas del periodo."),
    ("ticket_promedio", "Ticket promedio", "cop", "Ventas totales / número de ventas."),
    ("nivel_agotamiento", "Nivel de agotamiento", "pct",
     "Pares producto-sucursal con stock 0 / pares producto-sucursal activos × 100."),
    ("margen_bruto", "Margen bruto", "pct", "(Ventas − costo de lo vendido) / ventas × 100."),
    ("productos_baja_rotacion", "Productos de baja rotación", "int",
     "Productos activos que no alcanzan el umbral de unidades vendidas en el periodo."),
    ("clientes_recurrentes", "Clientes recurrentes", "int", "Clientes con más de una compra en el periodo."),
    ("pedidos_pendientes", "Pedidos de compra pendientes", "int", "Pedidos a proveedores en estado pendiente."),
]
FORMATOS = {"cop": fmt_cop, "pct": fmt_pct, "int": fmt_num}

desde, hasta, sucursal_id, sucursal_nombre = filtros_sidebar(servicios)

try:
    kpis = servicios.calcular_kpis(desde, hasta, sucursal_id)
    df_tendencia = a_df(servicios.tendencia_ventas(desde, hasta, sucursal_id))
    df_sucursal = a_df(servicios.ventas_por_sucursal(desde, hasta))
    df_producto = a_df(servicios.ventas_por_producto(desde, hasta, sucursal_id))
except Exception as error:  # noqa: BLE001 - la interfaz muestra cualquier fallo con un mensaje claro
    mostrar_error(error)
    st.stop()

st.caption(f"Periodo: {desde} a {hasta} · {sucursal_nombre}")

# ---- Tarjetas de KPI (4 + 3) ----
for fila in (KPIS[:4], KPIS[4:]):
    columnas = st.columns(4)
    for columna, (clave, nombre, formato, ayuda) in zip(columnas, fila):
        columna.metric(nombre, FORMATOS[formato](kpis.get(clave)), help=ayuda)

if not kpis.get("ventas_totales"):
    st.info("No hay ventas registradas en este periodo y sucursal. Prueba ampliando el rango de fechas.")

# ---- Gráficos ----
st.markdown("### Visualizaciones")
g1, g2 = st.columns(2)

with g1:
    st.markdown("**Tendencia de ventas por día**")
    x = primera_columna(df_tendencia, "fecha", "dia") or (df_tendencia.columns[0] if not df_tendencia.empty else None)
    y = columna_numerica(df_tendencia, "ingresos", "total", "valor", "ventas")
    if x and y:
        df_tendencia = df_tendencia.sort_values(x)
        fig = px.line(df_tendencia, x=x, y=y, markers=True, labels={x: "Fecha", y: "Ventas (COP)"})
        st.plotly_chart(fig, width="stretch")
    else:
        st.caption("Sin datos para graficar.")

with g2:
    st.markdown("**Ventas por sucursal**")
    x = columna_texto(df_sucursal, "sucursal", "nombre")
    y = columna_numerica(df_sucursal, "ingresos", "total", "ventas")
    if x and y:
        fig = px.bar(df_sucursal, x=x, y=y, labels={x: "Sucursal", y: "Ingresos (COP)"})
        st.plotly_chart(fig, width="stretch")
    else:
        st.caption("Sin datos para graficar.")

st.markdown("**10 productos con más ingresos**")
x = columna_texto(df_producto, "producto", "nombre")
y = columna_numerica(df_producto, "ingresos", "total")
if x and y:
    top = df_producto.nlargest(10, y).sort_values(y)
    fig = px.bar(top, x=y, y=x, orientation="h", labels={x: "Producto", y: "Ingresos (COP)"})
    st.plotly_chart(fig, width="stretch")
else:
    st.caption("Sin datos para graficar.")

# ---- Interpretación ----
st.markdown("### Interpretación")
if kpis.get("ventas_totales"):
    frases = [
        f"Entre {desde} y {hasta} ({sucursal_nombre.lower()}) se vendieron {fmt_cop(kpis.get('ventas_totales'))} "
        f"con un ticket promedio de {fmt_cop(kpis.get('ticket_promedio'))} y un margen bruto de "
        f"{fmt_pct(kpis.get('margen_bruto'))}.",
        f"El nivel de agotamiento es {fmt_pct(kpis.get('nivel_agotamiento'))}, hay "
        f"{fmt_num(kpis.get('productos_baja_rotacion'))} productos de baja rotación y "
        f"{fmt_num(kpis.get('pedidos_pendientes'))} pedidos de compra pendientes de recibir.",
    ]
    nombre_suc = columna_texto(df_sucursal, "sucursal", "nombre")
    ingreso_suc = columna_numerica(df_sucursal, "ingresos", "total", "ventas")
    nombre_prod = columna_texto(df_producto, "producto", "nombre")
    ingreso_prod = columna_numerica(df_producto, "ingresos", "total")
    if nombre_suc and ingreso_suc and nombre_prod and ingreso_prod:
        mejor_suc = df_sucursal.loc[df_sucursal[ingreso_suc].idxmax(), nombre_suc]
        mejor_prod = df_producto.loc[df_producto[ingreso_prod].idxmax(), nombre_prod]
        frases.append(
            f"La sucursal con más ventas en el periodo es {mejor_suc} y el producto con más ingresos es {mejor_prod}."
        )
    for frase in frases:
        st.write("• " + frase)
else:
    st.write("Sin ventas en el periodo seleccionado, no hay resultados que interpretar.")

st.markdown("### Cómo usan estos datos el chatbot y los agentes")
st.write(
    "El chatbot y los dos agentes de IA no calculan por su cuenta: llaman a las mismas funciones de "
    "`services/` que alimentan este dashboard (por ejemplo `calcular_kpis` y `productos_bajo_minimo`). "
    "Por eso sus respuestas se pueden contrastar con estas tarjetas y gráficos. El agente de inventario "
    "prioriza la reposición con los productos bajo el stock mínimo, y el agente comercial usa las ventas por "
    "producto y sucursal para sugerir acciones. Toda recomendación requiere validación humana."
)

# ---- Reporte exportable ----
st.markdown("### Reporte")
if df_sucursal.empty:
    st.caption("No hay datos de ventas por sucursal para exportar.")
else:
    st.download_button(
        "⬇️ Descargar ventas por sucursal (CSV)",
        data=df_sucursal.to_csv(index=False).encode("utf-8-sig"),
        file_name=f"ventas_por_sucursal_{desde}_{hasta}.csv",
        mime="text/csv",
        key="descargar_csv",
    )
