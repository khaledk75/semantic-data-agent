from typing import Protocol


class LLM(Protocol):

    def generate_json(self, prompt: str, schema: dict) -> dict:
        ...