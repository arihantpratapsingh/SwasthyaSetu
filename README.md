# SwasthyaSetu — Verified Public Health Information

SwasthyaSetu is a multilingual public health awareness chatbot. It answers health
questions **only** from verified World Health Organization and Government of India
documents, shows the sources behind every answer, and refuses to answer when the
evidence in its knowledge base is insufficient.

Answers are available in **English, Hindi and Punjabi**.

> **Not medical advice.** SwasthyaSetu provides general public health awareness
> information and does not replace professional medical advice, diagnosis or
> treatment. For personal medical concerns, consult a qualified healthcare
> professional.

---

## Table of contents

- [Run it locally (TL;DR)](#run-it-locally-tldr)
- [Architecture](#architecture)
- [Features](#features)
- [Technology stack](#technology-stack)
- [Repository structure](#repository-structure)
- [Prerequisites](#prerequisites)
- [Quickstart](#quickstart)
- [Environment variables](#environment-variables)
- [API reference](#api-reference)
- [Tests](#tests)
- [Troubleshooting](#troubleshooting)
- [Deploy (make it live)](#deploy-make-it-live)
- [Known limitations](#known-limitations)
- [License](#license)

---

## Run it locally (TL;DR)

Two terminals. The backend must be up before the frontend is useful.

**Terminal 1 — backend (port 8000)**

```bash
cd SwasthyaSetu
python -m venv .venv
source .venv/bin/activate          # Windows git bash: source .venv/Scripts/activate
pip install -r requirements.txt

cp .env.example .env               # then put your key in .env

python ingestion/download_sources.py   # only if data/raw/ is empty
python ingestion/run_pipeline.py       # builds chroma_data/ — ~19 min on CPU, once

python -m uvicorn api:app --host 127.0.0.1 --port 8000
```

Ready when you see `Application startup complete.` Check it:

```bash
curl http://127.0.0.1:8000/api/health
# {"status":"ok","documents_indexed":681,...}
```

**Terminal 2 — frontend (port 3000)**

```bash
cd frontend
npm install
cp .env.example .env.local
npm run dev
```

Open <http://localhost:3000>.

The only genuinely slow step is `run_pipeline.py` (it downloads ~30 source
documents, then embeds 681 chunks on CPU). It is a **one-time** build: the
`chroma_data/` folder is gitignored, so every fresh clone needs it once.

Full details, environment variables, API shapes and platform-specific
(Windows) commands follow in [Quickstart](#quickstart) and
[Troubleshooting](#troubleshooting).

---

## Architecture

Two processes run side by side. The browser only ever talks to the Next.js app;
the Next.js app proxies chat requests to the Python API.

```
Browser
   │
   ▼
Next.js frontend  (:3000)      frontend/
   │  POST /api/chat
   ▼
FastAPI backend   (:8000)      SwasthyaSetu/api.py
   │
   ▼
RAG pipeline                   SwasthyaSetu/rag/
   ├── retriever.py            ChromaDB similarity search
   ├── evidence_validator.py   is the evidence sufficient?
   └── generator.py            Gemini answer + citations
        │
        ▼
ChromaDB (local, chroma_data/)  ← built by ingestion/run_pipeline.py
```

The RAG pipeline is **not** reimplemented in JavaScript. `api.py` is a thin HTTP
layer that validates input, calls `rag.query_processor.process_query` and shapes
the result as JSON.

---

## Features

- **Multilingual** — ask in English, Hindi or Punjabi, answer comes back in the
  same language. The knowledge base and the embedding model are English, so a
  Hindi/Punjabi question is translated to English **for retrieval only**
  (`AnswerGenerator.translate_to_english`); generation and citations still run
  in the language the user asked in.
- **Evidence-based** — every answer is retrieved from the indexed knowledge base.
- **Citations** — each answer lists the source title, organization, publication
  date and original URL, taken from the backend (never invented by the UI).
- **Evidence states** — verified (green), conflicting/outdated (amber),
  insufficient (red).
- **Refusal on weak evidence** — instead of guessing, the assistant says it cannot
  support an answer.
- **Two-page UI** — `/` landing + live chatbot, `/about` mission, trust and contact.
- **Accessible** — keyboard focus rings, skip link, `prefers-reduced-motion`
  support, responsive down to 375 px.

---

## Technology stack

| Layer | Technology |
|---|---|
| Frontend | Next.js 15 (App Router), React 19, TypeScript, Tailwind CSS 3, Framer Motion |
| Backend API | Python 3.10+, FastAPI, Uvicorn, Pydantic |
| Retrieval | ChromaDB (persistent local store) |
| Embeddings | `sentence-transformers` (`multi-qa-distilbert-cos-v1`) |
| Generation | Google Gemini (`google-generativeai`) |
| Ingestion | requests, PyMuPDF, BeautifulSoup, pandas |

---

## Repository structure

```
.
├── README.md                     ← you are here
├── .gitignore                    ← protects .env, node_modules, chroma_data, raw PDFs
│
├── frontend/                     ← Next.js app (runs on :3000)
│   ├── app/
│   │   ├── layout.tsx            root layout, fonts, nav/footer
│   │   ├── page.tsx              landing page
│   │   ├── globals.css           design tokens, chrome/emerald theme
│   │   └── about/page.tsx        about + contact
│   ├── components/               14 UI components (Chatbot, ChatMessage, …)
│   ├── lib/                      api client, types, utils
│   ├── .env.example
│   └── package.json
│
└── SwasthyaSetu/                 ← Python RAG backend (runs on :8000)
    ├── api.py                    FastAPI application — the HTTP entry point
    ├── app.py                    legacy Streamlit UI (optional, not used by frontend)
    ├── config/settings.py        configuration, reads .env
    ├── ingestion/                download → extract → clean → chunk → embed → store
    │   ├── download_sources.py   fetch source PDFs/HTML into data/raw/
    │   ├── run_pipeline.py       end-to-end: build chroma_data/ from data/raw/
    │   └── …
    ├── rag/                      retriever, evidence validator, generator
    ├── safety/                   guardrails, refusal handler, disclaimers
    ├── evaluation/               grounded vs ungrounded evaluation scripts
    ├── tests/                    pipeline tests (retrieval, grounding, refusal, …)
    ├── data/raw/                 source documents (downloaded, not committed)
    ├── chroma_data/              vector store (generated, not committed)
    ├── requirements.txt
    └── .env.example
```

---

## Prerequisites

| Requirement | Version | Notes |
|---|---|---|
| Python | 3.10 or newer | verified on 3.14.6 |
| Node.js | 18 or newer | verified on 24.15.0 |
| Google Gemini API key | — | https://aistudio.google.com/app/apikey |
| Disk space | ~1 GB | PyTorch/sentence-transformers + embedding model |
| Network | required once | to download source documents and the embedding model |

---

## Quickstart

> **The vector store is not committed to git.** A fresh clone must build it before
> the chatbot can answer anything. Step 3 below does that.

### 1. Backend dependencies

A virtual environment is strongly recommended — `sentence-transformers` pulls in
PyTorch, which is a large install you do not want in your system Python.

```bash
cd SwasthyaSetu

python -m venv .venv
source .venv/bin/activate              # macOS / Linux
source .venv/Scripts/activate          # Windows (git bash)
.venv\Scripts\activate                # Windows (cmd / PowerShell)

pip install -r requirements.txt
```

The rest of this section assumes the virtual environment is still active; every
`python …` command below must use the same interpreter you installed into.

### 2. Configure the API key

```bash
# macOS / Linux
cp .env.example .env

# Windows (cmd)
copy .env.example .env

# Windows (PowerShell)
Copy-Item .env.example .env
```

Open `.env` and set your key:

```dotenv
GOOGLE_API_KEY=your_google_api_key_here
```

`config/settings.py` raises an error at import time if this is missing, so the
API will not start without it.

### 3. Build the vector store (once, ~15–20 minutes on CPU)

```bash
# still inside SwasthyaSetu/
python ingestion/download_sources.py    # fetch source documents into data/raw/
python ingestion/run_pipeline.py        # extract → clean → chunk → embed → ChromaDB
```

`run_pipeline.py` writes to `./chroma_data` relative to the current directory, so
run it from `SwasthyaSetu/`. A verified run on this corpus produced:

```
      681 chunks from 32 documents
[4/5] Generating embeddings (this is the slow step)
      681/681 chunks embedded
[5/5] Writing to ChromaDB at chroma_data
Deleted existing collection 'swasthya_setu'
Added 681 chunks to collection 'swasthya_setu'

Done in 1167.5s
Collection 'swasthya_setu' now holds 681 chunks
```

Two things to expect:

- **It is slow on CPU.** Embedding is the bottleneck at roughly one minute per
  batch of 32 chunks; the whole run took ~19 minutes here. A GPU is much faster.
- **It rebuilds, it does not append.** The existing `swasthya_setu` collection is
  deleted and recreated from `data/raw/` each time, so the run is safely repeatable.

The first run also downloads the `multi-qa-distilbert-cos-v1` model from Hugging
Face (a few hundred MB) into your local cache.

If you already have `data/raw/` documents, skip `download_sources.py`.

### 4. Start the API

```bash
# still inside SwasthyaSetu/
python -m uvicorn api:app --host 127.0.0.1 --port 8000
```

Wait for `Application startup complete.` — on startup it loads the vector store
and the embedding model, which takes a few seconds.

Sanity check: <http://127.0.0.1:8000/api/health> should return
`{"status":"ok","documents_indexed":681, …}`. If it says `degraded` with
`0` documents, step 3 did not run or ran in the wrong directory.

### 5. Start the frontend (second terminal)

```bash
cd frontend
npm install

# create the local env file (defaults already work)
cp .env.example .env.local          # macOS / Linux
copy .env.example .env.local        # Windows cmd
Copy-Item .env.example .env.local   # Windows PowerShell

npm run dev
```

### 6. Open the site

- <http://localhost:3000> — landing page with the chatbot
- <http://localhost:3000/about> — mission, trust, contact

Both servers must stay running. The first question after a backend restart takes
a few seconds while the embedding model warms up; later questions are faster.

---

## Environment variables

### Backend (`SwasthyaSetu/.env`)

| Variable | Required | Default | Purpose |
|---|---|---|---|
| `GOOGLE_API_KEY` | **yes** | — | Gemini API key used for answer generation |
| `CHROMA_PERSIST_PATH` | no | `./chroma_data` | ChromaDB persistence directory |
| `CORS_ORIGINS` | no | `http://localhost:3000,http://127.0.0.1:3000` | Extra allowed origins, comma separated. Loopback origins on **any** port are always allowed, so a frontend that falls back to another port still works. |

### Frontend (`frontend/.env.local`)

| Variable | Required | Default | Purpose |
|---|---|---|---|
| `NEXT_PUBLIC_API_URL` | no | `http://127.0.0.1:8000` | Base URL of the FastAPI backend |

`.env` and `.env.local` are gitignored. Commit only the `.env.example` templates.

---

## API reference

Base URL: `http://127.0.0.1:8000`

### `POST /api/chat`

Request:

```json
{ "message": "What is dengue?", "language": "English" }
```

`message` is 1–1000 characters. `language` is one of `English`, `Hindi`,
`Punjabi`; anything else falls back to `English`.

Response:

```json
{
  "answer": "Dengue is a viral infection transmitted by Aedes mosquitoes…",
  "sources": [
    {
      "title": "National Guidelines for Clinical Management of Dengue Fever 2023",
      "organization": "NCVBDC, MoHFW",
      "publication_date": "",
      "url": "https://ncvbdc.mohfw.gov.in/…"
    }
  ],
  "evidence_status": "Verified evidence",
  "language": "English"
}
```

### `GET /api/health`

```json
{ "status": "ok", "documents_indexed": 681, "languages": ["English", "Hindi", "Punjabi"] }
```

`status` is `ok` when chunks are indexed, `degraded` when the store is empty.

### `GET /api/suggestions`

```json
{ "questions": ["What is dengue?", "How does malaria spread?", "…"] }
```

### `GET /api/disclaimer?language=English`

```json
{ "short": "…", "extended": "…" }
```

---

## Tests

The backend ships pipeline test scripts covering retrieval, grounding, refusal
handling, multilingual behaviour and ingestion. They are standalone scripts run
directly — **pytest is not required**:

```bash
cd SwasthyaSetu
python tests/test_ingestion.py
python tests/test_retrieval.py
python tests/test_grounding.py
python tests/test_refusal.py
python tests/test_multilingual.py
```

Several of them need a built vector store and a valid `GOOGLE_API_KEY`, so run
steps 1–3 of the quickstart first. Each script prints its own pass/fail output and
exits non-zero on failure.

**Windows:** the scripts print a `✓` character, which the default `cp1252` console
cannot encode. Set UTF-8 output first or you will see `UnicodeEncodeError` instead
of the real result:

```bash
PYTHONIOENCODING=utf-8 python tests/test_grounding.py   # git bash
set PYTHONIOENCODING=utf-8 && python tests/test_grounding.py   # cmd
```

There is no automated test suite for the frontend; `npm run build` is the current
correctness check.

---

## Troubleshooting

**`No module named uvicorn`**
Run `pip install -r requirements.txt` inside `SwasthyaSetu/`.

**`No module named 'rag'` / import errors when starting the API**
Start uvicorn from the `SwasthyaSetu/` directory (`python -m uvicorn api:app …`),
not from the repository root.

**Health endpoint says `degraded`, chatbot answers fail**
The vector store is missing. Run `python ingestion/run_pipeline.py` from
`SwasthyaSetu/` and check that `chroma_data/chroma.sqlite3` exists.

**`ValueError: GOOGLE_API_KEY not found in environment variables`**
`.env` is missing or not in `SwasthyaSetu/`. Copy `.env.example` → `.env` and add
the key.

**Chat shows "Could not reach the SwasthyaSetu service"**
The backend on `:8000` is not running, or `NEXT_PUBLIC_API_URL` points elsewhere.
If the request reaches the backend but is blocked, check `CORS_ORIGINS`.

**`npm run dev` starts on a random port instead of 3000**
Next.js reads the `PORT` environment variable. If `PORT` is set to `0` (or any
other value) in your shell, it wins over the default:

```bash
PORT=3000 npm run dev     # git bash
set PORT=3000 && npm run dev   # cmd
```

Check with `echo $PORT` — `unset PORT` also restores the 3000 default.

**Port already in use**
Start on another port, e.g. `python -m uvicorn api:app --port 8001`, then set
`NEXT_PUBLIC_API_URL=http://127.0.0.1:8001` in `frontend/.env.local` and restart
`npm run dev`. Next.js itself will move to another port automatically if 3000 is
busy — the backend allows loopback on any port, so no change is needed there.

**First answer is slow**
The embedding model is lazy-loaded after startup; the first request after a
restart pays that cost once.

**`npm install` / `npm run dev` fails in `frontend/`**
Run both from inside `frontend/`. `npm run dev` and `npx next dev` are equivalent;
`npx run dev` is not a valid command.

---

## Deploy (make it live)

The backend is heavy Python (FastAPI + sentence-transformers + Chroma), so it needs a
container host with ~1 GB of RAM. A free Hugging Face Space (Docker SDK) is the
cheapest option that fits; Render's free 512 MB instance will be killed by the
embedding model.

`deploy/` contains a ready Dockerfile, the Space card and a deploy script.

```bash
# 1. Once: sign in (paste a WRITE token from huggingface.co/settings/tokens)
hf auth login

# 2. Deploy - packages the API, the config and the 681-chunk store
bash deploy/deploy_hf.sh <your-hf-username>/SwasthyaSetu-API

# 3. In the Space: Settings -> Variables and secrets
#      GOOGLE_API_KEY = <your key>          (secret)
#      CORS_ORIGINS   = <your frontend origin>
```

The Space serves `https://<username>-swasthyasetu-api.hf.space`. Check it with:

```bash
curl https://<username>-swasthyasetu-api.hf.space/api/health
# {"status":"ok","documents_indexed":681,...}
```

Then build the frontend against that URL and host it anywhere that serves Next.js
(Vercel, Netlify, or a Node host):

```bash
echo "NEXT_PUBLIC_API_URL=https://<username>-swasthyasetu-api.hf.space" > frontend/.env.local
cd frontend && npm run build && npm run start
```

`NEXT_PUBLIC_API_URL` is read at **build** time, so rebuild after changing it.
Remember to add the frontend origin to the backend's `CORS_ORIGINS`; loopback
origins are always allowed.

> The Dockerfile and the 7860 start command were validated locally
> (`uvicorn api:app --host 0.0.0.0 --port 7860` returns healthy with 681 chunks),
> but the image itself has not been built here - Docker is not installed on this
> machine - and no Space has been created yet.

---

## Known limitations

- **Contact form does not send email.** It validates locally and hands the message
  to your own mail client via `mailto:`. The UI says the message has not been sent
  rather than faking success. No mail service is configured.
- **No authentication.** The API is intended to run locally or behind a private
  network. There is no user accounts, session handling or per-user rate limiting.
- **No response caching.** Repeated questions re-run retrieval and generation.
- **Single-process backend.** Concurrent load is bounded by the one Uvicorn worker.
- **Vector store is local and disposable.** Rebuilding it is the supported way to
  refresh the knowledge base; there are no incremental updates.
- **Frontend has no automated tests.**
- **`.env` files are never committed.** CI or a new machine must supply
  `GOOGLE_API_KEY` separately.

---

## License

This project is for public health awareness purposes.
