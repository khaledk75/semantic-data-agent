import json

from google import genai
from google.genai import types
from src.llm.base import ToolDefinition, ToolCall
from src.agent.usage import UsageTracker
from src.llm.retry import call_with_retry


class GeminiLLM:    

    def __init__(
        self,
        api_key: str,
        model: str,
        usage: UsageTracker | None = None
    ):
        
        self.client = genai.Client(
            api_key=api_key,
            http_options=types.HttpOptions(
                retry_options=types.HttpRetryOptions(
                    attempts=1
                )
            )
        )
        self.model = model
        self.usage = usage    

    def generate_json(
        self, prompt: str, schema: dict
    ) -> dict:

        response = self._generate_content(
            model=self.model,
            contents=prompt,
            config={
                "response_mime_type": "application/json",
                "response_json_schema": schema
            }
        )

        if not response.text:
            raise ValueError("Reponse Gemini vide")

        return json.loads(response.text)

    def select_tool(
        self,
        prompt: str,
        tools: list[ToolDefinition]
    ) -> ToolCall | None:

        declarations = [
            types.FunctionDeclaration(
                name=tool.name,
                description=tool.description,
                parameters_json_schema=tool.parameters
            )
            for tool in tools
        ]

        response = self._generate_content(
            model=self.model,
            contents=prompt,
            config=types.GenerateContentConfig(
                tools=[
                    types.Tool(
                        function_declarations=declarations
                    )
                ],
                tool_config=types.ToolConfig(
                    function_calling_config=types.FunctionCallingConfig(
                        mode="AUTO"
                    )
                )
            )
        )

        calls = response.function_calls or []

        if not calls:
            return None

        if len(calls) != 1:
            raise ValueError("Un seul outil autorise par demande")

        call = calls[0]

        return ToolCall(
            name=call.name,
            arguments=dict(call.args or {})
        )

    def generate_text(self, prompt: str) -> str:

        response = self._generate_content(
            model=self.model,
            contents=prompt
        )

        if not response.text:
            raise ValueError("Reponse Gemini vide")

        return response.text.strip()

    def _generate_content(self, **kwargs):

        def send():

            if self.usage is not None:
                self.usage.generation_calls += 1

            return self.client.models.generate_content(**kwargs)

        response = call_with_retry(
            send,
            usage=self.usage
        )

        if self.usage is not None:
            self.usage.record_generation(response)

        return response