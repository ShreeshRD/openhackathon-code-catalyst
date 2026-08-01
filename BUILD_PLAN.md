# BUILD_PLAN.md

You are building **Emerging Tech Radar Dashboard** — a Python tool that uses agents to fetch live news/research + stock data for 3 emerging-tech sub-areas, synthesizes it, scores a **signal** (momentum/attention/risk — NOT a buy/sell recommendation) per company, and displays it on a live Streamlit dashboard. Data persists in SQLite.

**Hard rules for every task below:**
- Never use buy/sell/suggested/risky-as-a-verdict language anywhere in code, strings, or UI. Use: `momentum` (elevated/stable/declining), `attention_score` (0-100), `risk_indicators` (list of short strings). Every signal needs a `source_url` and a short `explanation`.
- If a live API call fails or is rate-limited: do not fabricate data. Write the row with `is_mock=True` and clearly-labeled placeholder content, OR skip and log the failure — never invent a plausible-looking real result.
- After completing each task, **print the standardized JSON output** shown in that task (or as close as reasonably possible) so it can be verified before moving to the next task. Do not proceed to the next task until this output has been shown.
- Keep files small. One task = one file or one function, not more.
- If a task is ambiguous, the API keeps failing after 2-3 real attempts, or the right approach isn't clear — **stop and report back** with what was tried and what's blocking, rather than guessing further.

Do the tasks **in this exact order**. Data pipeline first, dashboard last.

---

### Task 1 — Project skeleton + config
Create `config.py` with: a list of 3 sub-areas (name + description, pick 3 genuinely distinct emerging-tech areas, e.g. "AI agents", "quantum computing", "synthetic biology" — or better ones if you have a preference), a `COMPANIES` dict mapping each sub-area to 2-3 real company names + stock tickers, and placeholders for API keys read from environment variables (`NEWSAPI_KEY`, etc). Create empty `agents/` folder with `__init__.py`.
**Verify:** running `python -c "import config; print(config.SUB_AREAS, config.COMPANIES)"` prints real-looking data, no errors.

### Task 2 — SQLite schema
Create `data_store.py` with functions `init_db()`, and insert/read helpers for 4 tables: `sub_areas`, `companies`, `news_items`, `stock_snapshots`, `signals`. Use the schema in ARCHITECTURE.md (ask architect if this wasn't provided — otherwise use sensible columns: id, sub_area_id, company_id, headline/price/etc, source_url, fetched_at, is_mock).
**Verify:** run `init_db()`, then insert one dummy row per table, then read it back. Print each row as JSON.

### Task 3 — Stock price fetch (yfinance, no key needed)
Write a function `fetch_stock_price(ticker: str) -> dict` in a new `agents/stock_fetcher.py` using `yfinance`. Returns `{"ticker", "price", "fetched_at", "source_name": "yfinance", "is_mock": False}`. If it fails, return the same shape with `"is_mock": True, "price": None`.
**Verify:** call it for one real ticker (e.g. "NVDA"), print the JSON result.

### Task 4 — News fetch (NewsAPI free tier + fallback)
Write `fetch_news(query: str) -> list[dict]` in `agents/research_agent.py` using NewsAPI (`NEWSAPI_KEY` env var). Each item: `{"headline", "summary", "source_url", "source_name", "fetched_at", "is_mock"}`. On failure/rate-limit, return a list of 1-2 clearly-labeled mock items instead of crashing.
**Verify:** call for one query, print the standardized JSON contract:
```json
{"stage": "research_agent", "sub_area": "...", "status": "ok|partial|failed", "items_returned": N, "sources_used": [...], "sources_failed": [...], "sample": [...]}
```

### Task 5 — arXiv research fetch (no key needed)
Add `fetch_arxiv(query: str) -> list[dict]` to `agents/research_agent.py` using the public arXiv API. Same item shape as Task 4, `source_name: "arxiv"`.
**Verify:** call for one query, print same JSON contract shape as Task 4.

### Task 6 — Synthesis agent
Create `agents/synthesis_agent.py` with `synthesize(raw_items: list[dict], sub_area_id, company_map: dict) -> list[dict]`. Dedupes by headline similarity (simple string match is fine), tags each item with a `company_id` if the headline/summary mentions a tracked company name, otherwise `company_id: None`. Writes results into `news_items` table via `data_store.py`.
**Verify:** feed it 4-5 fake raw items (2 near-duplicates), print how many were deduped and the final list as JSON.

### Task 7 — Analysis agent (signal scoring)
Create `agents/analysis_agent.py` with `score_company(company_id, news_items: list, stock_snapshot: dict) -> dict`. Returns:
```json
{"company_id": ..., "momentum": "elevated|stable|declining", "attention_score": 0-100, "risk_indicators": ["..."], "explanation": "1-2 sentences", "source_url": "...", "generated_at": "..."}
```
Simple heuristic is fine for V1 (e.g. more recent news items + certain keywords = elevated momentum) — this does NOT need to call an LLM if time is short; a rule-based scorer is acceptable and often more reliable for the demo.
**Verify:** run against 2-3 fake news items + a fake stock snapshot, print the resulting signal JSON. Confirm no buy/sell language appears anywhere in the explanation.

### Task 8 — Orchestrator
Create `orchestrator.py` with `run_pipeline()` that: for each of the 3 sub-areas → fetch news (Task 4) + arxiv (Task 5) → synthesize (Task 6) → for each company fetch stock (Task 3) → score (Task 7) → write everything to DB. Print the standardized JSON summary after each stage.
**Verify:** run `python orchestrator.py`, confirm it completes for all 3 sub-areas without crashing, and DB has rows in all 4 tables (query and print counts).

### Task 9 — main.py entry point
Create `main.py` that calls `data_store.init_db()` then `orchestrator.run_pipeline()`.
**Verify:** fresh DB file deleted, run `python main.py`, confirm DB is recreated and populated end to end.

### Task 10 — Dashboard (Streamlit)
Create `dashboard.py`. Three sections, reading from SQLite (no live API calls in the dashboard itself — it only reads what the pipeline already wrote):
1. **Important News/Research** — latest news_items per sub-area, with source link + mock-data flag if applicable
2. **Company Signals** — table/cards per company: momentum, attention_score, risk_indicators, explanation, source_url
3. **Disclaimer banner** (always visible): "Informational signals only, not investment advice."
Max 2 interactive elements for V1 (e.g. a sub-area filter dropdown + a "re-run pipeline" button that calls `orchestrator.run_pipeline()`). Everything else can be static once rendered.
**Verify:** run `streamlit run dashboard.py`, confirm all 3 sub-areas render with real data from the DB (or visibly-flagged mock data), disclaimer is visible, no crash.

---

## If you finish early / time remains
- Add a "GitHub trending repos" source to research_agent.py (same item shape, `source_name: "github"`)
- Improve dashboard visual polish (this may be handed to a frontier model separately — check with architect first)
- Add a stub "Analyze a company" input box that just shows "coming soon" (do not build real deep-research — explicitly out of scope, see PRODUCT_BRIEF.md)
