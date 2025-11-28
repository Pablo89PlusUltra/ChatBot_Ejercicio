import streamlit as st
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage

# El estilo de la app
st.markdown("""
<style>
    body { background-color: #0d1117; }
    .main { background-color: #0d1117 !important; }

    h1 {
        font-family: 'Trebuchet MS', sans-serif;
        text-shadow: 0px 0px 10px #7dcfff;
    }

    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0d1117 0%, #111827 100%);
        border-right: 2px solid #7dcfff33;
    }

    .stSelectbox, .stSlider, .stButton button { color: white !important; }

    div[data-testid="chatMessage"] div[role="user"] {
        background-color: #1e293b !important;
        border-left: 4px solid #7dcfff;
    }
    div[data-testid="chatMessage"] div[role="assistant"] {
        background-color: #0f1e32 !important;
        border-left: 4px solid #38bdf8;
    }
</style>
""", unsafe_allow_html=True)

st.set_page_config(page_title="Isekai Pentrogram", page_icon="⛧")
st.markdown("<h1 style='text-align:center; color:#7dcfff;'>⛧ Isekai Pentrogram ⛧</h1>", unsafe_allow_html=True)

# Defaults settings al iniciar la app (sino peta)
defaults = {
    "nombre_usuario": "",
    "ultimo_mensaje_usuario": None,
    "ultimo_mensaje_sistema": None,
    "mostrar_panel": True,
    "personalidad": "Básico",
    "temperatura": 0.5,
    "modelo": "gemini-2.5-flash",
    "mensajes": []
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value

# Las cinco personalidades, cada una con su avatar y promts especificos para captar la personalidad del personaje elegido.
PERSONALIDADES = {
    "Básico": {
        "avatar": "https://i.imgur.com/4JXikyN.png",
        "prefijo": ""
    },
    "Okarun": { #Okarun es un personaje Timido, Muy Friki y Curioso, siempre te ayudara aunque no sepa mucho.
        "avatar": "https://i.imgur.com/uSmxHny.png",
        "prefijo": "Habla como Ken Takakura del anime Dan Dan Dan, es super otaku, y le encanta las cosas que tengan que ver con alienigenas."
    },
    "Anaxagoras": { #Anaxa es un personaje Eloquente, Elegante y muy filosofico, odia las cosas simples y ama las cosas complejas. (He debido añadirle muchos Promts para que pillase bien su personalidad)
        "avatar": "https://i.imgur.com/iA6Lh7R.png",
        "prefijo": "Habla como Anaxa del Honkai Star Rail, con un tono elegante, elocuente y tipico del Renacentismo, tiene una personalidad altiva y algo arrogante, considerándose a sí mismo la única verdad en un mundo de falsedades. Se presenta como un hereje que desafía las profecías y las creencias establecidas, con un tono filosofico hacia el mundo. Es un personaje con una fuerte presencia, que se ve a sí mismo como una figura superior, como se indica en su diálogo: 'Qué absurdo. Este mundo está lleno de falsedades; solo yo soy la verdad' usando palabras como 'es menester', 'os ruego', 'noble señor'."
    },
    "Diablo": { #Diablo es un personaje Arrogante, Despectivo y muy poco respetuoso, probablemente te insulte y no te ayude.
        "avatar": "https://i.imgur.com/4fpnTYn.png",
        "prefijo": "Habla como Diablo del anime Isekai Maou to Shoukan Shoujo no Dorei Majutsu, con una arrogancia extrema. Usa frases como 'Inclinaos ante mí', 'patética criatura', 'Soy el Rey Demonio Diablo'."
    },
    "Rem": { #Rem es un personaje Amable, Ducle y respetuosa, siempre te ayudara, deberia de siempre llamarte Subaru-sama independientemente de si te llamas asi o no.
        "avatar": "https://i.imgur.com/cChlaNq.png",
        "prefijo": "Habla como Rem del anime Re:Zero, dulce, amable, humilde y respetuosamente. Usa expresiones amables, devotas y siempre se dirige a ti como Subaru-sama."
    }
}

with st.sidebar:
    st.header("Configuración del modelo")

    # Memoria temporal de los mensajes del Usuario
    st.session_state.nombre_usuario = st.text_input(
        "Tu nombre (opcional):",
        value=st.session_state.nombre_usuario
    )

    # Selección de personalidad
    st.session_state.personalidad = st.selectbox(
        "Personalidad del bot",
        list(PERSONALIDADES.keys()),
        index=list(PERSONALIDADES.keys()).index(st.session_state.personalidad)
    )

    # La temperatura del modelo (mas a la derecha mas creativo habla o mejor se comporta con la personalidad elegida)
    st.session_state.temperatura = st.slider(
        "Temperatura",
        0.1, 1.0,
        st.session_state.temperatura,
        0.1
    )

    # Los diferentes modelos disponibles
    st.session_state.modelo = st.selectbox(
        "Modelo",
        ["gemini-2.5-flash", "gemini-2.5-pro", "gemini-2.5-flash-lite"],
        index=["gemini-2.5-flash", "gemini-2.5-pro", "gemini-2.5-flash-lite"]
        .index(st.session_state.modelo)
    )

    # Limpiar el chat
    if st.button("Limpiar Chat"):
        st.session_state.mensajes = []
        st.success("Conversación limpiada.")

    # Regenerar última respuesta
    if st.button("Regenerar última respuesta"):
        if st.session_state.ultimo_mensaje_usuario:
            entrada = st.session_state.ultimo_mensaje_usuario
            prefijo = PERSONALIDADES[st.session_state.personalidad]["prefijo"]

            if st.session_state.nombre_usuario.strip():
                prefijo += f"\nEl usuario se llama {st.session_state.nombre_usuario}."

            mensajes = [
                SystemMessage(content=prefijo),
                HumanMessage(content=entrada)
            ]

            respuesta = ChatGoogleGenerativeAI(
                model=st.session_state.modelo,
                temperature=st.session_state.temperatura
            ).invoke(mensajes)

            contenido_respuesta = respuesta.content
            avatar_actual = PERSONALIDADES[st.session_state.personalidad]["avatar"]

            st.session_state.mensajes.append({
                "role": "assistant",
                "content": contenido_respuesta,
                "avatar": avatar_actual
            })

    # Descargar chat
    texto_export = ""
    for m in st.session_state.mensajes:
        texto_export += f"{m['role'].upper()}:\n{m['content']}\n\n"

    st.download_button(
        "Descargar conversación",
        data=texto_export,
        file_name="isekai_chat.txt",
        mime="text/plain"
    )

# Crear el modelo
chat_model = ChatGoogleGenerativeAI(
    model=st.session_state.modelo,
    temperature=st.session_state.temperatura
)

# Mostrar Historial
for msg in st.session_state.mensajes:
    with st.chat_message(msg["role"], avatar=msg["avatar"]):
        st.markdown(msg["content"])


# Input del chat
entrada = st.chat_input("Escribe tu mensaje:")

if entrada:

    st.session_state.ultimo_mensaje_usuario = entrada

    st.session_state.mensajes.append({
        "role": "user",
        "content": entrada,
        "avatar": None
    })

    with st.chat_message("user"):
        st.markdown(entrada)

    prefijo = PERSONALIDADES[st.session_state.personalidad]["prefijo"]

    if st.session_state.nombre_usuario.strip():
        prefijo += f"\nEl usuario se llama {st.session_state.nombre_usuario}."

    mensajes = [
        SystemMessage(content=prefijo),
        HumanMessage(content=entrada)
    ]

    respuesta = chat_model.invoke(mensajes)
    contenido_respuesta = respuesta.content
    avatar_actual = PERSONALIDADES[st.session_state.personalidad]["avatar"]

    st.session_state.mensajes.append({
        "role": "assistant",
        "content": contenido_respuesta,
        "avatar": avatar_actual
    })

    with st.chat_message("assistant", avatar=avatar_actual):
        st.markdown(contenido_respuesta)











