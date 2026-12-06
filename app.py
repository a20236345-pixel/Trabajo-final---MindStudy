# PROYECTO FINAL: MindStudy - Apoyo emocional y métodos de estudio

# Paso 1: Importamos las bibliotecas necesarias

import os                
import re                
import streamlit as st   
import pandas as pd      

# Paso 2: Configuramos la página

# Definimos el título de la pestaña del navegador y el ícono
st.set_page_config(page_title="MindStudy", page_icon="🧠")

# Paso 3: Definimos las rutas de los archivos
# Buscamos la carpeta donde está este archivo (app.py)
CARPETA = os.path.dirname(os.path.abspath(__file__))
# Ruta del archivo Excel
ARCHIVO_EXCEL = os.path.join(CARPETA, "base_de_datos.xlsx")
# Carpeta donde guardamos las imágenes
RUTA_IMAGENES = CARPETA  # Las imágenes están en la misma carpeta que app.py
# Ruta del logo
RUTA_LOGO = os.path.join(CARPETA, "logo.png")

# Imagen que corresponde a cada emoción
IMAGENES_EMOCION = {
    "Tristeza": "tristeza.jpg",
    "Frustración": "frustracion.jpg",
    "Miedo": "miedo.jpg",
    "Culpa": "culpa.jpg",
    "Ira": "ira.jpg",
    "Alegría": "alegria.jpg",
}

# Colocamos los nombres de las secciones del menú lateral
SEC_PRESENTACION = "💜 Presentación"
SEC_TEST = "🧠 ¿Cómo te sientes?"
SEC_PROYECTO = "📖 Sobre el proyecto"
SECCIONES = [SEC_PRESENTACION, SEC_TEST, SEC_PROYECTO]

# Paso 4: Estilos personalizados
# Usamos CSS para el fondo lila y los colores de títulos y botones
st.markdown("""
<style>
/* Fondo lila claro de toda la página */
.stApp { background-color: #F3EEFB !important; }

/* Barra lateral en un lila un poco más fuerte */
[data-testid="stSidebar"] { background-color: #E4D9F5 !important; }

/* Color de los títulos */
h1, h2, h3,
[data-testid="stHeading"] h1,
[data-testid="stHeading"] h2,
[data-testid="stHeading"] h3 { color: #5B4B9A !important; }

/* Aspecto de los botones */
.stButton button {
    background-color: #7C6BC4 !important;
    color: white !important;
    border-radius: 12px !important;
    border: none !important;
    padding: 0.5rem 1.2rem !important;
}
.stButton button:hover { background-color: #5B4B9A !important; }
.stButton button:disabled { opacity: 0.4 !important; }
</style>
""", unsafe_allow_html=True)

# Paso 5: Mostramos el logo en la esquina superior izquierda
# Solo se muestra si el archivo existe 
if os.path.isfile(RUTA_LOGO):
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.image(RUTA_LOGO, width=1999)  

# Paso 6: Función para mostrar imágenes de forma segura
def mostrar_imagen(nombre_archivo, ancho=None, pie=None):
    # Muestramos la imagen solo si el archivo existe; "pie" es el texto debajo de la imagen
    ruta = os.path.join(RUTA_IMAGENES, nombre_archivo)
    if not nombre_archivo or not os.path.isfile(ruta):
        return  # Si no existe, no mostramos nada
    if ancho:
        st.image(ruta, width=ancho, caption=pie)
    else:
        try:
            st.image(ruta, caption=pie, use_container_width=True)
        except Exception:
            st.image(ruta, caption=pie)
            # ------------------------------------------------------------
# Limpiamos los enlaces de YouTube
def limpiar_enlace_youtube(url):
    # Busca el código de 11 caracteres del video dentro de cualquier tipo de enlace
    # (youtu.be/..., watch?v=..., shorts/..., embed/...)
    m = re.search(r"(?:youtu\.be/|v=|shorts/|embed/)([A-Za-z0-9_-]{11})", url)
    if m:
        # Armamos un enlace limpio y estándar con solo el código del video
        return f"https://www.youtube.com/watch?v={m.group(1)}"
    return url  # Si no es de YouTube, lo dejamos igual

