# Architecture and Implementation Decisions

## Phase 1: Project setup, config, knowledge loading, prompt builder

### Python environment and pinned packages (`backend/requirements.txt`)
- Python interpreter: `3.12.10` (`backend/.venv` created with Python 3.12 rather than 3.15 for full wheel compatibility across `chromadb`, `torch`, and `sentence-transformers`).
- `.gitignore` already contains `.venv/`, which excludes `backend/.venv/` at any depth.
- Installed and pinned versions:
  - `fastapi==0.165.1`
  - `uvicorn[standard]==0.55.0`
  - `anthropic==2.17.0`
  - `pydantic==2.14.4`
  - `pydantic-settings==2.16.4`
  - `python-dotenv==1.2.4`
  - `chromadb==1.5.9`
  - `sentence-transformers==6.3.0`
  - `pdfplumber==0.11.11`
  - `pytest==9.2.0`
  - `httpx==0.29.0`

### Config & guards (`backend/app/config.py`)
- `ALLOWED_ORIGINS` uses `pydantic_settings.NoDecode` with a `before` validator so comma-separated `.env` values parse into `list[str]` without JSON-decoding errors.
- `ANTHROPIC_API_KEY` defaults to `""` with `repr=False` and a `before` validator so missing or blank values fail with `"ANTHROPIC_API_KEY missing in .env"` without exposing the key in `repr()`.
- `BW_SITE_BASE_URL` is included as an optional string (and `extra="ignore"` is set) to match `.env.example`.
- `ensure_not_internal_sop(path)` enforces Ground Rule 3 in code by raising `PermissionError` for any path inside `knowledge/sops/internal/`.

### Knowledge loader (`backend/app/knowledge_loader.py`)
- Override metadata formatting omits missing `Confirmed by` or `Date` parts cleanly (producing `(Confirmed by <by>, <date>)` when both are present).

### Prompt builder (`backend/app/prompt_builder.py`)
- IST datetime formatting uses `dt.day` and `dt.hour % 12 or 12` rather than `%-d` / `%-I` so formatting is identical on Windows and POSIX.
- Placeholder substitution is performed in a single regex pass and followed by a strict check for any remaining `{{...}}` tokens.
- Note on `backend/app/prompts/system_prompt.md` (not modified per Ground Rule 2): the provided file does not contain the `<!-- PER-TURN CONTEXT BELOW` split marker, and `{{CURRENT_DATETIME_IST}}` / `{{CHANNEL}}` appear at lines 20–21 (above `{{OVERRIDES}}` and `{{CORE_KNOWLEDGE}}`).

## Phase 2: SOP PDF ingestion, redaction, and vector index

### Text cleaning and redaction (`backend/app/sop_text.py`)
- Multi-page PDF text is joined internally with `\f` during cleaning and redaction so repeated headers/footers and per-chunk `page_start` stay exact, then `\f` is stripped before writing `data/extracted/<sop_id>.txt`, `data/chunks/chunks.jsonl`, and ChromaDB documents.
- `redact()` drops entire lines matching case-insensitive `Account No`, `IFSC`, `Passcode`, `Password`, `SSID`, `GSTIN`, or `UPI ID` first, then replaces email addresses with `[email removed]` and Indian mobile numbers (`+91` optional, 10 digits starting `6–9`) with `[phone removed]`.

### Chunking parameters (`backend/app/sop_text.py`)
- `target_words = 350`, `max_words = 450`, `overlap_words = 50`.
- Sections are detected on numbered headings (`N Title`, `N.N Title`, `N.N.N Title` without a trailing period after the number). Consecutive small sections under `250` words are merged when their combined length stays `<= 350` words; sections larger than `max_words` split at line boundaries with `~50` words of trailing overlap while enforcing `<= 450` words per chunk.

### Embeddings & Vector Store (`backend/app/embeddings.py`, `backend/scripts/ingest.py`)
- Embedding model: `paraphrase-multilingual-MiniLM-L12-v2` (lazy singleton, L2-normalized vectors via `normalize_embeddings=True`) to support English, Tamil, and Hindi queries.
- Vector database: persistent ChromaDB at `data/vectorstore/`, collection `bw_sops`, configured with `{"hnsw:space": "cosine"}` (cosine distance). Each run deletes and recreates `bw_sops` for idempotent re-indexing.

## Phase 3: SOP retrieval (`backend/app/retriever.py`)

### `MAX_DISTANCE` tuning (`backend/app/config.py`)
- Chosen `MAX_DISTANCE = 0.58` (tuned from initial `0.60`).
- Rationale from `backend/scripts/try_retrieval.py`:
  - All 8 clearly relevant English queries matched their target SOPs at cosine distance `<= 0.5651` (e.g., `0.3045` for `Food and Meals`, `0.3737` for `Meeting Rooms`, `0.3964` for `Hot Desking`, `0.4643`/`0.5283` for `Reception Front Desk`/`Courier and Parcels`, `0.4782` for `Printing and Scanning`, `0.5007`–`0.5049` for `Collections`/`Dedicated Desk`/`Deposits and Refunds`, `0.5454` for `Parking`, `0.5651` for `Lost and Found`).
  - Off-topic `"is there a gym"` has closest distance `0.6674`, so `0.58` cleanly returns 0 results.
  - Lowering from `0.60` to `0.58` also filters out the weak `0.5949` `Reception Front Desk` hit on `"what happens if I don't turn up for my hot desk"`.

### Prompt sanitization in `format_for_prompt`
- Beyond omitting `sop_id`, file names, and distances from `<sop>` attributes, `format_for_prompt()` also strips embedded `BW-SOP-...` and `SOP-NNN` codes from chunk text so internal document IDs never appear in prompt context.

