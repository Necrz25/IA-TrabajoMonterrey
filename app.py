import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from src.A_estrella import a_star
from src.datos import cargar_grafo, heuristica
st.set_page_config(page_title="Metrorrey", page_icon="🚆", layout="wide")
st.subheader("A dónde quieres ir hoy?")

st.markdown("""
    <style>
    /* fondo morado clarito para toda la aplicación */
    .stApp {
        background-color: #f3e8ff;
        color: #2e1065;
    }

    /* fondo morado clarito para la barra lateral */
    [data-testid="stSidebar"] {
        background-color: #e9d5ff;
    }

    /* rectángulo morado oscuro con el título grande "Metrorrey" */
    .titulo-metrorrey {
        background-color: #581c87;
        color: #ffffff;
        padding: 24px 32px;
        border-radius: 14px;
        font-size: 44px;
        font-weight: 800;
        text-align: center;
        letter-spacing: 0.5px;
        margin: 10px 0 22px 0;
        box-shadow: 0 4px 12px rgba(88, 28, 135, 0.25);
    }

    /* caja morada oscura para el mensaje de la barra lateral */
    .caja-sidebar {
        background-color: #581c87;
        color: #ffffff;
        padding: 18px 20px;
        border-radius: 14px;
        font-size: 20px;
        font-weight: 700;
        line-height: 1.35;
        margin-bottom: 20px;
        box-shadow: 0 4px 12px rgba(88, 28, 135, 0.22);
    }

    /* contraste oscuro para etiquetas y textos */
    [data-testid="stSidebar"] label,
    [data-testid="stSidebar"] label p,
    .stMarkdown p {
        color: #2e1065 !important;
        font-weight: 600;
    }

    /* selectbox en morado oscuro con texto blanco */
    [data-baseweb="select"] > div {
        background-color: #581c87 !important;
        border: none !important;
    }
    [data-baseweb="select"] * {
        color: #ffffff !important;
    }
    [data-baseweb="select"] svg {
        fill: #ffffff !important;
    }

    /* boton de calcular ruta en morado oscuro con texto blanco */
    .stButton > button {
        background-color: #581c87;
        border: none;
        border-radius: 10px;
    }
    .stButton > button p {
        color: #ffffff !important;
    }
    .stButton > button:hover {
        background-color: #6b21a8;
    }

    /* tiempo y transbordos en morado oscuro */
    [data-testid="stMetricLabel"] *,
    [data-testid="stMetricValue"] * {
        color: #2e1065 !important;
    }

    /*  desplegable de tramos en morado oscuro con texto blanco */
    [data-testid="stExpander"] summary {
        background-color: #581c87;
        border-radius: 8px;
    }
    [data-testid="stExpander"] summary * {
        color: #ffffff !important;
    }

    /* cabecera de Streamlit del mismo color que el fondo y sin menu */
    [data-testid="stHeader"] {
        background-color: #f3e8ff;
    }
    [data-testid="stToolbar"] {
        display: none;
    }
    </style>

    <div class="titulo-metrorrey">🚆 Metrorrey</div>
    """,
    unsafe_allow_html=True,
)

URL= "data/estaciones_mtrr.csv"
df = pd.read_csv(URL)
id = df.Id
linea = df["linea perteneciente"]
lat = df.lat
lon = df.lon
nombre= df["nombre parada"]

colores={"LINEA 1": "#EF9B12", "LINEA 2": "#02F84C", "LINEA 3": "#B04206"}
fig= go.Figure()
    #añado puntos
fig.add_trace(go.Scattermap(lat=lat, lon=lon, mode='markers',
                                    marker=go.scattermap.Marker(size=10, color='black', opacity=0.8), text=nombre, showlegend=False))
    #dibujo mapa con open street map
fig.update_layout(
    title=dict(
        text="Mapa de estaciones de Metrorrey", font=dict(color="#2e1065", size=26)
    ),
    legend=dict(font=dict(color="#2e1065", size=14), bgcolor="rgba(255,255,255,0.8)"),
    paper_bgcolor="rgba(0,0,0,0)",
    font=dict(color="#2e1065"),
    autosize=True,
    hovermode="closest",
    height=600,
    map=dict(
        center=dict(lat=25.685, lon=-100.305),
        zoom=12,
        style="open-street-map",
    ),
)
    #añado lineas
