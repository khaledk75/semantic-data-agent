from collections.abc import Callable

from src.llm.base import LLM, ToolCall
from src.warehouse.base import Warehouse

from src.agent.router import route_question
from src.agent.planner import create_plan
from src.semantic.query_builder import build_query


def execute_tool(
    question: str,
    call: ToolCall | None,
    contract: dict,
    llm: LLM,
    warehouse: Warehouse,
    document_search: Callable[[str], dict] | None = None
) -> dict:

    result = {
        "question": question,
        "tool": None,
        "status": "unsupported",
        "reason": None,
        "sql": None,
        "data": None
    }

    if call is None:
        result["reason"] = "Question hors perimetre"
        return result

    result["tool"] = call.name

    if call.name == "get_catalog":

        if call.arguments:
            raise ValueError("Arguments non autorises")

        result["data"] = {
            "metrics": {
                name: info["description"]
                for name, info in contract["metrics"].items()
            },
            "dimensions": {
                name: info["description"]
                for name, info in contract["dimensions"].items()
            }
        }

        result["status"] = "ok"
        return result

    if call.name in ["query_data", "search_documents"]:

        if (
            set(call.arguments) != {"question"}
            or not isinstance(call.arguments["question"], str)
            or not call.arguments["question"].strip()
        ):
            raise ValueError("Arguments invalides")

    if call.name == "query_data":

        plan = create_plan(question, contract, llm)

        if plan["supported"] is not True:
            result["reason"] = plan["reason"]
            return result

        sql, parameters = build_query(
            contract, plan, warehouse
        )

        rows = warehouse.execute(sql, parameters)

        result["sql"] = sql
        result["data"] = rows
        result["status"] = "ok"

        return result

    if call.name == "search_documents":

        if document_search is None:
            result["reason"] = "Moteur RAG non configure"
            return result

        return document_search(question)

    raise ValueError(f"Outil non autorise : {call.name}")

def run_agent(
    question: str,
    contract: dict,
    llm: LLM,
    warehouse: Warehouse,
    document_search: Callable[[str], dict] | None = None
) -> dict:

    call = route_question(question, llm)

    return execute_tool(
        question,
        call,
        contract,
        llm,
        warehouse,
        document_search
    )