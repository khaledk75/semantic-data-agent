from langchain.tools import tool


@tool
def calculate_revenue(quantity: int, unit_price: float) -> float:
    """Calcule le chiffre d'affaires."""
    return quantity * unit_price


result = calculate_revenue.invoke({
    "quantity": 3,
    "unit_price": 50.0
})

print("Outil :", calculate_revenue.name)
print("Resultat :", result)

assert result == 150.0

print("TEST OK")