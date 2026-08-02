# AI Insurance Policy Decision System — Frontend

Premium Streamlit frontend, now wired to your real backend
(`RetrieverAgent → AnswerAgent → FactCheckerAgent → HallucinationAgent →
CauseAnalyzerAgent → Logger`, matching your `test_agents.py` exactly).

## Required folder layout

`frontend/` must sit **next to** your `backend/` folder (not inside it):

```
project_root/
    backend/       <- your existing project, untouched
        src/
        database/
        logs/
        reports/
        data/
        config.py
        .env
    frontend/      <- this app
        app.py
        pages/
        components/
        styles/
```

This is exactly how `backend-1.zip` and this frontend extract, as long as
you unzip both into the same parent folder.

## Run it

```bash
cd frontend
pip install -r requirements.txt -r ../backend/requirements.txt
streamlit run app.py
```

Your `backend/.env` (with `GOOGLE_API_KEY`) is picked up automatically —
`backend_interface.py` changes the working directory to `backend/` before
touching any backend module, so all of your relative paths
(`"database"`, `"logs/interactions.csv"`, `"reports/..."`) resolve exactly
as they do when you run `test_agents.py` directly.

## How it's wired

`components/backend_interface.py` is the only file that imports the
backend. `MOCK_MODE = False` at the top means every page now calls your
real agents:

- **Ask AI** runs the full 5-agent chain per question, logs it via your
  `Logger`, and displays the result using your actual status vocabulary
  (`HIGH/MEDIUM/LOW`, `SUPPORTED/PARTIALLY SUPPORTED/NOT SUPPORTED`,
  `GROUNDED/PARTIALLY GROUNDED/HALLUCINATED/INFORMATION NOT FOUND`).
- **Analytics** reads `backend/logs/interactions.csv` for KPIs and
  `backend/reports/*.png` for the evaluation charts your `Evaluation`
  class generates.
- **Logs** reads `backend/logs/interactions.csv` directly, with the exact
  columns your `Logger` writes (`Timestamp, Question, Answer, Retrieval
  Score, Retrieval Status, Verification, Hallucination Status, Grounding
  Score, Confidence, Cause, Hallucination Explanation, Response Time
  (sec), Sources`).
- **Sidebar upload / Rebuild Database** saves uploaded PDFs into
  `backend/data/`, then calls your `PDFLoader → TextSplitter →
  EmbeddingModel → VectorStore` chain, exactly as `build_database.py`
  does, and refreshes the cached agents afterward.

Agents, the embedding model, and the Chroma connection are created once
per server process (`st.cache_resource`) instead of per question — your
`RetrieverAgent.__init__` loads a HuggingFace embedding model and opens
Chroma, which is too slow to redo on every message.

If you ever want to go back to demo data (e.g. no `GOOGLE_API_KEY`
available, or the `backend/` folder isn't present), set `MOCK_MODE = True`
at the top of `backend_interface.py` — every page keeps working, since
mock mode returns data in the same schema and vocabulary.

## Notes

- The vector store rebuild replaces the Chroma collection the same way
  your `VectorStore.create()` always has — that behavior comes from your
  backend and wasn't changed here.
- If `backend/database/` doesn't exist yet, run your own
  `python build_database.py` once first (from inside `backend/`) so the
  Retriever Agent has something to load.
