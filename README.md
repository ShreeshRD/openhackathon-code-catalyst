# 📡 Emerging Tech Radar Dashboard

A Python tool that watches **emerging technology** news, research, and stock data, synthesizes them into per-company **momentum signals**, and visualizes them in a live Streamlit dashboard. Data persists in SQLite.

Three sub-areas are tracked, each with real companies:

| Sub-area | Companies |
| --- | --- |
| AI Agents | Microsoft (MSFT), Alphabet (GOOGL) |
| Quantum Computing | IBM, IonQ (IONQ), Rigetti (RGTI) |
| Synthetic Biology | Twist Bioscience (TWST), Ginkgo Bioworks (DNA), Illumina (ILMN) |

> ⚠️ **Informational signals only, not investment advice.**

## Features

- **Data pipeline** (`main.py` → `orchestrator.py`) that fetches news + research for each sub-area, fetches stock prices per company, and scores a signal per company.
- **Three data sources**: NewsAPI (news), arXiv (research papers), yfinance (stock prices).
- **SQLite persistence** (`radar.db`) — the pipeline is idempotent and safe to re-run; transient rows are cleared and re-seeded on each run.
- **Streamlit dashboard** that reads *only* from the database (no live API calls in the UI), with an optional "re-run pipeline" button.
- **Honest failure handling** — when a live API fails or rate-limits, the pipeline stores clearly-labeled placeholder content (`is_mock=True`) instead of fabricating data.

## How it works

```mermaid
flowchart LR
    subgraph Pipeline
        A[main.py] --> B[orchestrator.run_pipeline]
        B --> C[research_agent: NewsAPI + arXiv]
        B --> D[stock_fetcher: yfinance]
        C --> E[synthesis_agent: dedupe + tag + persist]
        E --> F[analysis_agent: signal scoring]
        D --> F
        F --> G[(SQLite radar.db)]
    end
    G --> H[dashboard.py: Streamlit]
```

### Signal model

Every company receives a signal with this shape:

```json
{
  "company_id": "MSFT",
  "momentum": "elevated",
  "attention_score": 55,
  "risk_indicators": ["Mention of regulation"],
  "explanation": "Analysis based on 3 recent developments...",
  "source_url": "https://...",
  "generated_at": "2026-08-02T12:00:00"
}
```

- `momentum` — one of `elevated` / `stable` / `declining` (a heuristic, not a buy/sell suggestion)
- `attention_score` — 0–100 based on recent news volume
- `risk_indicators` — short strings flagged from keywords in recent news

Raw news/research items from every source share one shape:

```json
{"headline": "...", "summary": "...", "source_url": "...", "source_name": "...", "fetched_at": "...", "is_mock": false}
```

## Project structure

```
hackathon/
├── AGENTS.md                  # DOX hierarchy root (project contracts)
├── BUILD_PLAN.md              # Original build tasks
├── config.py                  # Sub-areas, companies, env config
├── data_store.py              # SQLite schema + insert/read helpers
├── orchestrator.py            # run_pipeline() — full ingestion + scoring
├── main.py                    # Entry point: init_db() → run_pipeline()
├── dashboard.py               # Streamlit dashboard (reads SQLite only)
├── verify_tasks.py            # Task-by-task verification suite
├── requirements.txt
└── agents/
    ├── research_agent.py      # fetch_news() (NewsAPI), fetch_arxiv()
    ├── synthesis_agent.py     # Dedupe + company tagging + persist
    ├── stock_fetcher.py       # fetch_stock_price() (yfinance)
    └── analysis_agent.py      # score_company() — rule-based signals
```

## Requirements

- Python 3.9+ (developed against 3.14)
- Optional: a [NewsAPI](https://newsapi.org/) API key for live news (no key is needed for arXiv or stock prices)

## Setup

```sh
cd hackathon
python -m venv .venv
.venv/bin/pip install -r requirements.txt

# Optional: enable live news fetching
cp .env.example .env   # or create .env by hand
# edit .env → NEWSAPI_KEY=your_key_here
```

The pipeline works without a key: news falls back to clearly-labeled mock items, while arXiv and stock data still fetch live.

## Usage

**Run the data pipeline** (fetches everything, scores signals, writes to `radar.db`):

```sh
.venv/bin/python main.py
```

**Launch the dashboard**:

```sh
.venv/bin/streamlit run dashboard.py
```

From the sidebar you can filter sub-areas and click **Re-run pipeline** to refresh the data.

**Run the verification suite** (Tasks 1–10 from `BUILD_PLAN.md`, using mocked fetchers and temp DBs — no network needed):

```sh
.venv/bin/python verify_tasks.py
```

## Configuration

| Environment variable | Required | Purpose |
| --- | --- | --- |
| `NEWSAPI_KEY` | No | NewsAPI key for live news headlines. Without it, `fetch_news` returns mock placeholders. |

Values are read from the environment via `python-dotenv` (`.env` file in the project root).

## Disclaimer

Signals shown are heuristic scores of momentum, attention, and risk indicators derived from public data. They are informational only and are **not investment advice**. Mock data is always visibly flagged in the dashboard.
