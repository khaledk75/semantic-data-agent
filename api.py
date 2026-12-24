import logging

from decimal import Decimal
from fastapi import FastAPI, HTTPException
from fastapi.encoders import jsonable_encoder
from pydantic import BaseModel, Field

from src.agent.service import ask_agent


app = FastAPI(
    title="Semantic Data Agent",
    version="4.0.0"
)


class AskRequest(BaseModel):

    question: str = Field(
        min_length=1,
        max_length=2000
    )


@app.get("/health")
def health() -> dict:

    return {
        "status": "ok",
        "version": "4.0.0"
    }


@app.post("/ask")
def ask(request: AskRequest) -> dict:

    question = request.question.strip()

    if not question:
        raise HTTPException(
            status_code=422,
            detail="Question vide"
        )

    try:

        result = ask_agent(question)

        return jsonable_encoder(
            result,
            custom_encoder={Decimal: str}
        )

    except Exception:

        logging.exception("Erreur agent")

        raise HTTPException(
            status_code=500,
            detail="Erreur technique de l'agent"
        )