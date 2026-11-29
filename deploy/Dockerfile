# SwasthyaSetu API — container image for the FastAPI + RAG backend.
#
# Works on any Docker host (Hugging Face Spaces, Render, Railway, Fly.io).
# Hugging Face Spaces expects the port to be 7860; change APP_PORT for others.

FROM python:3.11-slim

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    HF_HOME=/app/.hf-cache \
    APP_PORT=7860

WORKDIR /app

# libgomp1 is required by torch; curl is used by the container healthcheck.
RUN apt-get update \
 && apt-get install -y --no-install-recommends libgomp1 curl \
 && rm -rf /var/lib/apt/lists/*

COPY requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt

# Bake the embedding model into the image so a cold boot does not have to
# download ~90 MB from the Hugging Face Hub before the first answer.
RUN python -c "from sentence_transformers import SentenceTransformer; \
SentenceTransformer('sentence-transformers/multi-qa-distilbert-cos-v1')"

# Application code + the prebuilt Chroma store (681 chunks, ~24 MB).
# GOOGLE_API_KEY is NOT baked in: supply it as a runtime secret/env var.
COPY . /app

EXPOSE 7860

HEALTHCHECK --interval=30s --timeout=10s --start-period=180s --retries=3 \
  CMD curl -fsS "http://127.0.0.1:${APP_PORT}/api/health" || exit 1

CMD ["sh", "-c", "python -m uvicorn api:app --host 0.0.0.0 --port ${APP_PORT}"]
