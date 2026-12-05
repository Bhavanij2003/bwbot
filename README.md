# BW Assistant: tap-to-talk bot for Binary Works

This folder holds everything the bot needs. **Step 1 (this package)** gives you all the files you fill in by hand, plus the bot's instructions (system prompt). **Step 2** adds the code (backend, PDF ingest, widget, demo page) into the empty `backend/scripts`, `backend/app` and `widget` folders.

---

## What is already done for you

| File | Status | What it is |
| --- | --- | --- |
| `knowledge/core/bw_knowledge_base.md` | Ready | The full BW knowledge base, exported from the Doc. Always loaded into the bot. |
| `backend/app/prompts/system_prompt.md` | Ready | The bot's rules, reply style, hand-off and output format. |
| `knowledge/overrides.md` | Fill in | 25 questions for ops; confirmed answers override everything. |
| `knowledge/sop_index.csv` | Done | All 71 SOPs listed with audience, Doc ID, version, date and notes. |
| `knowledge/sop_index_EXAMPLE.csv` | Reference | Filled example rows. Don't copy them into the real file. |
| `knowledge/brand/brand.json` | Fill in | Colours, website links, greeting, button text. |
| `.env.example` | Copy to `.env` | Your API key and settings. |
| `tests/questions.csv` | Ready, add more | 87 test questions with expected answers and "must not" checks. |
| `knowledge/sops/` | Done | 71 SOPs renamed and sorted: 12 customer, 21 background, 38 internal. |
| `docs/SOP_REVIEW_NOTES.md` | Read first | Why each SOP went where, and issues found in the SOPs. |
| `docs/SOP_SORTING_GUIDE.md` | Reference | Rules for sorting new SOPs later. |

---

## Your checklist (do these in order)

### 1. Check the SOP sorting (done for you; 15-minute review)
All 71 SOPs are already renamed, sorted and indexed. Read `docs/SOP_REVIEW_NOTES.md`, and move any file you disagree with (then change its `audience` in `sop_index.csv`).

For SOPs you add later:
1. Read `docs/SOP_SORTING_GUIDE.md`.
2. Rename each PDF: `SOP-001_Short_Title.pdf`.
3. Put each PDF in ONE folder:
   - `knowledge/sops/customer/` customers may hear this content
   - `knowledge/sops/background/` the bot may summarise "what happens next"
   - `knowledge/sops/internal/` staff only, never read by the bot (if unsure, put it here)
4. Remove staff phone numbers, passwords and bank details from customer and background PDFs.

### 2. `knowledge/sop_index.csv` (done; keep it updated)
- One row per PDF, all 71, including internal ones.
- `audience` must be `customer`, `background` or `internal`, and must match the folder.
- `last_updated` as YYYY-MM-DD.
- Open in Excel or Google Sheets, then save as **CSV UTF-8**.

### 3. Get answers from ops for `knowledge/overrides.md`
- Each item has a question for ops. Fill "Confirmed answer", "Confirmed by", "Date".
- Leave the answer empty if not confirmed. The bot will use the knowledge base with a soft caveat.
- Most important before any public demo: **#1 phone number, #3 cancellation window, #4 deposit, #16 invoice payment method**.

### 4. Brand (15 minutes)
- Put the logo in `knowledge/brand/` (`logo.svg` or `logo.png`).
- In `brand.json`, replace every `REPLACE_ME` colour and every `REPLACE_WITH_SITE` with the real website address (for example `https://b-w.ai`).

### 5. API key (5 minutes)
- Copy `.env.example` to `.env` (same folder).
- Paste your Anthropic API key after `ANTHROPIC_API_KEY=` (get one at console.anthropic.com → API Keys).
- Never share or upload the `.env` file.

### 6. Test questions (ongoing)
- Add real questions from reception, sales and WhatsApp to `tests/questions.csv`.
- After Step 2, an evaluation script fills `bot_answer`; a reviewer marks `pass_fail`.

---

## Rules for editing the knowledge

- **Wrong fact in the knowledge base?** Don't edit the code. Add the correct answer to `overrides.md`, or update the Doc and export it again over `knowledge/core/bw_knowledge_base.md`.
- **SOP changed?** Replace the PDF (same file name), update `version` and `last_updated` in the CSV, then rerun the ingest script (Step 2).
- **Bot behaving wrongly** (too long, wrong tone, wrong hand-off)? Edit `backend/app/prompts/system_prompt.md`, sections 3 to 6. Keep the `{{PLACEHOLDERS}}` and `<tags>`.

## Order of authority the bot follows

1. `knowledge/overrides.md` (confirmed answers)
2. `knowledge/core/bw_knowledge_base.md`
3. SOP PDFs in `customer/` and `background/` (retrieved per question)
4. Live website data (events, tour slots, jobs), when connected

---

## Folder map

