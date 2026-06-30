<div align="center">

<img src="img/dashboard_preview.png" alt="2026 Emerging Tech Radar Dashboard" width="100%">

# 📡 2026 Emerging Tech Radar

### Agentic Intelligence for Strategic Technology Decision-Making

[![Python](https://img.shields.io/badge/Python-3.12+-3776AB?style=flat&logo=python&logoColor=white)](https://python.org)
[![NVIDIA NIM](https://img.shields.io/badge/NVIDIA-NIM-76B900?style=flat&logo=nvidia&logoColor=white)](https://build.nvidia.com)
[![NeMo Agent Toolkit](https://img.shields.io/badge/NVIDIA-NeMo%20Agent%20Toolkit-76B900?style=flat&logo=nvidia&logoColor=white)](https://github.com/NVIDIA/NeMo-Agent-Toolkit)
[![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=flat&logo=streamlit&logoColor=white)](https://streamlit.io)
[![License](https://img.shields.io/badge/License-Apache%202.0-blue?style=flat)](LICENSE)

**India Agentic AI Open Hackathon — Track A: Agentic Workflows**

> ⚠️ **This is an ideation & prototype submission.** The system demonstrates a working multi-agent pipeline capable of autonomously building an investment-grade technology radar. Core agents, tools, and dashboard are functional; production hardening (NemoClaw sandboxing, full NIM fine-tuning) is on the roadmap.

</div>

---

## 🧠 What Is This?

Manually tracking 15–20 emerging technology sub-areas across arXiv, GitHub, analyst reports, and benchmarks takes **20–40+ hours** of focused research. Results go stale within weeks, and human fatigue leads to gaps and biases.

**The 2026 Emerging Tech Radar** replaces that workflow with a coordinated swarm of **3 AI agents** powered by **NVIDIA NIM** inference — tireless, parallel, and consistent. The system produces a polished `.xlsx` workbook and an interactive Streamlit dashboard that function as a real decision-making tool for technology leaders.

---

## 🏗️ Architecture

<img src="img/architecture.png" alt="Multi-Agent Architecture Diagram" width="100%">

The pipeline is orchestrated by the **NVIDIA NeMo Agent Toolkit (NAT)** and uses three specialized agents:

### Agent 1 — Research & Extraction 📡
Runs three data sources **in parallel** using `ThreadPoolExecutor`:

| Source | Tool | What It Fetches |
|:---|:---|:---|
| **arXiv API** | `tools/arxiv_tool.py` | Recent AI/ML papers (2025–2026) on agentic AI, multimodal, safety, edge AI |
| **GitHub REST API** | `tools/github_tool.py` | Stars, forks, recent activity for 12 curated framework searches |
| **Web Search** | `tools/search_tool.py` | Market size forecasts, analyst reports, benchmark news (DuckDuckGo or Tavily) |

**Output:** Raw JSON with 50–100+ items, each tagged with source, URL, date, excerpt, and category.

### Agent 2 — Synthesis & Scoring 🧠
Calls **NVIDIA NIM** (`meta/llama-3.1-70b-instruct`) for each of 15 technology sub-areas and produces a structured, scored radar entry:

```json
{
  "sub_area": "Agentic AI Orchestration",
  "category": "Agentic AI",
  "maturity": "Scaling",
  "key_players": ["LangGraph", "CrewAI", "NVIDIA NAT"],
  "hype_score": 7,
  "hype_justification": "High media buzz, growing pilots, limited production deployments",
  "barriers": ["Hallucination in long-horizon tasks", "Token cost at scale"],
  "opportunity_size": "$47B by 2030",
  "signal": "METR task horizon doubling every ~4 months (2026)"
}
```

**Output:** 15–20 validated `RadarEntry` objects enforced by **Pydantic v2**.

### Agent 3 — Dashboard Builder 📊
Generates the final polished deliverables:
- A **4-sheet Excel workbook** (`emerging_tech_radar_2026.xlsx`)
- Prepares structured data for the **Streamlit interactive dashboard**

---

## 📊 Output Previews

### Excel Workbook (4 Sheets)

<img src="img/excel_preview.png" alt="Excel Workbook Preview" width="100%">

| Sheet | Contents |
|:---|:---|
| **Executive Dashboard** | KPI cards, maturity distribution chart, hype score distribution, top opportunities table |
| **Main Radar** | Full 15–20 entry table with conditional formatting — maturity badges, hype score heat coloring |
| **Trends & Signals** | Category-level aggregates, average hype scores, maturity mix |
| **Sources & Raw Data** | 50–100+ citations with URLs, dates, excerpts — fully bibliography |

### Interactive Streamlit Dashboard

The Streamlit UI (`app.py`) provides 5 tabs:
- **🏠 Overview** — KPI cards, agent pipeline diagram, quick insight snapshot
- **📋 Radar Table** — filterable by category, maturity level, and hype score range
- **📊 Analytics** — maturity donut chart, hype bar chart, category × maturity heatmap, scatter plot
- **🔗 Sources** — expandable citation viewer with source-type filtering
- **ℹ️ About** — tech stack, quick start guide, NemoClaw roadmap

---

## 🛠️ Tech Stack

| Component | Technology | Role |
|:---|:---|:---|
| **Agent Orchestration** | `nvidia-nat` (NeMo Agent Toolkit) | Agent harness, observability, tool routing |
| **LLM Inference** | NVIDIA NIM — `meta/llama-3.1-70b-instruct` | Synthesis & scoring via hosted API |
| **Structured Output** | Pydantic v2 | Schema-enforced JSON from LLM |
| **Excel Generation** | `openpyxl` + `pandas` | Styled 4-sheet workbook |
| **Dashboard UI** | Streamlit + Plotly | Interactive analytics dashboard |
| **Academic Papers** | `arxiv` PyPI | Paper fetching from arXiv |
| **GitHub Data** | `requests` → GitHub REST API | Repo stars & adoption signals |
| **Web Search** | `duckduckgo-search` / Tavily | Market data & news |
| **Data Validation** | Pydantic v2 | Type-safe data contracts across agents |

---

## 🚀 Quick Start

### Prerequisites

- Python 3.12+
- A virtual environment (uv/venv/conda)
- NVIDIA API Key (free at [build.nvidia.com](https://build.nvidia.com)) — _optional for demo_

### 1. Clone and install

```bash
git clone https://github.com/PriyajeetGoswami/openhackathon-code-catalyst.git
cd openhackathon-code-catalyst

# Activate your venv, then:
pip install -r requirements.txt
```

### 2. Configure API keys

```bash
cp .env.example .env
```

Edit `.env`:
```env
NVIDIA_API_KEY=nvapi-your-key-here    # Required for real NIM synthesis
GITHUB_TOKEN=                          # Optional — raises rate limit to 5000 req/hr
TAVILY_API_KEY=                        # Optional — higher quality web search
```

> **No API key?** The pipeline auto-falls back to 8 rich mock radar entries so the dashboard and Excel output still work perfectly for demo.

### 3. Run the pipeline

```bash
# Full pipeline (fetches real data + calls NIM):
python pipeline.py

# Demo mode (uses cached/mock data, no API needed):
python pipeline.py --skip-research --skip-synthesis
```

### 4. Launch the dashboard

```bash
streamlit run app.py
```

Navigate to `http://localhost:8501` in your browser.

---

## 📁 Project Structure

```
openhackathon-code-catalyst/
│
├── app.py                      # 🖥️  Streamlit dashboard (5 tabs)
├── pipeline.py                 # 🔄  Main orchestrator — runs all 3 agents
├── requirements.txt
├── .env.example                # 🔑  API key template
│
├── agents/
│   ├── research_agent.py       # 🤖  Agent 1: parallel data extraction
│   ├── synthesis_agent.py      # 🧠  Agent 2: NIM-powered scoring
│   └── dashboard_agent.py      # 📊  Agent 3: Excel + data preparation
│
├── tools/
│   ├── arxiv_tool.py           # 📄  arXiv paper fetcher
│   ├── github_tool.py          # ⭐  GitHub REST API client
│   └── search_tool.py          # 🌐  DuckDuckGo / Tavily web search
│
├── schemas/
│   └── radar_schema.py         # 📐  Pydantic data models (shared)
│
├── img/                        # 🖼️  README images
│   ├── architecture.png
│   ├── dashboard_preview.png
│   └── excel_preview.png
│
└── output/                     # 📦  Generated at runtime (git-ignored)
    ├── research_raw.json
    ├── radar_output.json
    └── emerging_tech_radar_2026.xlsx
```

---

## 🗺️ Roadmap & Production Path

This prototype demonstrates the core agentic capability. A production version would add:

| Phase | Enhancement |
|:---|:---|
| **Security** | Run agents inside **NVIDIA NemoClaw / OpenShell** sandboxes with whitelisted network policies |
| **Scale** | Expand to 50+ sub-areas, add domain-specific vertical versions (FinTech, HealthTech) |
| **Always-On** | Convert from batch pipeline to continuously updating scheduled agent runs |
| **Evaluation** | Integrate **NVIDIA NeMo Evaluator** for factual accuracy benchmarking |
| **Safety** | Add **NVIDIA NeMo Guardrails** for output filtering and policy compliance |
| **Fine-tuning** | Use **NVIDIA NeMo Customizer** for domain-adapted VC/consulting model |

---

## 🤔 Why Agents Win Here

| Challenge | Human | Agent |
|:---|:---|:---|
| Monitoring 50+ sources | Days to weeks | Minutes (parallel) |
| Consistency across 20 entries | Fatigue → gaps | Consistent schema every time |
| Cross-verifying signals | Manual checking | Multi-source synthesis |
| Structured Excel output | Hours of formatting | Auto-generated with styling |
| Freshness | Goes stale quickly | Re-run anytime |

---

## 👤 Author

**Priyajeet Goswami** — [priyajeetsomu108@gmail.com](mailto:priyajeetsomu108@gmail.com)

*India Agentic AI Open Hackathon 2026 — Track A: Agentic Workflows*

---

<div align="center">
<sub>Built with ❤️ and <img src="https://img.shields.io/badge/NVIDIA-NIM-76B900?style=flat&logo=nvidia&logoColor=white" alt="NVIDIA NIM"> for the India Agentic AI Hackathon 2026</sub>
</div>
