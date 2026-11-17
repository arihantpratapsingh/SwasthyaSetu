# SwasthyaSetu — Python RAG backend

The knowledge and answer engine for the SwasthyaSetu public health chatbot:
document ingestion, ChromaDB retrieval, evidence validation, Gemini generation
and the FastAPI HTTP layer used by the Next.js frontend.

See the [repository README](../README.md) for the full two-server quickstart.

> **Not medical advice.** This service returns general public health awareness
> information and does not replace professional medical advice, diagnosis or
> treatment.

---

## What lives here

```
SwasthyaSetu/
├── api.py                  FastAPI app — the HTTP entry point the frontend calls
├── app.py                  legacy Streamlit UI (optional, separate from the API)
├── config/settings.py      configuration; loads .env and fails fast without GOOGLE_API_KEY
├── ingestion/
│   ├── download_sources.py download the verified WHO / MoHFW / NHM documents
│   ├── run_pipeline.py     end-to-end build: extract → clean → chunk → embed → ChromaDB
│   ├── extract_documents.py  PDF / HTML / CSV / JSON text extraction
│   ├── clean_data.py         normalisation and deduplication
│   ├── chunk_documents.py    overlapping chunking
│   ├── generate_embeddings.py sentence-transformers embeddings (multi-qa-distilbert-cos-v1)
│   ├── build_vectorstore.py  write chunks into a ChromaDB collection
│   └── collect_data.py       source metadata collection
├── rag/
│   ├── retriever.py          ChromaDB similarity search
│   ├── query_processor.py    language handling + pipeline orchestration
│   ├── evidence_validator.py is the retrieved evidence sufficient?
│   └── generator.py          Gemini answer generation with citations
├── safety/
│   ├── safety_guardrails.py  healthcare safety checks
│   ├── refusal_handler.py    refusal when evidence is insufficient
│   └── medical_disclaimer.py disclaimer text per language
├── evaluation/
│   ├── create_questions.py   build an evaluation question set
│   ├── grounded_test.py      RAG-grounded system evaluation
│   ├── ungrounded_test.py    baseline without retrieval
│   └── evaluate.py           metrics
├── tests/                    pipeline tests (retrieval, grounding, refusal, multilingual, ingestion)
├── data/raw/                 source documents — downloaded, not committed
├── chroma_data/              vector store — generated, not committed
├── requirements.txt
└── .env.example
```

`data/raw/` and `chroma_data/` are gitignored. A fresh clone must run the pipeline
below before the API can answer questions.

---

## Setup

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

Requires Python 3.10+ (verified on 3.14.6). The first embedding run downloads the
`multi-qa-distilbert-cos-v1` model from Hugging Face (a few hundred MB) and needs
PyTorch on disk.

### 2. Configure the environment

```bash
cp .env.example .env          # macOS / Linux
copy .env.example .env        # Windows cmd
Copy-Item .env.example .env   # Windows PowerShell
```

```dotenv
GOOGLE_API_KEY=your_google_api_key_here
# optional
CHROMA_PERSIST_PATH=./chroma_data
```

`config/settings.py` raises `ValueError` at import time when `GOOGLE_API_KEY` is
absent, so the API will not start without it.

### 3. Build the vector store

```bash
python ingestion/download_sources.py   # fetch source documents into data/raw/
python ingestion/run_pipeline.py       # extract → clean → chunk → embed → ChromaDB
```

Both commands resolve paths relative to the current directory, so run them from
`SwasthyaSetu/`. A verified run produced:

```
      681 chunks from 32 documents
      681/681 chunks embedded
[5/5] Writing to ChromaDB at chroma_data
Deleted existing collection 'swasthya_setu'
Added 681 chunks to collection 'swasthya_setu'

Done in 1167.5s
Collection 'swasthya_setu' now holds 681 chunks
```

Embedding is CPU-bound — about one minute per batch of 32 chunks, ~19 minutes in
total on this machine. The run rebuilds the collection from `data/raw/` each time
rather than appending, so it is safe to repeat.