# Paso 7: Creamos una función para cargar la base de datos

@st.cache_data  # Guardamos los datos en memoria para no leer el Excel cada vez
def cargar_datos():
    df = pd.read_excel(ARCHIVO_EXCEL)  
    df.columns = df.columns.str.strip()  # Quitamos espacios sobrantes en los nombres de columnas
    # Quitamos espacios sobrantes al inicio y al final de todos los textos
    df = df.apply(lambda col: col.str.strip() if col.dtype == "object" else col)
    return df  # Devolvemos la tabla limpia

# Cargamos la base de datos en la variable df
df = cargar_datos()

# Paso 8: Crear la memoria de la página 
# Streamlit vuelve a ejecutar todo el código cada vez que se presiona un botón, por eso guardamos la sección, el paso actual y las respuestas en session_state
if "menu" not in st.session_state:
    st.session_state.menu = SEC_PRESENTACION  # Sección inicial del menú
if "paso" not in st.session_state:
    st.session_state.paso = 1           # Paso actual del test (empieza en el 1)
    st.session_state.emocion = None     # Emoción elegida
    st.session_state.motivo = None      # Motivo elegido
    st.session_state.incapacita = None  # Respuesta Sí / No

# Paso 9: Crear las funciones de los botones

def ir_a_seccion(nombre):
    # Cambia la sección del menú lateral (por ejemplo, desde el botón "Empezar")
    st.session_state.menu = nombre

def ir_al_paso(numero):
    # Cambia el test al paso indicado
    st.session_state.paso = numero

def guardar_emocion():
    # Guarda la emoción elegida y pasa al paso 2
    st.session_state.emocion = st.session_state.sel_emocion
    st.session_state.paso = 2

def guardar_motivo():
    # Guarda el motivo elegido y pasa al paso 3
    st.session_state.motivo = st.session_state.sel_motivo
    st.session_state.paso = 3

def guardar_incapacita():
    # Guarda si la emoción incapacita o no y pasa al paso 4
    st.session_state.incapacita = st.session_state.sel_incapacita
    st.session_state.paso = 4

def reiniciar():
    # Borra todas las respuestas y vuelve al inicio del test
    st.session_state.paso = 1
    st.session_state.emocion = None
    st.session_state.motivo = None
    st.session_state.incapacita = None

# Paso 10: Creamos la función que busca el resultado en la base de datos

def buscar_resultado():
    # Filtramos la tabla: la fila debe coincidir con las 3 respuestas
    fila = df[
        (df["Emoción"] == st.session_state.emocion) &
        (df["Motivo"] == st.session_state.motivo) &
        (df["Incapacita"] == st.session_state.incapacita)
    ]
    if fila.empty:        # Si no hay ninguna coincidencia...
        return None       # ...devolvemos None
    return fila.iloc[0]   # Si hay, devolvemos la primera fila encontrada

# Paso 11: Sección 1 - Presentación
# Título principal
def mostrar_presentacion():
    st.title("🧠¡Bienvenidxs!") 
    mostrar_imagen("portada.png", pie="Imagen de portada del proyecto")

    st.write(
        "MindStudy es una página pensada para ayudarte a entender "
        "cómo te sientes y a encontrar un método de estudio que se adapte a tu "
        "estado emocional. Aquí puedes elegir la emoción que estás sintiendo, "
        "el motivo y si te impide cumplir con tus actividades, y recibirás una "
        "explicación, un mensaje de apoyo y una técnica de estudio con un video "
        "complementario."
    )

    st.subheader("¿Cómo funciona?")
    st.write("1. Elige la emoción que sientes.")
    st.write("2. Indica el motivo: familiar, académico o personal.")
    st.write("3. Responde si esa emoción te incapacita o no.")
    st.write("4. Lee la explicación y el mensaje, y decide si quieres un método de estudio.")

    # Imagen del "cerebrito" centrada, justo antes del aviso profesional
    RUTA_IMG_PRES = os.path.join(CARPETA, "cerebrito.png")
    if os.path.isfile(RUTA_IMG_PRES):
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            st.image(RUTA_IMG_PRES, width=400)

    # Colocamos un aviso importante.
    st.info(
        "MindStudy es una guía de apoyo y no reemplaza la atención de un "
        "profesional de la salud mental."
    )

    # Botón que lleva al test (cambia la sección del menú)
    st.button("Empezar 🧠", on_click=ir_a_seccion, args=(SEC_TEST,))

