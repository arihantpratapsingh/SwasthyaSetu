#!/usr/bin/env python3
"""FastAPI HTTP layer for SwasthyaSetu.

Wraps the existing RAG pipeline (rag.query_processor.process_query) so a
browser frontend can talk to it. This does not reimplement retrieval or
generation - it only validates input, calls the existing code and shapes
the response for JSON.

Run:
    uvicorn api:app --reload --port 8000
"""

import logging
import os
import sys
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

# Make the package importable whether this file is run from the project root
# or from inside SwasthyaSetu/.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from rag.query_processor import (  # noqa: E402
    process_query,
    get_retriever,
    get_embedding_model,
)
from safety.medical_disclaimer import (  # noqa: E402
    get_extended_disclaimer,
    disclaimer_in_language,
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

SUPPORTED_LANGUAGES = ["English", "Hindi", "Punjabi"]

SUGGESTED_QUESTIONS = [
    "What is dengue?",
    "How does malaria spread?",
    "What are the symptoms of tuberculosis?",
    "How can I prevent seasonal diseases?",
    "What is the importance of vaccination?",
]

# Comma-separated list, e.g. "http://localhost:3000,https://example.com"
_origins = os.getenv(
    "CORS_ORIGINS",
    "http://localhost:3000,http://127.0.0.1:3000",
)
ALLOWED_ORIGINS = [o.strip() for o in _origins.split(",") if o.strip()]

def warm_up():
    """Load the vector store and embedding model before serving traffic.

    Both are expensive to initialise. Doing this at startup means the first
    user question is answered at normal speed instead of timing out.
    """
    try:
        retriever = get_retriever()
        logger.info("Vector store ready (%s chunks)", retriever.collection.count())
    except Exception as exc:  # pragma: no cover - diagnostic path
        logger.error("Warm-up could not load the vector store: %s", exc)

    try:
        if get_embedding_model() is None:
            logger.error("Warm-up could not load an embedding model")
        else:
            logger.info("Embedding model ready")
    except Exception as exc:  # pragma: no cover - diagnostic path
        logger.error("Warm-up failed while loading the embedding model: %s", exc)


@asynccontextmanager
async def lifespan(_app: FastAPI):
    """Run warm-up before the server accepts requests."""
    warm_up()
    yield


app = FastAPI(
    title="SwasthyaSetu API",
    description="Public health awareness chatbot backed by verified WHO and Government of India sources.",
    version="1.0.0",
    lifespan=lifespan,
)

# Always allow loopback origins on any port. Next.js falls back to a random
# port when 3000 is busy, and a blocked preflight looks identical to the API
# being down. Non-loopback origins still have to be listed explicitly.
LOOPBACK_ORIGIN_REGEX = r"http://(localhost|127\.0\.0\.1)(:\d+)?$"

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_origin_regex=LOOPBACK_ORIGIN_REGEX,
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=1000)
    language: str = Field(default="English")


class Source(BaseModel):
    title: str = ""
    organization: str = ""
    publication_date: str = ""
    url: str = ""


class ChatResponse(BaseModel):
    answer: str
    sources: list[Source]
    evidence_status: str
    language: str


@app.get("/api/health")
def health():
    """Report API health and how many chunks are indexed."""
    try:
        retriever = get_retriever()
        count = retriever.collection.count() if retriever else 0
    except Exception as exc:  # pragma: no cover - diagnostic path
        logger.error("Health check could not read vector store: %s", exc)
        count = -1

    return {
        "status": "ok" if count > 0 else "degraded",
        "documents_indexed": count,
        "languages": SUPPORTED_LANGUAGES,
    }


@app.get("/api/suggestions")
def suggestions():
    return {"questions": SUGGESTED_QUESTIONS}


@app.get("/api/disclaimer")
def disclaimer(language: str = "English"):
    return {
        "short": disclaimer_in_language(language),
        "extended": get_extended_disclaimer(),
    }


@app.post("/api/chat", response_model=ChatResponse)
def chat(payload: ChatRequest):
    message = (payload.message or "").strip()
    if not message:
        raise HTTPException(status_code=400, detail="Message cannot be empty.")

    language = payload.language if payload.language in SUPPORTED_LANGUAGES else "English"

    try:
        result = process_query(message, language)
    except Exception as exc:
        logger.exception("Query processing failed")
        raise HTTPException(
            status_code=500,
            detail="The knowledge service could not process this question.",
        ) from exc

    sources = [
        Source(
            title=str(s.get("title") or "Untitled source"),
            organization=str(s.get("organization") or ""),
            publication_date=str(s.get("publication_date") or ""),
            url=str(s.get("url") or ""),
        )
        for s in (result.get("sources") or [])
    ]

    return ChatResponse(
        answer=result.get("answer") or "",
        sources=sources,
        evidence_status=result.get("evidence_status") or "unknown",
        language=language,
    )


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("api:app", host="127.0.0.1", port=8000, reload=False)
