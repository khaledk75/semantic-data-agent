from google.cloud import bigquery
from src.warehouse.base import QueryParameter


class BigQueryWarehouse:

    def __init__(self, project_id: str):
        self.project_id = project_id

        self.client = bigquery.Client(
            project=project_id,
            location="EU"
        )

    def qualify_table(self, schema: str, table: str) -> str:
        return f"`{self.project_id}.{schema}.{table}`"

    def placeholder(self, name: str) -> str:
        return f"@{name}"

    def execute(
        self,
        sql: str,
        parameters: list[QueryParameter] | None = None
    ) -> list[dict]:

        config = bigquery.QueryJobConfig(
            maximum_bytes_billed=100_000_000,
            query_parameters=[
                bigquery.ScalarQueryParameter(
                    p.name,
                    p.data_type.upper(),
                    p.value
                )
                for p in (parameters or [])
            ]
        )

        rows = self.client.query(
            sql,
            job_config=config
        ).result()

        return [dict(row.items()) for row in rows]