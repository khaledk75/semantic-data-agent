from google.cloud import bigquery


class BigQueryWarehouse:

    def __init__(self, project_id: str):
        self.project_id = project_id

        self.client = bigquery.Client(
            project=project_id,
            location="EU"
        )

    def qualify_table(self, schema: str, table: str) -> str:
        return f"`{self.project_id}.{schema}.{table}`"

    def execute(self, sql: str) -> list[dict]:

        config = bigquery.QueryJobConfig(
            maximum_bytes_billed=100_000_000
        )

        rows = self.client.query(
            sql,
            job_config=config
        ).result()

        return [dict(row.items()) for row in rows]