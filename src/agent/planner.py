import json

from src.llm.base import LLM


def create_plan(question: str, contract: dict, llm: LLM) -> dict:

    metrics = list(contract["metrics"])
    dimensions = list(contract["dimensions"])

    catalog = {
        "metrics": {
            name: item["description"]
            for name, item in contract["metrics"].items()
        },
        "dimensions": {
            name: {
                "description": item["description"],
                "type": item["type"]
            }
            for name, item in contract["dimensions"].items()
        }
    }

    schema = {
        "type": "object",
        "properties": {
            "supported": {"type": "boolean"},
            "reason": {"type": "string"},

            "metrics": {
                "type": "array",
                "items": {"type": "string", "enum": metrics}
            },

            "dimensions": {
                "type": "array",
                "items": {"type": "string", "enum": dimensions}
            },

            "filters": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "dimension": {
                            "type": "string",
                            "enum": dimensions
                        },
                        "operator": {
                            "type": "string",
                            "enum": ["eq", "ne", "gt", "gte", "lt", "lte"]
                        },
                        "value": {"type": "string"}
                    },
                    "required": ["dimension", "operator", "value"]
                }
            },

            "order_by": {
                "type": "string",
                "enum": metrics + dimensions + [""]
            },

            "direction": {
                "type": "string",
                "enum": ["ASC", "DESC"]
            },

            "limit": {
                "type": "integer",
                "minimum": 1,
                "maximum": 100
            }
        },

        "required": [
            "supported", "reason",
            "metrics", "dimensions", "filters",
            "order_by", "direction", "limit"
        ]
    }

    prompt = f"""
Tu es un assistant analytique specialise dans les ventes.

Utilise exclusivement le catalogue semantique.
Ne genere jamais directement du SQL.
Les filtres sont combines avec AND uniquement.
Utilise eq ou ne pour les filtres textuels.
Pour les dates, utilise le format YYYY-MM-DD.
Pour un mois, utilise order_month et le premier jour du mois.
Ne devine pas une annee manquante si elle est necessaire.

Sans filtre, retourne une liste vide.
Sans tri, retourne une chaine vide pour order_by.
Le tri doit porter sur une colonne selectionnee.
La limite par defaut est 20.

Si la demande ne peut pas etre representee par ce catalogue
ou ces operateurs, retourne supported=false et explique pourquoi.

Catalogue semantique :
{json.dumps(catalog, ensure_ascii=False)}

Question utilisateur :
{question}
"""

    return llm.generate_json(prompt, schema)