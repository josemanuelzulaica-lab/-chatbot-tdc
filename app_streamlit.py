
import streamlit as st
import requests


try:
    API_URL = st.secrets.get(
        "API_URL",
        "http://127.0.0.1:5000"
    )
except FileNotFoundError:
    API_URL = "http://127.0.0.1:5000"

API_URL = API_URL.rstrip("/")


st.set_page_config(
    page_title="Asistente de Tarjetas de Crédito",
    page_icon="💳",
    layout="wide",
    initial_sidebar_state="collapsed"
)


st.markdown("""
<style>


[data-testid="stAppDeployButton"],
[data-testid="stHeader"],
[data-testid="stDecoration"] {
    display: none !important;
}


.block-container {
    max-width: 1450px !important;
    padding-top: 1.5rem !important;
    padding-bottom: 1rem !important;
    padding-left: 2rem !important;
    padding-right: 2rem !important;
}


h1 {
    font-size: 30px !important;
    font-weight: 700 !important;
    margin-bottom: 4px !important;
}

h3 {
    margin-top: 0 !important;
    margin-bottom: 0 !important;
}


div[data-testid="stVerticalBlock"] {
    gap: 0.7rem;
}


[data-testid="stChatMessage"] {
    border-radius: 14px !important;
    padding: 14px !important;
    margin-bottom: 10px !important;
    border: 1px solid #E4E9EF;
    background-color: #F8FAFC;
}


[data-testid="stChatMessage"]:has(
    [data-testid="stChatMessageAvatarUser"]
) {
    background-color: #EAF3FB !important;
    border-color: #D6E7F5 !important;
}

[data-testid="stChatMessage"]:has(
    [data-testid="stChatMessageAvatarAssistant"]
) {
    background-color: #F8FAFC !important;
}

[data-testid="stChatMessageAvatarUser"] {
    background-color: #006DB8 !important;
    border-radius: 12px !important;
}

[data-testid="stChatMessageAvatarAssistant"] {
    background-color: #E7F3F8 !important;
    border-radius: 12px !important;
}

.st-key-btn_limpiar button {
    background-color: #F0F2F5 !important;
    color: #344054 !important;
    border: 1px solid #D6DCE3 !important;
    border-radius: 10px !important;
    min-height: 35px !important;
    font-size: 13px !important;
}

.st-key-btn_limpiar button:hover {
    background-color: #E3E8EF !important;
}

.st-key-panel_imagen {
    background-color: #F8FAFC;
    border: 1px solid #DFE5EC;
    border-radius: 16px;
    padding: 16px;
}

[data-testid="stChatInput"] {
    border-radius: 12px !important;
}

@media (max-width: 768px) {

    .block-container {
        padding-left: 1rem !important;
        padding-right: 1rem !important;
        padding-top: 1rem !important;
    }

    h1 {
        font-size: 23px !important;
    }

}

.st-key-panel_imagen [data-testid="stFileUploaderDropzone"] button {
    position: relative !important;
    color: transparent !important;
}

.st-key-panel_imagen [data-testid="stFileUploaderDropzone"] button::after {
    content: "Subir foto";
    position: absolute;
    top: 50%;
    left: 50%;
    transform: translate(-50%, -50%);
    color: #333333 !important;
    font-size: 14px !important;
    white-space: nowrap;
}

[data-testid="stFileUploaderDropzone"] small {
    display: none !important;
}

[data-testid="stFileUploaderDropzoneInstructions"] {
    display: none !important;
}

[data-testid="stFileUploaderDropzone"] button {
    display: inline-flex !important;
}
</style>
""", unsafe_allow_html=True)


if "mensajes" not in st.session_state:
    st.session_state.mensajes = []

if "version_imagen" not in st.session_state:
    st.session_state.version_imagen = 0


st.title("💳 Asistente de Tarjetas de Crédito")

st.write(
    "Consulta tus dudas sobre pagos, intereses, "
    "fechas de corte y uso de tarjetas de crédito."
)

with st.expander("Aviso importante", expanded=False):
    st.write(
        "Estás interactuando con un asistente virtual. "
        "La información proporcionada puede contener "
        "alguna imprecisión."
    )

    st.write(
        "Si necesitas confirmar información, consulta "
        "directamente con un ejecutivo de BBVA."
    )

    st.warning(
        "Por tu seguridad, evita compartir información "
        "personal, confidencial o sensible."
    )


st.divider()



col_chat, col_imagen = st.columns(
    [7, 3],
    gap="large"
)

with col_chat:

    col_titulo, col_boton = st.columns(
        [4, 2],
        vertical_alignment="center"
    )

    with col_titulo:
        st.markdown("### Chat")

    with col_boton:
        if st.button(
            "Limpiar Chat",
            key="btn_limpiar",
            use_container_width=True
        ):
            st.session_state.mensajes = []
            st.session_state.version_imagen += 1
            st.rerun()

    contenedor_chat = st.container(
        height=450,
        border=True
    )

    with contenedor_chat:

        if not st.session_state.mensajes:
            st.info(
                "¡Hola! Soy tu asistente virtual. "
                "Escribe una pregunta para comenzar."
            )

        for mensaje in st.session_state.mensajes:

            if mensaje["rol"] == "user":

                with st.chat_message(
                    "user",
                    avatar="👤"
                ):
                    st.write(mensaje["contenido"])

            else:

                with st.chat_message(
                    "assistant",
                    avatar="🤖"
                ):
                    st.write(mensaje["contenido"])

    pregunta = st.chat_input(
        "Escribe aquí tu pregunta...",
        key="entrada_chat"
    )



with col_imagen:

    with st.container(key="panel_imagen"):

        st.markdown("### 🖼️ Adjuntar imagen")

        st.caption(
            "Opcional: complementa tu pregunta "
            "con una fotografía."
        )

        imagen = st.file_uploader(
            "Selecciona una imagen",
            type=["png", "jpg", "jpeg"],
            key=(
                f"imagen_chat_"
                f"{st.session_state.version_imagen}"
            )
        )

        if imagen is not None:

            st.image(
                imagen,
                caption="Imagen seleccionada",
                use_container_width=True
            )

            st.success(
                "La imagen se enviará junto "
                "con tu próxima pregunta."
            )

        else:
            st.caption(
                "Formatos permitidos: JPG y PNG."
            )



if pregunta:

    try:
        with st.spinner("Analizando tu consulta..."):

            if imagen is not None:

                respuesta_api = requests.post(
                    f"{API_URL}/api/chat/imagen",
                    data={
                        "pregunta": pregunta
                    },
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
                    json={
                        "pregunta": pregunta
                    },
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

        respuesta = (
            "La API devolvió una respuesta no válida."
        )


    st.session_state.mensajes.append({
        "rol": "user",
        "contenido": pregunta
    })


    st.session_state.mensajes.append({
        "rol": "assistant",
        "contenido": respuesta
    })


    st.session_state.version_imagen += 1

    st.rerun()
