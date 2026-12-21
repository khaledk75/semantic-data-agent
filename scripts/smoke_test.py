import os

from dotenv import load_dotenv
from google.cloud import bigquery
from google import genai

load_dotenv(override=True)

# Test BigQuery
bq_client = bigquery.Client(
    project=os.environ["BIGQUERY_PROJECT_ID"]
)

rows = bq_client.query(
    "SELECT 'Hello World' AS message"
).result()

for row in rows:
    print("BigQuery :", row.message)

# Test Gemini
llm_client = genai.Client(
    api_key=os.environ["GEMINI_API_KEY"]
)

response = llm_client.models.generate_content(
    model="gemini-3.5-flash-lite",
    contents="Réponds uniquement par Hello World"
)

print("Gemini :", response.text)
