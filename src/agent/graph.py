from typing import TypedDict
from collections.abc import Callable

from langgraph.graph import StateGraph, START, END

from src.llm.base import LLM, ToolCall
from src.warehouse.base import Warehouse

from src.agent.router import route_question
from src.agent.orchestrator import execute_tool
from src.agent.langchain_tools import create_langchain_tools


class AgentState(TypedDict, total=False):
    question: str
    call: ToolCall | None
    result: dict


def run_agent_graph(
    question: str,
    contract: dict,
    llm: LLM,
    warehouse: Warehouse,
    document_search: Callable[[str], dict] | None = None
) -> dict:

    def route(state: AgentState) -> dict:

        call = route_question(
            state["question"],
            llm
        )

        return {"call": call}

    def choose_path(state: AgentState) -> str:

        call = state["call"]

        if call is None:
            return "unsupported"

        if call.name not in {
            "query_data",
            "get_catalog",
            "search_documents"
        }:
            raise ValueError(f"Outil non autorise : {call.name}")

        return call.name

    def invoke_tool(state: AgentState) -> dict:

        call = state["call"]

        if call is None:
            raise ValueError("Outil manquant")

        # Validation avant transmission a LangChain

        if call.name == "get_catalog":

            if call.arguments:
                raise ValueError("Arguments non autorises")

        else:

            if (
                set(call.arguments) != {"question"}
                or not isinstance(call.arguments["question"], str)
                or not call.arguments["question"].strip()
            ):
                raise ValueError("Arguments invalides")

        tools = create_langchain_tools(
            state["question"],
            contract,
            llm,
            warehouse,
            document_search
        )

        result = tools[call.name].invoke(
            call.arguments
        )

        return {"result": result}

    def unsupported(state: AgentState) -> dict:

        result = execute_tool(
            state["question"],
            None,
            contract,
            llm,
            warehouse,
            document_search
        )

        return {"result": result}

    builder = StateGraph(AgentState)

    builder.add_node("route", route)
    builder.add_node("query_data", invoke_tool)
    builder.add_node("get_catalog", invoke_tool)
    builder.add_node("search_documents", invoke_tool)
    builder.add_node("unsupported", unsupported)

    builder.add_edge(START, "route")

    builder.add_conditional_edges(
        "route",
        choose_path,
        {
            "query_data": "query_data",
            "get_catalog": "get_catalog",
            "search_documents": "search_documents",
            "unsupported": "unsupported"
        }
    )

    builder.add_edge("query_data", END)
    builder.add_edge("get_catalog", END)
    builder.add_edge("search_documents", END)
    builder.add_edge("unsupported", END)

    graph = builder.compile()

    state = graph.invoke({
        "question": question
    })

    return state["result"]