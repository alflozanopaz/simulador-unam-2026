import streamlit as st
import json
import random

# Configuración inicial de la página
st.set_page_config(page_title="Simulador UNAM 2026", layout="wide", page_icon="🎓")

# Función para cargar los datos
@st.cache_data
def load_data():
    try:
        with open("data.json", "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        st.error("❌ ERROR: No se encontró el archivo 'data.json'.")
        return None

data = load_data()

if data:
    # --- MENÚ LATERAL ---
    st.sidebar.title("🎯 Menú Principal")
    opcion = st.sidebar.radio("Selecciona una sección:", ["🏠 Inicio", "📚 Temario", "📝 Simulador"])

    # --- SECCIÓN: INICIO ---
    if opcion == "🏠 Inicio":
        st.title(data["metadata"]["title"])
        st.write("Bienvenido a tu herramienta de estudio interactiva para el examen de la UNAM.")
        st.info(f"Contamos con un banco de {data['metadata']['total_questions_in_bank']} preguntas listas para ti.")
        
        st.subheader("Materias incluidas:")
        # Mostrar las materias en columnas
        cols = st.columns(4)
        for i, materia in enumerate(data["materias"]):
            with cols[i % 4]:
                st.markdown(f"### {materia['icono']}")
                st.markdown(f"**{materia['nombre']}**")

    # --- SECCIÓN: TEMARIO ---
    elif opcion == "📚 Temario":
        st.title("📚 Temario de Estudio")
        st.write("Explora los temas que necesitas estudiar por materia.")
        
        for materia in data["materias"]:
            with st.expander(f"{materia['icono']} {materia['nombre']}"):
                for tema in materia["temas"]:
                    st.markdown(f"#### {tema['titulo']}")
                    st.write(tema['resumen'])
                    st.divider()

    # --- SECCIÓN: SIMULADOR ---
    elif opcion == "📝 Simulador":
        st.title("📝 Simulador de Examen")
        
        # Lógica de estados para mantener la pregunta actual
        if "pregunta_actual" not in st.session_state:
            st.session_state.pregunta_actual = 0
            st.session_state.puntuacion = 0
            # Tomamos 10 preguntas al azar para una prueba rápida
            banco_preguntas = data["simulator"]["question_bank"]
            random.shuffle(banco_preguntas)
            st.session_state.preguntas_examen = banco_preguntas[:10]
            st.session_state.respondido = False

        preguntas = st.session_state.preguntas_examen
        indice = st.session_state.pregunta_actual

        if indice < len(preguntas):
            pregunta = preguntas[indice]
            
            # Mostrar progreso
            st.progress((indice) / len(preguntas))
            st.write(f"**Pregunta {indice + 1} de {len(preguntas)}** | Materia: {pregunta['materia']}")
            
            # Mostrar pregunta
            st.subheader(pregunta['enunciado'])
            
            # Opciones de respuesta
            respuesta_usuario = st.radio("Selecciona tu respuesta:", pregunta['opciones'], key=f"radio_{indice}")
            
            if not st.session_state.respondido:
                if st.button("Revisar respuesta"):
                    st.session_state.respondido = True
                    st.rerun()
            else:
                # Verificar respuesta
                indice_correcto = pregunta['correct_index']
                respuesta_correcta = pregunta['opciones'][indice_correcto]
                
                if respuesta_usuario == respuesta_correcta:
                    st.success("¡Correcto! 🎉")
                else:
                    st.error(f"Incorrecto. La respuesta correcta era: {respuesta_correcta}")
                
                st.info(f"**Justificación:** {pregunta['justificacion']}")
                
                if st.button("Siguiente Pregunta"):
                    st.session_state.pregunta_actual += 1
                    st.session_state.respondido = False
                    st.rerun()
        else:
            st.success("¡Has terminado esta ronda del simulador!")
            if st.button("Volver a empezar"):
                # Limpiamos el estado para reiniciar
                del st.session_state.pregunta_actual
                del st.session_state.puntuacion
                del st.session_state.preguntas_examen
                del st.session_state.respondido
                st.rerun()

else:
    st.warning("No se pudieron cargar los datos. Verifica tus archivos.")