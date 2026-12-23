import json
from html import unescape
from collections.abc import Callable

from src.llm.base import LLM
from src.warehouse.base import Warehouse
from src.agent.graph import run_agent_graph as run_agent


def generate_answer(result: dict, llm: LLM) -> str:

    if result["status"] != "ok":
        return (
            "Je ne peux pas repondre a cette question "
            "avec les donnees et indicateurs disponibles."
        )

    if not result["data"]:
        return "Aucun resultat trouve."

    data = json.dumps(
        result["data"],
        ensure_ascii=False,
        default=str
    )

    prompt = f"""
    Tu es un assistant analytique specialise dans les ventes.

    Question :
    {result["question"]}

    Donnees disponibles :
    {data}

    Consignes :
    - Reponds en francais, clairement et simplement.
    - Utilise uniquement les donnees fournies.
    - N'invente aucun chiffre.
    - N'effectue aucun calcul supplementaire.
    - Ne transforme jamais une valeur null en zero.
    - Indique si une valeur est indisponible.
    - Ne montre pas le JSON ni le SQL.
    """

    return llm.generate_text(prompt)


def answer_question(
    question: str,
    contract: dict,
    llm: LLM,
    warehouse: Warehouse,
    document_search: Callable[[str], dict] | None = None
) -> dict:

    result = run_agent(
        question,
        contract,
        llm,
        warehouse,
        document_search
    )

    if "answer" not in result:
        result["answer"] = generate_answer(result, llm)

    if isinstance(result.get("answer"), str):
        result["answer"] = unescape(result["answer"])
    return result