# Paso 12: Sección 2 - El test y las preguntas
def mostrar_test():
    st.title("🧠 ¿Cómo te sientes hoy?")

    # Elegimos la emoción
    if st.session_state.paso == 1:
        st.subheader("Paso 1: ¿Cómo te sientes?")
        emociones = df["Emoción"].unique()  
        st.selectbox("Elige la emoción que sientes:", emociones,
                     index=None, placeholder="Selecciona una opción...",
                     key="sel_emocion")
        # Botón Siguiente: desactivado hasta que se elija una emoción
        st.button("Siguiente ➡️", on_click=guardar_emocion,
                  disabled=st.session_state.sel_emocion is None)

    # Elegimos el motivo
    elif st.session_state.paso == 2:
        st.subheader("Paso 2: ¿Cuál es el motivo?")
        st.write(f"Te sientes: **{st.session_state.emocion}**")
                # Mostramos la imagen de la emoción elegida (si existe)
        mostrar_imagen(IMAGENES_EMOCION.get(st.session_state.emocion, ""), ancho=250)
        motivos = df["Motivo"].unique()  # Lista de motivos sin repetir
        st.selectbox("Elige el motivo de esa emoción:", motivos,
                     index=None, placeholder="Selecciona una opción...",
                     key="sel_motivo")
        col1, col2 = st.columns(2)  # Dos columnas para poner los botones lado a lado
        with col1:
            st.button("⬅️ Atrás", on_click=ir_al_paso, args=(1,))
        with col2:
            st.button("Siguiente ➡️", on_click=guardar_motivo,
                      disabled=st.session_state.sel_motivo is None)

    # Elegimos si la emoción te incapacita
    elif st.session_state.paso == 3:
        st.subheader("Paso 3: ¿Esta emoción te incapacita?")
        st.write("Es decir, ¿sientes que no puedes estudiar ni hacer tus actividades con normalidad?")
        st.radio("Selecciona una respuesta:", ["Sí", "No"],
                 index=None, horizontal=True, key="sel_incapacita")
        col1, col2 = st.columns(2)
        with col1:
            st.button("⬅️ Atrás", on_click=ir_al_paso, args=(2,))
        with col2:
            st.button("Siguiente ➡️", on_click=guardar_incapacita,
                      disabled=st.session_state.sel_incapacita is None)

    # Mostramos la explicación
    elif st.session_state.paso == 4:
        resultado = buscar_resultado()  # Buscamos la fila que coincide
        if resultado is None:
            # Si no existe esa combinación, avisamos a la persona
            st.warning("No encontré información para esa combinación.")
            st.button("Volver a empezar 🔄", on_click=reiniciar)
        else:
            st.subheader("Qué está pasando")
            # Imagen según la emoción elegida 
            mostrar_imagen(IMAGENES_EMOCION.get(st.session_state.emocion, ""), ancho=300)
            # Resumen de lo que eligió la persona
            st.caption(f"Emoción: {st.session_state.emocion} · "
                       f"Motivo: {st.session_state.motivo} · "
                       f"Incapacita: {st.session_state.incapacita}")
            st.write(resultado["Explicación"])  # Texto de la columna Explicación
            st.button("Siguiente ➡️", on_click=ir_al_paso, args=(5,))

    # Paso 13: Mostramos el mensaje
    elif st.session_state.paso == 5:
        resultado = buscar_resultado()
        st.subheader("Un mensaje para ti 💬")
        st.info(resultado["Mensaje"])  # Recuadro con el mensaje
        st.button("Siguiente ➡️", on_click=ir_al_paso, args=(6,))

    # Paso 14: Preguntamos si quiere un método de estudio
    elif st.session_state.paso == 6:
        st.subheader("¿Deseas obtener un método de estudio ahora?")
        col1, col2 = st.columns(2)
        with col1:
            # Si dice Sí, va a la pantalla del método (paso 7)
            st.button("✅ Sí", on_click=ir_al_paso, args=(7,))
        with col2:
            # Si dice No, va al mensaje de agradecimiento (paso 8)
            st.button("❌ No", on_click=ir_al_paso, args=(8,))

    # Paso 15: Mostramos el método de estudio y el video
    elif st.session_state.paso == 7:
        resultado = buscar_resultado()
        st.subheader("Tu método de estudio 📖")
        st.success(resultado["Método de estudio"]) 

        # Buscamos el enlace dentro del texto de la columna de video
        texto_video = str(resultado["Video complementario"])
        enlace = re.search(r"https?://\S+", texto_video)

        st.subheader("Video complementario 🎥")
        if enlace:
            # Mostramos el texto de introducción sin el enlace
            st.write(texto_video.replace(enlace.group(0), "").strip())
            # Mostramos el video de YouTube dentro de la página
            enlace_limpio = limpiar_enlace_youtube(enlace.group(0).strip()) 
            st.video(enlace_limpio)  # Mostramos el video dentro de la página
            st.markdown(f"[▶️ Abrir el video en YouTube]({enlace_limpio})") 
        else:
            st.write(texto_video)  # Si no hay enlace, mostramos el texto tal cual

        st.button("Finalizar ➡️", on_click=ir_al_paso, args=(8,))

    # Paso 16: Mostramos el mensaje final de agradecimiento
    elif st.session_state.paso == 8:
                # Imagen final centrada, usamos 3 columnas y ponemos la imagen en la del centro
        col_a, col_b, col_c = st.columns([1, 2, 1])
        with col_b:
            mostrar_imagen("imagen_1.jpg", ancho=500)  
        st.subheader("¡Gracias!💜")
        st.write("Muchas gracias por estar aquí "
                 "y espero que te puedas encontrar mejor.")
        st.balloons()  # Animación de globos
        st.button("Volver a empezar 🔄", on_click=reiniciar)

