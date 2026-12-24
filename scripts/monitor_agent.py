import json

from pathlib import Path
from collections import Counter
from statistics import mean


path = Path("artifacts/monitoring/requests.jsonl")

if not path.exists():
    raise SystemExit("Aucun journal disponible")


with open(path, encoding="utf-8") as file:

    events = [
        json.loads(line)
        for line in file
        if line.strip()
    ]


if not events:
    raise SystemExit("Aucune requete enregistree")


statuses = Counter(
    event["status"] for event in events
)

tools = Counter(
    event["tool"] or "none" for event in events
)

durations = [
    event["duration_seconds"]
    for event in events
]


print("Nombre de requetes :", len(events))
print("Statuts :", dict(statuses))
print("Outils :", dict(tools))
print("Latence moyenne :", round(mean(durations), 2), "s")
print("Latence maximale :", round(max(durations), 2), "s")

print(
    "Taux d'erreur :",
    round(statuses["error"] / len(events) * 100, 2),
    "%"
)

print("\n--- Consommation Gemini ---")

for metric in [
    "generation_calls",
    "embedding_calls",
    "input_tokens",
    "output_tokens",
    "thinking_tokens",
    "total_generation_tokens",
    "generation_usage_reports",
    "embedding_input_tokens",
    "retry_count",
    "embedding_usage_reports"
]:

    total = sum(
        (event.get("usage") or {}).get(metric, 0)
        for event in events
    )

    print(metric, ":", total)