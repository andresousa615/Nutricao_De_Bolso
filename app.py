"""Interface web em Streamlit: streamlit run app.py"""

import streamlit as st

from nutricao_de_bolso import config
from nutricao_de_bolso.assistant import NutritionAssistant
from nutricao_de_bolso.rag.retriever import FoodRetriever

st.set_page_config(page_title="Nutrição de Bolso", page_icon="🥗", layout="centered")


@st.cache_resource
def load_retriever() -> FoodRetriever:
    # A tabela e o índice são construídos uma vez e partilhados por todas as sessões.
    return FoodRetriever.from_usda()


if "assistant" not in st.session_state:
    st.session_state.assistant = NutritionAssistant(load_retriever(), model=config.MODEL_NAME)
assistant: NutritionAssistant = st.session_state.assistant

st.title("🥗 Nutrição de Bolso")
st.caption(f"Assistente de nutrição com um LLM local ({assistant.model}) e dados nutricionais da USDA.")

with st.sidebar:
    st.subheader("O teu perfil")
    if assistant.profile.values:
        st.markdown(assistant.profile.as_prompt().split("\n", 1)[1])
    else:
        st.write("Ainda vazio.")
    if st.button("Recomeçar conversa"):
        del st.session_state.assistant
        st.rerun()

with st.chat_message("assistant"):
    st.markdown(assistant.greeting())
for turn in assistant.history:
    with st.chat_message(turn.role):
        st.markdown(turn.content)

placeholder = "Escreve a tua pergunta" if assistant.profile.complete else "Escreve a tua resposta"
if text := st.chat_input(placeholder):
    with st.chat_message("user"):
        st.markdown(text)
    with st.chat_message("assistant"), st.spinner("A pensar…"):
        st.markdown(assistant.ask(text))
    st.rerun()