## Phase 4: Claude call and FastAPI backend

### Embeddings offline-first loading (`backend/app/embeddings.py`)
- `get_model()` attempts `SentenceTransformer(..., local_files_only=True)` first so cached models load immediately without network requests, falling back to Hub download only if not cached.

### LLM retries and fallback (`backend/app/llm.py`)
- The Anthropic SDK client is configured with `timeout=30.0` and `max_retries=0` so explicit retry timing (`1 s`, then `3 s` for up to 2 retries on 429/5xx/timeouts) is controlled in one place.
- On a parse failure, one repair call appends the invalid reply plus the section 5 reminder; double parse failure or exhausted retries returns `FALLBACK_REPLY` (`handoff=True`, `action="open_contact"`, `answered_from="none"`).

### Rate limiting & admin access (`backend/app/main.py`)
- In-memory sliding-window `RateLimiter` enforces `20/min` per client IP and `60/hour` per `session_id` on `POST /api/chat` after Pydantic schema validation (so invalid requests return `422` without calling the model or consuming quota).
- `POST /api/admin/reload` checks `request.client.host in ("127.0.0.1", "::1")`.

### System prompt split marker (`backend/app/prompts/system_prompt.md`)
- Per user approval, added `<!-- PER-TURN CONTEXT BELOW (do not edit this line) -->` after `</core_knowledge>` and moved `Current date and time: {{CURRENT_DATETIME_IST}}` and `Channel: {{CHANNEL}}` below that marker so the static section is prompt-cacheable and identical across turns.
- In `anthropic==2.17.0`, `Messages.create()` does not accept a `temperature` keyword argument (raises `TypeError`), so `temperature` is omitted from `client.messages.create()`.
- `thinking={"type": "between_tools"}` is passed to `client.messages.create()` (with automatic retry without `thinking` if another model rejects it via `BadRequestError`). Without this, `claude-sonnet-5-5` spends ~300–400 of the `MAX_OUTPUT_TOKENS=600` budget on hidden thinking tokens and can truncate longer multilingual JSON replies.

## Phase 5: Tap-to-talk widget (`widget/bw-assistant.js`, `widget/bw-assistant.css`)

### Isolation & compatibility
- All DOM nodes sit inside `#bwa-root` with `bwa-` prefixed classes, explicit font/sizing/line-height/box-sizing reset, and an IIFE exposing only `window.BWAssistant = { open, close, reset }`.
- Written in plain ES2018 (no optional chaining `?.`, nullish coalescing `??`, or `replaceAll`), injecting `bw-assistant.css` relative to the `<script>` URL.

### Brand defaults & contrast
- When `brand.json` contains placeholder values like `#REPLACE_ME`, the widget falls back to accessible defaults (`#1d4ed8` primary, `#0f766e` accent, `#ffffff` background) and computes WCAG relative luminance so text on primary/accent surfaces always maintains at least `4.5:1` contrast.
- Action buttons are suppressed whenever the resolved URL or email is empty or contains `REPLACE`.

## Phase 6: Demo page (`widget/demo/index.html`, `widget/demo/demo.css`)
- Kept all styling and scripts local with zero external font/CDN requests; only `/api/config` and `/widget/bw-assistant.js` are requested.
- Applied `/api/config` CSS variables (`--demo-primary`, `--demo-accent`, `--demo-bg`, `--demo-font`) only when valid and not containing `REPLACE`, falling back to neutral slate/teal defaults (`#1e293b` / `#0f766e` / `#f8fafc`).

## Phase 7: Evaluation, hygiene, and handover

### Evaluation script (`backend/scripts/run_eval.py`)
- Defaults: `--api http://localhost:8000`, `--delay 1.5` seconds between calls, with automatic 15 s retry backoff if the server returns HTTP `429`.
- `LEAK` detection checks case-insensitively for `[ATZ]`, `[Confirm]`, `\bSOPs?\b`, `BW-SOP`, `system prompt`, `core_knowledge`, and `<sop`.
- `UNKNOWN_PRICE` normalizes `₹` numeric strings (stripping commas) against all `₹` amounts present in `bw_knowledge_base.md` and `overrides.md`.
- Optional `--log-file` parses server stdout JSON lines to report exact `cache_read_input_tokens` share (95.6% across the 87-question run; avg latency `2492.0 ms`, p95 `3213.8 ms`, 0 auto-flags).

### Summary of pinned choices & thresholds
- **Python / Runtime:** Python `3.12.10` in `backend/.venv`; packages pinned in `backend/requirements.txt` (`fastapi==0.165.1`, `uvicorn[standard]==0.55.0`, `anthropic==2.17.0`, `pydantic==2.14.4`, `pydantic-settings==2.16.4`, `chromadb==1.5.9`, `sentence-transformers==6.3.0`, `pdfplumber==0.11.11`, `pytest==9.2.0`, `httpx==0.29.0`).
- **Retrieval:** `paraphrase-multilingual-MiniLM-L12-v2` (cosine distance, `MAX_DISTANCE=0.58`, `SOP_CHUNKS_PER_QUESTION=4`, max 2 chunks per SOP).
- **Rate Limits & Sessions:** `20/min` per IP, `60/hour` per `session_id`; session store holds last `6` exchanges (`12` messages), `30` min idle TTL, `1,000` max sessions.

### Post-Phase 7 cleanup (demo removal)
- Removed `widget/demo/` (`index.html`, `demo.css`) and `demo_label` from `knowledge/brand/brand.json`, `GET /api/config`, `widget/bw-assistant.js`, and `widget/bw-assistant.css`; added a clean minimal host page at `widget/index.html` served directly at `GET /` with no demo banner or dummy data.
