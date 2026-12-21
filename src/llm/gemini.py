import json
from google import genai


class GeminiLLM:

    def __init__(self, api_key: str, model: str):
        self.client = genai.Client(api_key=api_key)
        self.model = model

    def generate_json(self, prompt: str, schema: dict) -> dict:

        response = self.client.models.generate_content(
            model=self.model,
            contents=prompt,
            config={
                "response_mime_type": "application/json",
                "response_json_schema": schema
            }
        )

        if not response.text:
            raise ValueError("Reponse vide du LLM")

        return json.loads(response.text)