```
bw-assistant/
├── README.md                         this file
├── .env.example                      copy to .env, add API key
├── .gitignore
├── docs/
│   └── SOP_SORTING_GUIDE.md          how to sort the 71 SOPs
├── knowledge/                        EVERYTHING YOU ADD BY HAND
│   ├── core/bw_knowledge_base.md     ready (from the Doc)
│   ├── sops/customer/                your customer-facing SOP PDFs
│   ├── sops/background/              your behind-the-scenes SOP PDFs
│   ├── sops/internal/                staff-only SOP PDFs (never read)
│   ├── sop_index.csv                 one row per SOP
│   ├── sop_index_EXAMPLE.csv         reference only
│   ├── overrides.md                  confirmed answers from ops
│   └── brand/brand.json + logo       look and links
├── data/                             generated by the ingest script (don't edit)
├── backend/
│   ├── app/prompts/system_prompt.md  the bot's instructions (ready)
│   ├── app/                          API code
│   └── scripts/                      PDF ingest + evaluation
├── widget/                           tap-to-talk widget
└── tests/questions.csv               87 test questions
```

---

## Run it

### Prerequisites
- Python **3.11+** (tested with Python `3.12.10`)
- An Anthropic API key in `.env` at the project root (`ANTHROPIC_API_KEY=...`)

### 1. Create the virtual environment and install dependencies

**Windows (PowerShell):**
```powershell
python -m venv backend\.venv
backend\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
```

**macOS / Linux:**
```bash
python3 -m venv backend/.venv
backend/.venv/bin/pip install -r backend/requirements.txt
```

### 2. Build (or rebuild) the SOP search index
Run this from the project root before starting the server for the first time, and **rerun it whenever you add, replace, or remove a PDF in `knowledge/sops/` or update `knowledge/sop_index.csv`**:

**Windows (PowerShell):**
```powershell
backend\.venv\Scripts\python.exe backend\scripts\ingest.py
```

**macOS / Linux:**
```bash
backend/.venv/bin/python backend/scripts/ingest.py
```

### 3. Start the server

**Windows (PowerShell):**
```powershell
cd backend
.\.venv\Scripts\uvicorn.exe app.main:app --port 8000
```

**macOS / Linux:**
```bash
cd backend
.venv/bin/uvicorn app.main:app --port 8000
```

### 4. Open BW Assistant in the browser
Open [http://localhost:8000/](http://localhost:8000/) in your browser (or check health at [http://localhost:8000/api/health](http://localhost:8000/api/health)).

### 5. Reload knowledge without restarting
After editing `knowledge/overrides.md`, `knowledge/core/bw_knowledge_base.md`, or `knowledge/brand/brand.json`, reload the running server from localhost:
```bash
curl -X POST http://localhost:8000/api/admin/reload
```

### 6. Run tests and evaluation

**Unit tests** (from `backend/`):
```powershell
# Windows
cd backend; .\.venv\Scripts\pytest.exe -q
```
```bash
# macOS / Linux
cd backend && .venv/bin/pytest -q
```

**87-question evaluation** (from the project root, with the server running on port 8000):
```powershell
# Windows
backend\.venv\Scripts\python.exe backend\scripts\run_eval.py
```
```bash
# macOS / Linux
backend/.venv/bin/python backend/scripts/run_eval.py
```
Results are saved to `tests/results/eval_<YYYYMMDD_HHMM>.csv` for human review (`pass_fail` and `reviewer_notes`).

### 7. Embed on any website
Add this single `<script>` tag to any page (replacing `https://YOUR-HOST` with your deployed backend URL):
```html
<script src="https://YOUR-HOST/widget/bw-assistant.js" data-api="https://YOUR-HOST" defer></script>
```
Then add every website origin that will host the widget (comma-separated, no trailing slashes) to `ALLOWED_ORIGINS` in `.env`, for example:
```env
ALLOWED_ORIGINS=http://localhost:8000,https://b-w.ai,https://www.b-w.ai
```

### Troubleshooting
- **Microphone button hidden or not working:** Browser speech recognition (`SpeechRecognition`) is supported in **Chrome** and **Edge** (hidden automatically in Firefox, where typing works). Voice input also requires microphone permission and either `https://` or `http://localhost` (not plain `http://` on a remote host).
- **`Run backend/scripts/ingest.py first` warning in logs:** The ChromaDB vector store at `data/vectorstore/` is missing or empty. Run the ingest command in step 2 from the project root.
- **HTTP `429` ("Too many messages. Please wait a minute and try again."):** Rate limiting allows up to `20` requests per minute per IP and `60` requests per hour per `session_id`. Wait briefly before sending again, or increase `--delay` when running `run_eval.py`.
- **Model errors from Anthropic API:** Verify `CLAUDE_MODEL` and `ANTHROPIC_API_KEY` in `.env` at the project root.
