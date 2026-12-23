import os
import json
import yaml
import logging
import streamlit as st

from pathlib import Path
from dotenv import load_dotenv
from src.llm.gemini import GeminiLLM
from src.warehouse.bigquery import BigQueryWarehouse
from src.agent.responder import answer_question


ROOT = Path(__file__).resolve().parent

load_dotenv(ROOT / ".env", override=True)


def ask_agent(question):

    with open(ROOT / "config/settings.yml") as file:
        settings = yaml.safe_load(file)

    with open(ROOT / "semantic/sales.yml") as file:
        contract = yaml.safe_load(file)

    llm = GeminiLLM(
        api_key=os.environ["GEMINI_API_KEY"],
        model=settings["llm"]["model"]
    )

    warehouse = BigQueryWarehouse(
        os.environ["BIGQUERY_PROJECT_ID"]
    )

    return answer_question(
        question, contract, llm, warehouse
    )


def display_result(result):

    with st.chat_message("assistant"):

        st.markdown(result["answer"])

        if isinstance(result["data"], list) and result["data"]:

            rows = json.loads(
                json.dumps(result["data"], default=str)
            )

            st.dataframe(rows)

        with st.expander("Details techniques"):

            st.write("Outil :", result["tool"])
            st.write("Statut :", result["status"])

            if result["sql"]:
                st.code(result["sql"], language="sql")

            if result["data"] is not None:

                st.json(
                    json.loads(
                        json.dumps(
                            result["data"],
                            default=str
                        )
                    )
                )

            if result["reason"]:
                st.write(result["reason"])


st.set_page_config(
    page_title="Semantic Data Agent",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Semantic Data Agent")
st.caption("BigQuery · dbt · Gemini")


if "history" not in st.session_state:
    st.session_state.history = []


with st.sidebar:

    st.header("Conversation")

    if st.button("Nouvelle conversation"):
        st.session_state.history.clear()

    st.divider()

    st.subheader("Exemples")

    st.markdown("""
    - Quel est le chiffre d'affaires total ?
    - Combien de commandes ont ete validees ?
    - Quel est le chiffre d'affaires par categorie ?
    - Quels indicateurs sont disponibles ?
    """)


for result in st.session_state.history:

    with st.chat_message("user"):
        st.write(result["question"])

    display_result(result)


question = st.chat_input(
    "Posez une question sur les ventes..."
)

if question and question.strip():

    with st.chat_message("user"):
        st.write(question)

    with st.spinner("Analyse en cours..."):

        try:
            result = ask_agent(question)

        except Exception:
            logging.exception("Erreur agent")
            st.error(
                "Erreur technique. Consultez le terminal."
            )

        else:
            st.session_state.history.append(result)
            display_result(result)