# Sección sobre el proyecto

def mostrar_proyecto():
    st.title("📖 Sobre el proyecto")
    st.subheader("Objetivo")
    st.write("Ofrecer a estudiantes universitarios una guía sencilla que relacione sus emociones "
             "con técnicas de estudio, usando una base de datos propia.")
    st.subheader("Herramientas utilizadas")
    st.write("Python, Streamlit (página web), pandas (lectura de la base de datos) "
             "y un archivo de Excel con las explicaciones, mensajes, métodos y videos.")
    st.subheader("Integrantes")
    st.write("Alexandra de la Cruz y Yamilé Sivipaucar") 
    st.subheader("Créditos de imágenes")
    st.write("Las imágnes fueron sacadas de la plataforma Pinterest y nuestro logo fue elaborado con Canva.")

# Paso 16: Creamos el menú lateral y mostrar la sección elegida
# El menú usa la memoria "menu" para saber qué sección mostrar
st.sidebar.title("Menú")
st.sidebar.radio("Selecciona una sección", SECCIONES, key="menu")

# Según la sección elegida, mostramos su contenido
if st.session_state.menu == SEC_PRESENTACION:
    mostrar_presentacion()
elif st.session_state.menu == SEC_TEST:
    mostrar_test()
else:
    mostrar_proyecto()