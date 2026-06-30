"""
Agent 2: Synthesis & Scoring Agent
Uses NVIDIA NIM (via OpenAI-compatible API) to synthesize raw research items
into structured, scored radar entries.
"""

import os
import json
import datetime
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

from schemas.radar_schema import (
    RawResearchItem, ResearchOutput,
    RadarEntry, RadarOutput,
    TechCategory, MaturityLevel
)

# ── NIM Client Setup ──────────────────────────────────────────
NIM_BASE_URL = os.getenv("NIM_BASE_URL", "https://integrate.api.nvidia.com/v1")
NIM_MODEL = os.getenv("NIM_MODEL", "meta/llama-3.1-70b-instruct")
NVIDIA_API_KEY = os.getenv("NVIDIA_API_KEY", "")

client = OpenAI(
    base_url=NIM_BASE_URL,
    api_key=NVIDIA_API_KEY,
)

# ── Prompts ──────────────────────────────────────────────────
SYSTEM_PROMPT = """You are a senior technology analyst at a top-tier venture capital firm.
Your task: analyze raw research data about emerging AI technologies and produce 
a structured, opinionated technology radar entry.

Be specific, grounded, and honest. Base scores on evidence in the provided data.
Avoid hype. Flag where evidence is weak.

Output ONLY valid JSON matching the schema provided. No markdown, no preamble."""

ENTRY_PROMPT_TEMPLATE = """Based on the following research data for the tech category "{category}", 
synthesize ONE comprehensive radar entry.

RAW RESEARCH DATA ({count} items):
{data_summary}

Produce a JSON object with EXACTLY these fields:
{{
  "sub_area": "specific name of the technology sub-area (e.g., 'Agentic AI Orchestration')",
  "category": "one of: Agentic AI | Multimodal Systems | Autonomous Workflows | Governance & Safety | Edge / On-Device AI",
  "maturity": "one of: Early | Scaling | Mature",
  "key_players": ["3-5 specific framework/company/project names"],
  "hype_score": <integer 1-10, where 1=pure reality, 10=pure hype>,
  "hype_justification": "one sentence explaining the score",
  "barriers": ["barrier 1", "barrier 2", "barrier 3"],
  "opportunity_size": "specific estimate like '$47B by 2030 (Gartner)' or 'Large — 100M+ developer market'",
  "signal": "one specific 2025-2026 verifiable signal from the data",
  "signal_url": "URL to that signal if available, else null"
}}"""


def _summarize_items_for_category(items: list[RawResearchItem], category: str) -> str:
    """Create a concise text summary of raw items for a given category."""
    cat_items = [i for i in items if i.category_hint == category]
    if not cat_items:
        cat_items = items[:5]  # fallback

    lines = []
    for item in cat_items[:15]:  # cap at 15 to stay within context
        metric = f" [{item.key_metric}]" if item.key_metric else ""
        lines.append(f"- [{item.source_type.upper()}] {item.title[:80]}{metric}")
        lines.append(f"  {item.excerpt[:200]}")
        lines.append(f"  Source: {item.url[:80]}")
    return "\n".join(lines)


def synthesize_category(
    items: list[RawResearchItem],
    category: str,
) -> RadarEntry | None:
    """Use NIM LLM to synthesize raw items for one category into a RadarEntry."""
    summary = _summarize_items_for_category(items, category)
    prompt = ENTRY_PROMPT_TEMPLATE.format(
        category=category,
        count=len([i for i in items if i.category_hint == category]),
        data_summary=summary,
    )

    try:
        resp = client.chat.completions.create(
            model=NIM_MODEL,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": prompt},
            ],
            temperature=0.2,
            max_tokens=1024,
            response_format={"type": "json_object"},
        )
        raw_json = resp.choices[0].message.content
        data = json.loads(raw_json)

        # Validate and coerce with Pydantic
        entry = RadarEntry(
            sub_area=data.get("sub_area", f"{category} Overview"),
            category=TechCategory(data.get("category", category)),
            maturity=MaturityLevel(data.get("maturity", "Scaling")),
            key_players=data.get("key_players", []),
            hype_score=int(data.get("hype_score", 5)),
            hype_justification=data.get("hype_justification", ""),
            barriers=data.get("barriers", []),
            opportunity_size=data.get("opportunity_size", "Unknown"),
            signal=data.get("signal", ""),
            signal_url=data.get("signal_url"),
        )
        return entry

    except Exception as e:
        print(f"  [synthesis_agent] Error for '{category}': {e}")
        return None