Useful flags:

```bash
python ingestion/run_pipeline.py --raw-dir data/raw --persist-dir chroma_data \
                                 --collection swasthya_setu --chunk-size 500 --chunk-overlap 50
```

### 4. Run the API

```bash
python -m uvicorn api:app --host 127.0.0.1 --port 8000
```

Wait for `Application startup complete.`. The lifespan handler loads the vector
store and embedding model before serving, so the first question does not time out.

Verify:

```bash
curl http://127.0.0.1:8000/api/health
# {"status":"ok","documents_indexed":681,"languages":["English","Hindi","Punjabi"]}
```

A `degraded` status with `0` documents means step 3 did not run, or ran from the
wrong directory.

---

## Endpoints

| Method | Path | Purpose |
|---|---|---|
| `POST` | `/api/chat` | answer a question; returns answer, sources, evidence_status |
| `GET` | `/api/health` | status plus number of indexed chunks |
| `GET` | `/api/suggestions` | example questions for the UI |
| `GET` | `/api/disclaimer` | short and extended disclaimer |

`POST /api/chat`:

```json
{ "message": "What is dengue?", "language": "English" }
```

```json
{
  "answer": "…",
  "sources": [
    { "title": "…", "organization": "…", "publication_date": "…", "url": "…" }
  ],
  "evidence_status": "Verified evidence",
  "language": "English"
}
```

Interactive schema docs are served at <http://127.0.0.1:8000/docs>.

### CORS

Loopback origins on **any** port (`http://localhost:<port>`,
`http://127.0.0.1:<port>`) are always allowed, so the Next.js dev server can fall
back to another port without breaking. Any other origin must be listed in
`CORS_ORIGINS`:

```dotenv
CORS_ORIGINS=https://your-domain.example
```

---

## Tests

Each test file is a standalone script with its own `main()` — run them directly,
pytest is not required:

```bash
python tests/test_ingestion.py
python tests/test_retrieval.py
python tests/test_grounding.py
python tests/test_refusal.py
python tests/test_multilingual.py
```

The tests exercise retrieval, grounding, refusal handling, multilingual behaviour
and ingestion. Several require a built vector store plus a valid `GOOGLE_API_KEY`.

On Windows the scripts' `✓` output needs UTF-8, otherwise the run dies with
`UnicodeEncodeError: 'charmap' codec` before reporting anything:

```bash
PYTHONIOENCODING=utf-8 python tests/test_grounding.py
```

---

## Evaluation

```bash
python evaluation/create_questions.py   # build the question set
python evaluation/grounded_test.py      # RAG-grounded run
python evaluation/ungrounded_test.py    # baseline run
python evaluation/evaluate.py           # metrics
```

---

## Legacy Streamlit UI

`app.py` is the original single-process Streamlit interface. It is not used by the
Next.js frontend and is not required to run the API. If you want it anyway:

```bash
pip install streamlit
streamlit run app.py
```

For the current UI, use the `frontend/` Next.js app and the `api.py` server
described above.

---

## Troubleshooting

**`No module named uvicorn`** — `pip install -r requirements.txt` (uvicorn is
declared in `requirements.txt`).

**Import errors for `rag` / `safety`** — start uvicorn from `SwasthyaSetu/`.

**`ValueError: GOOGLE_API_KEY not found`** — `.env` missing or in the wrong
directory.

**`status: degraded`** — vector store missing; run the pipeline in step 3.

**First answer is slow** — the embedding model warms up after startup; only the
first request pays that cost.

---

## Limits

- Answers are bounded by the indexed corpus; questions outside it are refused by
  design.
- No authentication or rate limiting — run this behind a trusted network or add a
  gateway before exposing it publicly.
- Single Uvicorn worker; no horizontal scaling or caching layer.
- The vector store is rebuilt in full, not updated incrementally.