for linea, color in colores.items():
    df_linea = df[df["linea perteneciente"] == linea]
    fig.add_trace(go.Scattermap(lat=df_linea.lat, lon=df_linea.lon, mode='lines',
                                    marker=go.scattermap.Marker(color=color, opacity=0.8), text=df_linea["nombre parada"], hoverinfo='text', name=linea, line=dict(width=3, color=color)))

# sidebar con un selectbox para que el usuario pueda elegir su origen y destino y que se vea la ruta en el mapa una vez lo elija el usuario
with st.sidebar:
    st.markdown(
      """
        <div class="caja-sidebar">
            Elige tu origen y destino y pulsa el botón de calcular ruta.
        </div>
        """,
      unsafe_allow_html=True,)
    
    # nombre.unique() para que Cuauhtémoc, Félix U. Gómez y Zaragoza no salgan repetidos
    origen = st.selectbox("Origen", (nombre.unique()), index=None, placeholder="Elige estación")
    destino = st.selectbox("Destino", (nombre.unique()), index=None, placeholder="Elige estación")

    calcular = st.button("Calcular ruta")

# traducciones de Id a linea, nombre, lat y lon
linea_de = dict(zip(df.Id, df["linea perteneciente"]))
nombre_de = dict(zip(df.Id, df["nombre parada"]))
lat_de = dict(zip(df.Id, df.lat))
lon_de = dict(zip(df.Id, df.lon))

grafo = cargar_grafo()
def buscar_ruta(nombre_origen, nombre_destino):
    """Devuelve una lista de Ids de la ruta, minutos totales y estaciones expandidas"""
    origenes = set(df[df["nombre parada"] == nombre_origen].Id)
    destinos = set(df[df["nombre parada"] == nombre_destino].Id)
    return a_star(grafo, origenes, destinos, heuristica)

# si no se pulsa el botón, el mapa no cambia
if not calcular:
    st.plotly_chart(fig)

elif origen is None or destino is None:
    st.info("Elige un origen y un destino.")
    st.plotly_chart(fig)

elif origen == destino:
    st.warning("⚠️ Origen y destino coinciden")
    st.plotly_chart(fig)

else:
    #calculamos la ruta y el tiempo
    ruta, tiempo, expandidas = buscar_ruta(origen, destino)
    tramos = []
    for n in ruta:
        # si el tramo es de la misma línea que el anterior, se añade a la lista de nodos del tramo actual; si no, se crea un nuevo tramo
        if tramos and tramos[-1]["linea"] == linea_de[n]:
            tramos[-1]["nodos"].append(n)  
        else:
            tramos.append({"linea": linea_de[n], "nodos": [n]})
    transbordos = len(tramos) - 1

    # muestro el tiempo estimado y transbordos
    col1, col2 = st.columns(2)
    col1.metric("Tiempo estimado", f"{tiempo:.1f} min")
    col2.metric("Transbordos", transbordos)
    st.success("Ruta encontrada")

    # dibujo ruta en el mapa
    fig.add_trace(go.Scattermap(
        lat=[lat_de[n] for n in ruta],
        lon=[lon_de[n] for n in ruta],
        mode='lines+markers',
        line=dict(width=8, color="#e71d0f"),
        marker=go.scattermap.Marker(size=12, color="#e71d0f"),
        text=[nombre_de[n] for n in ruta],
        hoverinfo='text',
        name="Ruta",
    ))
    st.plotly_chart(fig)

    # desplegable con cada tramo
    st.subheader("Tramos de la ruta")
    numero = 1
    for t in tramos:
        paradas = len(t["nodos"]) - 1
        with st.expander(f"Tramo {numero} · {t['linea']} · {paradas} paradas"):
            for n in t["nodos"]:
                st.markdown(f"- {nombre_de[n]}")
        numero = numero + 1
