import json
import logging
import streamlit as st

import requests


API_URL = "http://127.0.0.1:8000"


def ask_agent(question: str) -> dict:

    response = requests.post(
        f"{API_URL}/ask",
        json={"question": question},
        timeout=120
    )

    response.raise_for_status()

    return response.json()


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
    page_title="Semantic Data Agent V3",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Semantic Data Agent — V3")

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