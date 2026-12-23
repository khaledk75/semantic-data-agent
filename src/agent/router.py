from src.llm.base import LLM, ToolDefinition, ToolCall


TOOLS = [
    ToolDefinition(
        name="query_data",
        description=(
            "Interroge les donnees de ventes "
            "pour calculer des indicateurs metier."
        ),
        parameters={
            "type": "object",
            "properties": {
                "question": {
                    "type": "string",
                    "description": "Question originale de l'utilisateur"
                }
            },
            "required": ["question"]
        }
    ),
    ToolDefinition(
        name="get_catalog",
        description=(
            "Liste les metriques et dimensions "
            "disponibles dans la couche semantique."
        )
    )
]


def route_question(
    question: str, llm: LLM
) -> ToolCall | None:

    prompt = f"""
    Tu es un agent analytique specialise dans les ventes.

    Utilise query_data pour les demandes d'analyse des ventes.
    Utilise get_catalog pour les demandes sur les indicateurs
    et dimensions disponibles.

    Si la question est hors de ce domaine,
    n'appelle aucun outil.

    Ne calcule aucun chiffre toi-meme.
    Utilise au maximum un outil.

    Question utilisateur : {question}
    """

    return llm.select_tool(prompt, TOOLS)