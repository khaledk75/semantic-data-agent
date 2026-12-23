from dataclasses import dataclass
from typing import Protocol


@dataclass
class ToolDefinition:
    name: str
    description: str
    parameters: dict | None = None


@dataclass
class ToolCall:
    name: str
    arguments: dict


class LLM(Protocol):

    def generate_json(
        self, prompt: str, schema: dict
    ) -> dict:
        ...

    def select_tool(
        self,
        prompt: str,
        tools: list[ToolDefinition]
    ) -> ToolCall | None:
        ...

    def generate_text(
        self, prompt: str
    ) -> str:
        ...