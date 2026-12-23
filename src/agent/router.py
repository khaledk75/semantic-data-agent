from src.llm.base import LLM, ToolDefinition, ToolCall


QUESTION_SCHEMA = {
    "type": "object",
    "properties": {
        "question": {
            "type": "string",
            "description": "Question originale de l'utilisateur"
        }
    },
    "required": ["question"]
}


TOOLS = [
    ToolDefinition(
        name="query_data",
        description=(
            "Interroge les donnees de ventes "
            "et calcule les indicateurs metier."
        ),
        parameters=QUESTION_SCHEMA
    ),
    ToolDefinition(
        name="get_catalog",
        description=(
            "Liste les metriques et dimensions "
            "du catalogue semantique des ventes."
        )
    ),
    ToolDefinition(
        name="search_documents",
        description=(
            "Recherche des informations dans le catalogue "
            "documentaire de films, series et documentaires."
        ),
        parameters=QUESTION_SCHEMA
    )
]


def route_question(
    question: str, llm: LLM
) -> ToolCall | None:

    prompt = f"""
    Tu es un agent specialise dans deux domaines :
    - Analyse des ventes.
    - Recherche documentaire audiovisuelle.

    Utilise query_data pour les analyses quantitatives des ventes.
    Utilise get_catalog pour les metriques et dimensions des ventes.
    Utilise search_documents pour les questions sur les films,
    series, documentaires, synopsis et personnages.

    Si la question est hors de ces domaines,
    n'appelle aucun outil.

    Ne calcule aucun chiffre toi-meme.
    Utilise au maximum un outil.

    Question utilisateur : {question}
    """

    return llm.select_tool(prompt, TOOLS)