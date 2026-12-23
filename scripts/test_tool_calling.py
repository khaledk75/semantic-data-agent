import os
import sys
import yaml

from dotenv import load_dotenv
from src.llm.gemini import GeminiLLM
from src.agent.router import route_question


load_dotenv(override=True)

with open("config/settings.yml") as file:
    settings = yaml.safe_load(file)

llm = GeminiLLM(
    api_key=os.environ["GEMINI_API_KEY"],
    model=settings["llm"]["model"]
)

question = " ".join(sys.argv[1:])

call = route_question(question, llm)

print("Question :", question)

if call is None:
    print("Aucun outil selectionne")
else:
    print("Outil selectionne :", call.name)
    print("Arguments :", call.arguments)