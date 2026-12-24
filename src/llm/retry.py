import time
import logging

from google.genai.errors import APIError


RETRYABLE_CODES = {
    408, 429, 500, 502, 503, 504, 529
}


def call_with_retry(operation, usage=None, max_attempts=3):

    for attempt in range(1, max_attempts + 1):

        try:

            return operation()

        except APIError as error:

            if (
                error.code not in RETRYABLE_CODES
                or attempt == max_attempts
            ):
                raise

            delay = 2 ** attempt

            logging.warning(
                "Gemini HTTP %s - retry dans %s secondes",
                error.code,
                delay
            )

            if usage is not None:
                usage.retry_count += 1

            time.sleep(delay)