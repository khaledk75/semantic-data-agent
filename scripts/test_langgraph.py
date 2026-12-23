from typing import TypedDict

from langgraph.graph import StateGraph, START, END


class AgentState(TypedDict):
    question: str
    answer: str


def prepare_question(state: AgentState) -> dict:

    return {
        "question": state["question"].strip()
    }


def generate_answer(state: AgentState) -> dict:

    return {
        "answer": f"Question recue : {state['question']}"
    }


builder = StateGraph(AgentState)

builder.add_node("prepare_question", prepare_question)
builder.add_node("generate_answer", generate_answer)

builder.add_edge(START, "prepare_question")
builder.add_edge("prepare_question", "generate_answer")
builder.add_edge("generate_answer", END)

graph = builder.compile()

result = graph.invoke({
    "question": "  Quel est le chiffre d'affaires ?  "
})

print(result)

assert result["answer"] == "Question recue : Quel est le chiffre d'affaires ?"

print("TEST OK")