import unittest
import yaml

from datetime import date
from decimal import Decimal
from pathlib import Path

from src.llm.base import ToolCall
from src.semantic.query_builder import build_query
from src.agent.orchestrator import run_agent
from src.agent.responder import answer_question


ROOT = Path(__file__).resolve().parents[1]


class FakeWarehouse:

    def __init__(self):
        self.calls = []

    def qualify_table(self, schema, table):
        return f"`test_project.{schema}.{table}`"

    def placeholder(self, name):
        return f"@{name}"

    def execute(self, sql, parameters=None):
        self.calls.append((sql, parameters))
        return [{"total_revenue": Decimal("619.70")}]


class FakeLLM:

    def __init__(self, tool=None, plan=None):
        self.tool = tool
        self.plan = plan
        self.text_calls = 0

    def select_tool(self, prompt, tools):
        return self.tool

    def generate_json(self, prompt, schema):
        return self.plan

    def generate_text(self, prompt):
        self.text_calls += 1
        return "Le chiffre d'affaires est de 619,70 euros."


class TestSemanticAgent(unittest.TestCase):

    def setUp(self):

        with open(ROOT / "semantic/sales.yml") as file:
            self.contract = yaml.safe_load(file)

        self.warehouse = FakeWarehouse()

        self.question = "Quel est le chiffre d'affaires a Paris ?"

        self.plan = {
            "supported": True,
            "reason": "",
            "metrics": ["total_revenue"],
            "dimensions": [],
            "filters": [
                {
                    "dimension": "city",
                    "operator": "eq",
                    "value": "Paris"
                },
                {
                    "dimension": "order_month",
                    "operator": "eq",
                    "value": "2026-11-01"
                }
            ],
            "order_by": "",
            "direction": "DESC",
            "limit": 20
        }

    def test_sql_parameters(self):

        sql, params = build_query(
            self.contract, self.plan, self.warehouse
        )

        self.assertIn("city = @p0", sql)
        self.assertIn("order_month = @p1", sql)
        self.assertEqual(params[0].value, "Paris")
        self.assertEqual(params[1].value, date(2026, 11, 1))

    def test_sql_injection(self):

        malicious_value = "' OR 1=1 --"

        self.plan["filters"][0]["value"] = malicious_value

        sql, params = build_query(
            self.contract, self.plan, self.warehouse
        )

        self.assertNotIn(malicious_value, sql)
        self.assertEqual(params[0].value, malicious_value)

    def test_invalid_metric(self):

        self.plan["metrics"] = ["unknown_metric"]

        with self.assertRaises(ValueError):
            build_query(
                self.contract, self.plan, self.warehouse
            )

    def test_query_data(self):

        llm = FakeLLM(
            tool=ToolCall(
                name="query_data",
                arguments={"question": self.question}
            ),
            plan=self.plan
        )

        result = answer_question(
            self.question,
            self.contract,
            llm,
            self.warehouse
        )

        self.assertEqual(result["status"], "ok")

        self.assertEqual(
            result["data"][0]["total_revenue"],
            Decimal("619.70")
        )

        self.assertEqual(len(self.warehouse.calls), 1)
        self.assertEqual(llm.text_calls, 1)

    def test_catalog(self):

        llm = FakeLLM(
            tool=ToolCall("get_catalog", {})
        )

        result = run_agent(
            "Quels indicateurs sont disponibles ?",
            self.contract,
            llm,
            self.warehouse
        )

        self.assertEqual(result["status"], "ok")

        self.assertIn(
            "total_revenue", result["data"]["metrics"]
        )

        self.assertEqual(len(self.warehouse.calls), 0)

    def test_unsupported_question(self):

        llm = FakeLLM()

        result = answer_question(
            "Quelle est la meteo ?",
            self.contract,
            llm,
            self.warehouse
        )

        self.assertEqual(result["status"], "unsupported")
        self.assertEqual(len(self.warehouse.calls), 0)
        self.assertEqual(llm.text_calls, 0)

    def test_unsupported_metric(self):

        self.plan["supported"] = False
        self.plan["reason"] = "Metrique indisponible"

        llm = FakeLLM(
            tool=ToolCall(
                name="query_data",
                arguments={"question": self.question}
            ),
            plan=self.plan
        )

        result = run_agent(
            self.question,
            self.contract,
            llm,
            self.warehouse
        )

        self.assertEqual(result["status"], "unsupported")
        self.assertEqual(len(self.warehouse.calls), 0)

    def test_unauthorized_tool(self):

        llm = FakeLLM(
            tool=ToolCall("delete_data", {})
        )

        with self.assertRaises(ValueError):

            run_agent(
                self.question,
                self.contract,
                llm,
                self.warehouse
            )

        self.assertEqual(len(self.warehouse.calls), 0)


if __name__ == "__main__":
    unittest.main()