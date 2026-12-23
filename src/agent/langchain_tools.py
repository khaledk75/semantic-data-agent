from collections.abc import Callable

from langchain.tools import tool

from src.llm.base import LLM, ToolCall
from src.warehouse.base import Warehouse
from src.agent.orchestrator import execute_tool


def create_langchain_tools(
    original_question: str,
    contract: dict,
    llm: LLM,
    warehouse: Warehouse,
    document_search: Callable[[str], dict] | None = None
) -> dict:

    def execute(name: str, arguments: dict) -> dict:

        call = ToolCall(
            name=name,
            arguments=arguments
        )

        return execute_tool(
            original_question,
            call,
            contract,
            llm,
            warehouse,
            document_search
        )

    @tool
    def query_data(question: str) -> dict:
        """Interroge les donnees de ventes."""
        return execute(
            "query_data",
            {"question": question}
        )

    @tool
    def get_catalog() -> dict:
        """Liste les metriques et dimensions disponibles."""
        return execute("get_catalog", {})

    @tool
    def search_documents(question: str) -> dict:
        """Recherche dans le catalogue documentaire."""
        return execute(
            "search_documents",
            {"question": question}
        )

    return {
        "query_data": query_data,
        "get_catalog": get_catalog,
        "search_documents": search_documents
    }