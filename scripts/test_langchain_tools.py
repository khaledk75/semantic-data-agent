from unittest.mock import Mock, patch

from src.agent.langchain_tools import create_langchain_tools


contract = {
    "metrics": {
        "total_revenue": {
            "description": "Chiffre d'affaires total"
        }
    },
    "dimensions": {
        "city": {
            "description": "Ville du client"
        }
    }
}

llm = Mock()

warehouse = Mock()
warehouse.execute.return_value = [
    {"total_revenue": 150.0}
]

document_search = Mock(
    return_value={
        "status": "ok",
        "answer": "Helios"
    }
)


# TEST 1 : Catalogue

tools = create_langchain_tools(
    "Quels indicateurs sont disponibles ?",
    contract,
    llm,
    warehouse,
    document_search
)

result = tools["get_catalog"].invoke({})

assert result["status"] == "ok"
assert "total_revenue" in result["data"]["metrics"]

print("get_catalog : TEST OK")


# TEST 2 : Analyse SQL

question = "Quel est le chiffre d'affaires total ?"

tools = create_langchain_tools(
    question,
    contract,
    llm,
    warehouse,
    document_search
)

with patch(
    "src.agent.orchestrator.create_plan",
    return_value={"supported": True}
), patch(
    "src.agent.orchestrator.build_query",
    return_value=("SELECT 150 AS total_revenue", [])
):

    result = tools["query_data"].invoke({
        "question": question
    })

assert result["status"] == "ok"
assert result["data"][0]["total_revenue"] == 150.0

warehouse.execute.assert_called_once()

print("query_data : TEST OK")


# TEST 3 : Recherche documentaire

question = "Comment s'appelle l'IA dans Station 47 ?"

tools = create_langchain_tools(
    question,
    contract,
    llm,
    warehouse,
    document_search
)

result = tools["search_documents"].invoke({
    "question": question
})

assert result["answer"] == "Helios"

document_search.assert_called_once_with(question)

print("search_documents : TEST OK")

print("\nTous les tests LangChain sont OK")