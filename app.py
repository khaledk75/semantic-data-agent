import os
import json
import yaml
import logging
import streamlit as st

from pathlib import Path
from dotenv import load_dotenv

from src.llm.gemini import GeminiLLM
from src.warehouse.bigquery import BigQueryWarehouse
from src.rag.embeddings import GeminiEmbedder
from src.rag.service import DocumentSearch
from src.agent.responder import answer_question


ROOT = Path(__file__).resolve().parent

load_dotenv(ROOT / ".env", override=True)


def ask_agent(question):

    with open(ROOT / "config/settings.yml") as file:
        settings = yaml.safe_load(file)

    with open(ROOT / "semantic/sales.yml") as file:
        contract = yaml.safe_load(file)

    api_key = os.environ["GEMINI_API_KEY"]

    llm = GeminiLLM(
        api_key=api_key,
        model=settings["llm"]["model"]
    )

    warehouse = BigQueryWarehouse(
        os.environ["BIGQUERY_PROJECT_ID"]
    )

    embedder = GeminiEmbedder(
        api_key=api_key,
        model=settings["embeddings"]["model"],
        dimensions=settings["embeddings"]["dimensions"]
    )

    document_search = DocumentSearch(
        embedder,
        llm,
        ROOT / "artifacts/rag/"
    )

    return answer_question(
        question,
        contract,
        llm,
        warehouse,
        document_search
    )


def display_result(result):

    with st.chat_message("assistant"):

        st.markdown(result["answer"])

        if isinstance(result["data"], list) and result["data"]:

            rows = json.loads(
                json.dumps(result["data"], default=str)
            )

            st.dataframe(rows)

        sources = result.get("sources", [])

        if sources:

            st.markdown("**Sources documentaires**")

            for source in sources:

                st.write(
                    f"- {source['title']} "
                    f"({source['chunk_id']})"
                )

            with st.expander("Consulter les passages sources"):

                for source in sources:

                    st.markdown(f"**{source['title']}**")

                    st.caption(source["source"])

                    st.write(source["text"])

                    st.write(
                        "Pertinence :",
                        source["relevance"],
                        "/ 3"
                    )

                    st.divider()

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
    page_title="Semantic Data Agent V2",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Semantic Data Agent — V2")

st.caption(
    "BigQuery · dbt · Gemini · FAISS · BM25"
)


if "history" not in st.session_state:
    st.session_state.history = []


with st.sidebar:

    st.header("Conversation")

    if st.button("Nouvelle conversation"):
        st.session_state.history.clear()

    st.divider()

    st.subheader("Analyse des ventes")

    st.markdown("""
    - Quel est le chiffre d'affaires total ?
    - Combien de commandes ont ete validees ?
    - Quel est le chiffre d'affaires par categorie ?
    """)

    st.divider()

    st.subheader("Recherche documentaire")

    st.markdown("""
    - Comment s'appelle l'IA dans Station 47 ?
    - Quelle serie parle des souvenirs humains ?
    - Quel film mentionne ORION-9 ?
    """)


for result in st.session_state.history:

    with st.chat_message("user"):
        st.write(result["question"])

    display_result(result)


question = st.chat_input(
    "Interrogez les ventes ou le catalogue audiovisuel..."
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