import unittest

from unittest.mock import Mock, patch
from google.genai.errors import ServerError, ClientError

from src.llm.retry import call_with_retry
from src.agent.usage import UsageTracker


class TestRetry(unittest.TestCase):

    @patch("src.llm.retry.time.sleep")
    def test_temporary_error(self, mock_sleep):

        usage = UsageTracker()

        operation = Mock(
            side_effect=[
                ServerError(503, {"message": "Unavailable"}),
                "Success"
            ]
        )

        result = call_with_retry(operation, usage=usage)

        self.assertEqual(result, "Success")
        self.assertEqual(operation.call_count, 2)
        self.assertEqual(usage.retry_count, 1)
        mock_sleep.assert_called_once_with(2)

    @patch("src.llm.retry.time.sleep")
    def test_persistent_error(self, mock_sleep):

        operation = Mock(
            side_effect=ServerError(
                503, {"message": "Unavailable"}
            )
        )

        with self.assertRaises(ServerError):
            call_with_retry(operation)

        self.assertEqual(operation.call_count, 3)
        self.assertEqual(mock_sleep.call_count, 2)

    @patch("src.llm.retry.time.sleep")
    def test_invalid_request(self, mock_sleep):

        operation = Mock(
            side_effect=ClientError(
                400, {"message": "Invalid request"}
            )
        )

        with self.assertRaises(ClientError):
            call_with_retry(operation)

        self.assertEqual(operation.call_count, 1)
        mock_sleep.assert_not_called()