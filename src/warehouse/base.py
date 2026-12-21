from dataclasses import dataclass
from datetime import date
from typing import Protocol


@dataclass(frozen=True)
class QueryParameter:
    name: str
    data_type: str
    value: str | date


class Warehouse(Protocol):

    def qualify_table(self, schema: str, table: str) -> str:
        ...

    def placeholder(self, name: str) -> str:
        ...

    def execute(
        self,
        sql: str,
        parameters: list[QueryParameter] | None = None
    ) -> list[dict]:
        ...