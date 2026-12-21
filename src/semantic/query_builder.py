from src.warehouse.base import Warehouse


def build_sql(contract: dict, plan: dict, warehouse: Warehouse) -> str:

    metrics = plan["metrics"]
    dimensions = plan.get("dimensions", [])

    if not metrics:
        raise ValueError("Aucune metrique selectionnee")

    if len(set(metrics)) != len(metrics):
        raise ValueError("Metriques dupliquees")

    if len(set(dimensions)) != len(dimensions):
        raise ValueError("Dimensions dupliquees")

    select_parts = []
    group_parts = []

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

    relation = contract["relation"]

    table = warehouse.qualify_table(
        relation["schema"],
        relation["name"]
    )

    sql = "SELECT\n    " + ",\n    ".join(select_parts)
    sql += f"\nFROM {table}"

    if group_parts:
        sql += "\nGROUP BY " + ", ".join(group_parts)

    order_by = plan.get("order_by")

    if order_by:

        if order_by not in metrics + dimensions:
            raise ValueError("Tri non autorise")

        direction = plan.get("direction", "DESC").upper()

        if direction not in ["ASC", "DESC"]:
            raise ValueError("Direction de tri invalide")

        sql += f"\nORDER BY {order_by} {direction}"

    limit = plan.get("limit", 20)

    if type(limit) is not int or not 1 <= limit <= 100:
        raise ValueError("Limite invalide")

    sql += f"\nLIMIT {limit}"

    return sql