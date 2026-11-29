

import os
import tempfile

import streamlit as st

import requests


try:
    API_URL = st.secrets.get(
        "API_URL",
        "http://127.0.0.1:5000"
    )
except FileNotFoundError:
    API_URL = "http://127.0.0.1:5000"


st.set_page_config(
    page_title="Asistente de Tarjetas de Crédito",
    layout="centered"
)


st.markdown("""
<style>
.st-key-imagen_chat [data-testid="stFileUploaderDropzone"] button {
    text-indent: -9999px !important;
    position: relative;
}

.st-key-imagen_chat [data-testid="stFileUploaderDropzone"] button::after {
    content: "Subir";
    position: absolute;
    left: 50%;
    top: 50%;
    transform: translate(-50%, -50%);
    text-indent: 0;
    font-size: 14px;
    color: #333333;
}
</style>
""", unsafe_allow_html=True)

st.title("Asistente para dudas de Tarjetas de Crédito")
st.write(
    "Bienvenid@. Ahora a través de este chat, puedes realizar consultas sobre pagos, "
    "intereses, fechas de corte y uso de tu tarjeta."
)

st.caption(
    "¡Hola! Te informamos que estás interactuando con un asistente virtual, por lo que la información proporcionada podría contener alguna imprecisión."

    "Si tienes alguna duda o requieres confirmar información, te invitamos a contactar directamente a un ejecutivo en cualquiera de nuestras sucursales."

    "Por tu seguridad, evita compartir información personal, confidencial o sensible a través de este chat."
)



if "mensajes" not in st.session_state:
    st.session_state.mensajes = []


col_titulo, col_boton = st.columns([3, 2], vertical_alignment="center")

with col_titulo:
    st.subheader("Conversación")

with col_boton:
    if st.button("Limpiar conversación", use_container_width=True):
        st.session_state.mensajes = []
        st.rerun()

contenedor_chat = st.container(
    height=300,
    border=True
)

with contenedor_chat:
 

    for mensaje in st.session_state.mensajes:
        with st.chat_message(mensaje["rol"]):
            st.write(mensaje["contenido"])



with st.container():

    pregunta = st.chat_input(
        "Tienes alguna duda, escríbela aquí...",
        key="entrada_chat"
    )

    imagen = st.file_uploader(
        "Quiero subir una imagen",
        type=["png", "jpg", "jpeg"],
        key="imagen_chat"
    )

    if imagen is not None:
        st.image(
            imagen,
            caption="Imagen seleccionada",
            width=250
        )



if pregunta:
    try:
        with st.spinner("Analizando tu consulta..."):

            if imagen is not None:
                respuesta_api = requests.post(
                    f"{API_URL}/api/chat/imagen",
                    data={"pregunta": pregunta},
                    files={
                        "imagen": (
                            imagen.name,
                            imagen.getvalue(),
                            imagen.type
                        )
                    },
                    timeout=120
                )
            else:
                respuesta_api = requests.post(
                    f"{API_URL}/api/chat",
                    json={"pregunta": pregunta},
                    timeout=120
                )

            respuesta_api.raise_for_status()
            respuesta = respuesta_api.json()["respuesta"]

    except requests.exceptions.RequestException:
        respuesta = (
            "No fue posible conectar con el servicio. "
            "Verifica que la API Flask esté funcionando."
        )
    except (ValueError, KeyError):
        respuesta = "La API devolvió una respuesta no válida."

    st.session_state.mensajes.append({
        "rol": "user",
        "contenido": pregunta
    })

    st.session_state.mensajes.append({
        "rol": "assistant",
        "contenido": respuesta
    })

    st.rerun()




