from typing import Protocol


class Warehouse(Protocol):

    def qualify_table(self, schema: str, table: str) -> str:
        ...

    def execute(self, sql: str) -> list[dict]:
        ...