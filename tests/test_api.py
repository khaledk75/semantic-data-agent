import unittest

from decimal import Decimal
from unittest.mock import patch
from fastapi.testclient import TestClient

from api import app


client = TestClient(app)


class TestAPI(unittest.TestCase):

    def test_health(self):

        response = client.get("/health")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["status"], "ok")

    @patch("api.ask_agent")
    def test_ask(self, mock_agent):

        mock_agent.return_value = {
            "status": "ok",
            "data": [
                {"total_revenue": Decimal("1168.60")}
            ]
        }

        response = client.post(
            "/ask",
            json={"question": "Chiffre d'affaires total ?"}
        )

        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            response.json()["data"][0]["total_revenue"],
            "1168.60"
        )

        mock_agent.assert_called_once()

    def test_empty_question(self):

        response = client.post(
            "/ask",
            json={"question": ""}
        )

        self.assertEqual(response.status_code, 422)

    def test_blank_question(self):

        response = client.post(
            "/ask",
            json={"question": "   "}
        )

        self.assertEqual(response.status_code, 422)

    @patch("api.ask_agent")
    def test_agent_error(self, mock_agent):

        mock_agent.side_effect = RuntimeError("Test error")

        with self.assertLogs(level="ERROR"):

            response = client.post(
                "/ask",
                json={"question": "Question test"}
            )

        self.assertEqual(response.status_code, 500)