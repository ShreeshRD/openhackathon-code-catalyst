# agents/AGENTS.md

## Purpose

Data-pipeline agents for the Emerging Tech Radar: fetch news and research, synthesize and tag items, fetch stock prices, and score company signals. All output persists to SQLite via `data_store.py`; the dashboard only reads the result.

## Ownership

- `research_agent.py` — `fetch_news(query)` (NewsAPI) and `fetch_arxiv(query)` (public arXiv API)
- `synthesis_agent.py` — `synthesize(raw_items, sub_area_id, company_map, db_path)` (dedupe, tag, persist)
- `stock_fetcher.py` — `fetch_stock_price(ticker)` (yfinance)
- `analysis_agent.py` — `score_company(company_id, news_items, stock_snapshot)` (rule-based signal scoring)
- `__init__.py` — package marker; keep empty

## Local Contracts

- All fetched items use the root item shape: `{"headline", "summary", "source_url", "source_name", "fetched_at", "is_mock"}` (root contract: never fabricate real-looking data).
- `fetch_news(query)` returns clearly-labeled mock placeholders when `NEWSAPI_KEY` is missing or the API fails/rate-limits. `fetch_arxiv(query)` returns `[]` on failure.
- `synthesize(...)` dedupes by headline similarity (`SequenceMatcher` ratio >= 0.75), tags `company_id` when a tracked company name or ticker appears in headline/summary (else `None`), then persists each kept item to `news_items` via `data_store.insert_news_item`.
- `fetch_stock_price(ticker)` returns `{"ticker", "price", "fetched_at", "source_name": "yfinance", "is_mock"}`; on failure `price=None, is_mock=True`.
- `score_company(...)` returns the root signal shape. V1 heuristics: `attention_score = 20 + 10 per news item` (cap 100); `momentum` is `elevated` at >= 4 items, `stable` at 1-3, `declining` at 0 (with attention reduced by 20); risk keywords are scanned across combined item text. Output must never contain buy/sell/suggested language.

## Work Guidance

- One agent = one file; keep files small.
- Follow the task order in `BUILD_PLAN.md` for pipeline work and verify each task before moving on.
- If a live API keeps failing after 2-3 real attempts, stop and report what was tried rather than guessing further.

## Verification

- `verify_tasks.py` covers Tasks 3-8 for this package (stock fetch, news, arXiv, synthesis, scoring, orchestrator) using mocked fetchers and temp DBs.
- Run: `.venv/bin/python verify_tasks.py`

## Child DOX Index

- No child AGENTS.md files; this package is a flat set of modules.