# ── Sub-area expansion: generate multiple entries per category ──
SUB_AREAS = {
    "Agentic AI": [
        "Agentic AI Orchestration",
        "Multi-Agent Collaboration",
        "Long-Horizon Task Agents",
        "AI Coding Agents",
    ],
    "Multimodal Systems": [
        "Vision-Language Models",
        "Audio-Visual AI",
        "Multimodal RAG",
    ],
    "Autonomous Workflows": [
        "Computer Use / Desktop Automation",
        "Browser Agents",
        "Robotic Process Automation + AI",
    ],
    "Governance & Safety": [
        "LLM Guardrails & Safety Rails",
        "AI Regulatory Compliance",
        "Red-Teaming & Evaluation",
    ],
    "Edge / On-Device AI": [
        "On-Device LLM Inference",
        "Edge Deployment Frameworks",
        "Neural Processing Units (NPU)",
    ],
}

SUB_AREA_PROMPT_TEMPLATE = """Based on the following research data, synthesize ONE radar entry 
specifically for the sub-area: "{sub_area}" (under category: "{category}").

RAW RESEARCH DATA:
{data_summary}

Output JSON with these exact fields:
{{
  "sub_area": "{sub_area}",
  "category": "{category}",
  "maturity": "Early | Scaling | Mature",
  "key_players": ["3-5 specific names"],
  "hype_score": <1-10>,
  "hype_justification": "one sentence",
  "barriers": ["barrier 1", "barrier 2"],
  "opportunity_size": "specific estimate or qualitative description",
  "signal": "one verifiable 2025-2026 signal",
  "signal_url": "URL or null"
}}"""


def synthesize_sub_area(
    items: list[RawResearchItem],
    sub_area: str,
    category: str,
) -> RadarEntry | None:
    """Synthesize a single radar sub-area entry."""
    summary = _summarize_items_for_category(items, category)
    prompt = SUB_AREA_PROMPT_TEMPLATE.format(
        sub_area=sub_area,
        category=category,
        data_summary=summary[:3000],  # context limit guard
    )
    try:
        resp = client.chat.completions.create(
            model=NIM_MODEL,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": prompt},
            ],
            temperature=0.3,
            max_tokens=800,
            response_format={"type": "json_object"},
        )
        data = json.loads(resp.choices[0].message.content)
        entry = RadarEntry(
            sub_area=sub_area,
            category=TechCategory(category),
            maturity=MaturityLevel(data.get("maturity", "Scaling")),
            key_players=data.get("key_players", []),
            hype_score=int(data.get("hype_score", 5)),
            hype_justification=data.get("hype_justification", ""),
            barriers=data.get("barriers", []),
            opportunity_size=data.get("opportunity_size", "TBD"),
            signal=data.get("signal", ""),
            signal_url=data.get("signal_url"),
        )
        return entry
    except Exception as e:
        print(f"  [synthesis_agent] Sub-area '{sub_area}' error: {e}")
        return None


def run_synthesis_agent(research_output: ResearchOutput) -> RadarOutput:
    """
    Agent 2 main entrypoint.
    For each sub-area in each category, calls NIM to produce a scored RadarEntry.
    """
    print("\n" + "="*60)
    print("AGENT 2: SYNTHESIS & SCORING")
    print("="*60)
    print(f"Processing {research_output.total_sources} raw items into radar entries...")
    print(f"Model: {NIM_MODEL}")

    entries = []
    items = research_output.items

    for category, sub_areas in SUB_AREAS.items():
        print(f"\n  Category: {category}")
        for sub_area in sub_areas:
            print(f"    Synthesizing: {sub_area}...", end=" ")
            entry = synthesize_sub_area(items, sub_area, category)
            if entry:
                entries.append(entry)
                print(f"✓ (hype={entry.hype_score}, maturity={entry.maturity})")
            else:
                print("✗ skipped")

    print(f"\n[Agent 2] Generated {len(entries)} radar entries")
    output = RadarOutput(
        entries=entries,
        run_timestamp=datetime.datetime.now().isoformat(),
        model_used=NIM_MODEL,
    )
    return output


def save_radar_output(output: RadarOutput, path: str = "output/radar_output.json"):
    """Persist radar output to JSON for Agent 3 to consume."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(output.model_dump(), f, indent=2, ensure_ascii=False)
    print(f"\n[Agent 2] Saved radar entries to: {path}")


if __name__ == "__main__":
    # Quick test: load existing research output
    with open("output/research_raw.json") as f:
        data = json.load(f)
    research = ResearchOutput(**data)
    radar = run_synthesis_agent(research)
    save_radar_output(radar)
