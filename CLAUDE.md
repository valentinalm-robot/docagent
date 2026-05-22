# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

DocAgent O&M is a Streamlit app that generates Operations & Maintenance manuals for autonomous robots. It ingests product documents (PDF, Excel, images), embeds them into a local ChromaDB vector store, queries Gemini to fill an 8-section manual template, and exports the result as a PDF.

## Setup and Run

```bash
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # Unix
pip install -r requirements.txt
cp .env.example .env           # fill in real values
streamlit run app.py
```

To bypass Firebase login in development:

```
SKIP_AUTH=true   # set in .env
```

## Required Environment Variables

All must be present in `.env` (local) or `.streamlit/secrets.toml` (Streamlit Cloud):

| Variable | Purpose |
|---|---|
| `GEMINI_API_KEY` | Google Gemini API key |
| `FIREBASE_API_KEY` | Firebase web API key |
| `FIREBASE_AUTH_DOMAIN` | Firebase auth domain |
| `FIREBASE_PROJECT_ID` | Firebase project ID |
| `FIREBASE_STORAGE_BUCKET` | Firebase storage bucket |
| `FIREBASE_MESSAGING_SENDER_ID` | Firebase messaging sender ID |
| `FIREBASE_APP_ID` | Firebase app ID |
| `SKIP_AUTH` | Set `true` to bypass login (dev only) |

`app.py` copies all keys from `st.secrets` → `os.environ` at import time, so the rest of the codebase can use `os.environ.get(...)` uniformly.

## Lint and Format

```bash
ruff check .          # lint
ruff check . --fix    # auto-fix lint issues
ruff format .         # format (black-compatible)
```

Config lives in `pyproject.toml`. Line length is 100, Python 3.12 target.

## Testing

No test suite exists yet. Use pytest:

```bash
pip install pytest
pytest
```

Tests should go in a `tests/` directory. There are currently no expected behaviors formally specified beyond the 8-section manual schema in `templates/manual_template.py`.

## Architecture Gotchas

**`agent/auth.py` is dead code.** `app.py` implements its own inline `check_auth()` and never imports `agent/auth.py`. If auth logic changes, update `app.py` directly — `agent/auth.py` is not used.

**`static/auth.html` (Google OAuth popup) is not wired into `app.py`.** The active auth flow is email+password via pyrebase. Do not confuse the two.

**All application state is `st.session_state`.** Products, manual data, and generation stats are in-memory and reset on page refresh or server restart. ChromaDB persists the vector chunks, but no generated manual content is persisted.

**Images are not pixel-parsed.** `agent/ingestor.py` produces a static placeholder string for image files. The Gemini model is told the image name but never receives pixel data.

**PDF export uses `xhtml2pdf`, not WeasyPrint.** The README mentions WeasyPrint but `requirements.txt` and `pdf_export/exporter.py` use `xhtml2pdf`. The README is wrong.

**Gemini model is hardcoded** as `"gemini-flash-lite-latest"` in `agent/generator.py`. There is no config toggle.

**ChromaDB collection names** are sanitized with a `prod_` prefix and truncated to 63 characters. Very long product names will be silently truncated and may collide.

## Deployment Notes

The app targets both **local dev** and **Streamlit Cloud**:

- **Local**: `.env` file; `data/chroma_db/` persists between runs.
- **Streamlit Cloud**: use `.streamlit/secrets.toml`; the filesystem is **ephemeral** — `data/chroma_db/` is wiped on every restart, so users must re-ingest products after each deployment or cold start.

`enableStaticServing = true` in `.streamlit/config.toml` exposes `static/` at `/_stcore/static/` — this is intentional for `static/auth.html`, even though that file is not yet used by Python code.

## Key Files

- `app.py` — single-file Streamlit UI and auth logic (entry point)
- `agent/generator.py` — Gemini API calls, 8-section generation, `compute_stats()`
- `agent/embedder.py` — SentenceTransformer embeddings + ChromaDB operations
- `agent/ingestor.py` — file text extraction and chunking
- `templates/manual_template.py` — `MANUAL_SECTIONS` schema and file-type keyword mapping
- `pdf_export/exporter.py` — Jinja2 HTML → PDF via xhtml2pdf
