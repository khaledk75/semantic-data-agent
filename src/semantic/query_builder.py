from datetime import date

from src.warehouse.base import Warehouse, QueryParameter


OPERATORS = {
    "eq": "=",
    "ne": "!=",
    "gt": ">",
    "gte": ">=",
    "lt": "<",
    "lte": "<="
}


def build_query(
    contract: dict,
    plan: dict,
    warehouse: Warehouse
):

    metrics = plan["metrics"]
    dimensions = plan.get("dimensions", [])
    filters = plan.get("filters", [])

    if not metrics:
        raise ValueError("Aucune metrique selectionnee")

    for names in [metrics, dimensions]:
        if not isinstance(names, list):
            raise ValueError("Liste invalide")

        if not all(isinstance(n, str) for n in names):
            raise ValueError("Identifiant invalide")

        if len(set(names)) != len(names):
            raise ValueError("Identifiants dupliques")

    if not isinstance(filters, list) or len(filters) > 5:
        raise ValueError("Filtres invalides")

    select_parts = []
    group_parts = []
    where_parts = []
    parameters = []

    for dimension in dimensions:

        if dimension not in contract["dimensions"]:
            raise ValueError(f"Dimension inconnue : {dimension}")

        column = contract["dimensions"][dimension]["column"]

        select_parts.append(f"{column} AS {dimension}")
        group_parts.append(column)

    for metric in metrics:

        if metric not in contract["metrics"]:
            raise ValueError(f"Metrique inconnue : {metric}")

        expression = contract["metrics"][metric]["sql"]

        select_parts.append(f"{expression} AS {metric}")

    for index, item in enumerate(filters):

        dimension = item["dimension"]
        operator = item["operator"]
        value = item["value"]

        if dimension not in contract["dimensions"]:
            raise ValueError("Dimension de filtre interdite")

        if operator not in OPERATORS:
            raise ValueError("Operateur interdit")

        definition = contract["dimensions"][dimension]

        column = definition["column"]
        data_type = definition["type"]

        if not isinstance(value, str) or len(value) > 100:
            raise ValueError("Valeur de filtre invalide")

        if data_type == "date":
            value = date.fromisoformat(value)

        elif data_type == "string":

            if operator not in ["eq", "ne"]:
                raise ValueError("Operateur texte invalide")

        else:
            raise ValueError("Type non supporte")

        name = f"p{index}"

        parameters.append(
            QueryParameter(name, data_type, value)
        )

        where_parts.append(
            f"{column} {OPERATORS[operator]} "
            f"{warehouse.placeholder(name)}"
        )

    relation = contract["relation"]

    table = warehouse.qualify_table(
        relation["schema"],
        relation["name"]
    )

    sql = "SELECT\n    " + ",\n    ".join(select_parts)
    sql += f"\nFROM {table}"

    if where_parts:
        sql += "\nWHERE " + "\n  AND ".join(where_parts)

    if group_parts:
        sql += "\nGROUP BY " + ", ".join(group_parts)

    order_by = plan.get("order_by")

    if order_by:

        if order_by not in metrics + dimensions:
            raise ValueError("Tri non autorise")

        direction = plan.get("direction", "DESC").upper()

        if direction not in ["ASC", "DESC"]:
            raise ValueError("Direction invalide")

        sql += f"\nORDER BY {order_by} {direction}"

    limit = plan.get("limit", 20)

    if type(limit) is not int or not 1 <= limit <= 100:
        raise ValueError("Limite invalide")

    sql += f"\nLIMIT {limit}"

    return sql, parameters


def build_sql(contract, plan, warehouse):

    sql, parameters = build_query(contract, plan, warehouse)

    if parameters:
        raise ValueError("Utiliser build_query pour les filtres")

    return sql