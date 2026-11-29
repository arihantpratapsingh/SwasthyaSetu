---
title: SwasthyaSetu API
emoji: 🩺
colorFrom: green
colorTo: blue
sdk: docker
app_port: 7860
pinned: false
---

# SwasthyaSetu API

FastAPI backend for the SwasthyaSetu public-health chatbot. Answers are
generated from a Chroma vector store built from WHO and Government of India
documents, then constrained by `rag/generator.py` so the model only uses the
retrieved evidence.

## Required secrets

Set these in **Settings → Variables and secrets** of the Space:

| Name | Value |
| --- | --- |
| `GOOGLE_API_KEY` | Your Google AI Studio API key (secret) |
| `CORS_ORIGINS` | Comma-separated frontend origins, e.g. `http://localhost:3000,https://your-frontend.vercel.app` |

Loopback origins are always allowed, so local frontend development works
against this Space without extra configuration.

## Endpoints

- `GET /api/health` — index size and status
- `GET /api/suggestions` — starter questions
- `GET /api/disclaimer?language=English|Hindi|Punjabi`
- `POST /api/chat` — `{"message": "...", "language": "English"}`
