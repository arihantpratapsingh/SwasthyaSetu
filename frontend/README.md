# SwasthyaSetu — Frontend

Two-page Next.js frontend for the SwasthyaSetu public health awareness chatbot.

- `/` — landing page (hero, what we do, how it works, language support, live chatbot)
- `/about` — about, mission, vision, why trust us, contact

See the [repository README](../README.md) for the complete two-server setup.

## Architecture

The chatbot UI talks to the existing Python RAG pipeline through a small
FastAPI layer (`SwasthyaSetu/api.py`). Retrieval, validation and generation stay
in Python — nothing about the RAG pipeline was reimplemented in JavaScript.

```
frontend (Next.js :3000)  ──HTTP──>  SwasthyaSetu/api.py (FastAPI :8000)
                                          └─> rag.query_processor.process_query
                                              └─> ChromaDB + Gemini
```

## Prerequisites

- Node.js 18+ (verified on 24.15.0)
- A running backend on `http://127.0.0.1:8000` with a **built vector store**.
  Without `chroma_data/`, the API reports `degraded` and chat requests fail.
  See the root README steps 1–4 for `pip install`, the Gemini key and
  `python ingestion/run_pipeline.py`.

## Running locally

Two processes are needed.

**1. Backend** (from the repository root):

```bash
cd SwasthyaSetu
pip install -r requirements.txt
python -m uvicorn api:app --host 127.0.0.1 --port 8000
```

On startup it loads the vector store and the embedding model, so the first
question is answered at normal speed. Wait for `Application startup complete.`

**2. Frontend** (from this `frontend/` directory):

```bash
npm install

# create the local env file (the defaults already work)
cp .env.example .env.local          # macOS / Linux
copy .env.example .env.local        # Windows cmd
Copy-Item .env.example .env.local   # Windows PowerShell

npm run dev
```

Open http://localhost:3000.

`npm run dev` and `npx next dev` are equivalent. Run both from inside `frontend/`.

## Environment

| Variable | Default | Purpose |
| --- | --- | --- |
| `NEXT_PUBLIC_API_URL` | `http://127.0.0.1:8000` | Base URL of the FastAPI backend |
| `CORS_ORIGINS` (backend) | `http://localhost:3000,http://127.0.0.1:3000` | Extra allowed origins. Loopback origins on any port are always allowed. |

## API contract

`POST /api/chat`

```json
{ "message": "What is dengue?", "language": "English" }
```

```json
{
  "answer": "...",
  "sources": [
    {
      "title": "Dengue and severe dengue",
      "organization": "WHO",
      "publication_date": "",
      "url": "https://www.who.int/news-room/fact-sheets/detail/dengue"
    }
  ],
  "evidence_status": "Verified evidence",
  "language": "English"
}
```

Every value in `sources` comes from the backend. The UI never invents a source.

Other endpoints: `GET /api/health`, `GET /api/suggestions`, `GET /api/disclaimer`.

## Behaviour notes

- **Evidence status** is rendered from the backend string: verified (green),
  conflicting/outdated (amber), insufficient (red).
- **Contact form** validates locally, then opens the user's email client via
  `mailto:`. No mail-sending service is configured, so the UI says the message
  has *not* been sent rather than showing a fake success.
- **Reduced motion** is respected: `prefers-reduced-motion` disables the
  scroll reveals and transitions.
- **Errors** surface as an inline message with a "Try again" action; requests time
  out after 60 seconds.

## Scripts

```bash
npm run dev     # development server
npm run build   # production build
npm start       # serve the production build
npm run lint    # ESLint via next lint
```

## Troubleshooting

**"Could not reach the SwasthyaSetu service"** — the backend is not running on
`:8000`, or `NEXT_PUBLIC_API_URL` points somewhere else.

**Answers fail but `/api/health` responds** — the vector store is empty; run the
ingestion pipeline in `SwasthyaSetu/`.

**Port 3000 busy** — Next.js moves to another port automatically. The backend
allows loopback origins on any port, so no configuration change is needed.

**`npm run dev` never uses 3000** — check `echo $PORT`. Next.js honours that
variable, so `PORT=0` (or any value) overrides the default. Fix with
`PORT=3000 npm run dev` or `unset PORT`.
