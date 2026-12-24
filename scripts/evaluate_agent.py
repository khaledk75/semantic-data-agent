import json
import time
import unicodedata

from decimal import Decimal
from datetime import datetime, timezone
from pathlib import Path

from src.agent.service import ask_agent


def normalize(text):

    text = unicodedata.normalize("NFKD", text)

    return "".join(
        char for char in text
        if not unicodedata.combining(char)
    ).casefold()


with open("data/evaluation/questions.json", encoding="utf-8") as file:
    cases = json.load(file)


evaluations = []


for case in cases:

    start = time.perf_counter()
    checks = {}

    try:

        result = ask_agent(case["question"])

        checks["routing"] = result["tool"] == case["tool"]
        checks["status"] = result["status"] == case["status"]

        if "metric" in case:

            rows = result.get("data") or []

            checks["metric"] = (
                isinstance(rows, list)
                and len(rows) == 1
                and case["metric"] in rows[0]
                and rows[0][case["metric"]] is not None
                and Decimal(str(rows[0][case["metric"]]))
                == Decimal(case["value"])
            )

        if "answer_contains" in case:

            checks["answer"] = (
                normalize(case["answer_contains"])
                in normalize(result.get("answer") or "")
            )

        if "source" in case:

            checks["source"] = any(
                source["source"] == case["source"]
                for source in result.get("sources", [])
            )

    except Exception as error:

        checks["execution"] = False
        print("Erreur :", type(error).__name__)

    passed = all(checks.values())

    duration = round(time.perf_counter() - start, 2)

    evaluations.append({
        "id": case["id"],
        "passed": passed,
        "checks": checks,
        "duration_seconds": duration
    })

    print(
        case["id"],
        "PASS" if passed else "FAIL",
        checks,
        duration, "s"
    )


success = sum(item["passed"] for item in evaluations)

score = round(success / len(cases) * 100, 2)

report = {
    "timestamp": datetime.now(timezone.utc).isoformat(),
    "total": len(cases),
    "passed": success,
    "score": score,
    "evaluations": evaluations
}


output = Path("artifacts/evaluation")
output.mkdir(parents=True, exist_ok=True)

with open(output / "latest.json", "w", encoding="utf-8") as file:

    json.dump(
        report,
        file,
        indent=4,
        ensure_ascii=False
    )


print(f"\nScore global : {score}%")

raise SystemExit(0 if success == len(cases) else 1)