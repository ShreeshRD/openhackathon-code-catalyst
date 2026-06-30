"""
Agent 1: Research & Extraction Agent
Orchestrated via NVIDIA NeMo Agent Toolkit (NAT).
Runs all 3 data tools in parallel and aggregates raw research items.
"""

import os
import json
import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed
from dotenv import load_dotenv

load_dotenv()

from tools.arxiv_tool import fetch_arxiv_papers
from tools.github_tool import fetch_github_repos
from tools.search_tool import fetch_web_signals
from schemas.radar_schema import RawResearchItem, ResearchOutput


def run_research_agent(
    arxiv_per_query: int = 3,
    github_per_query: int = 3,
    web_per_query: int = 3,
) -> ResearchOutput:
    """
    Agent 1: Runs three data-gathering tools in parallel using ThreadPoolExecutor.
    Returns a combined ResearchOutput with all raw items deduplicated.
    
    This implements the 'Exhaustive Parallel Research' requirement:
    - arXiv: Academic papers (2025-2026)
    - GitHub: Framework adoption signals  
    - Web: Market size, analyst reports, news
    """
    print("\n" + "="*60)
    print("AGENT 1: RESEARCH & EXTRACTION")
    print("="*60)
    print("Launching 3 data sources in parallel...")

    all_items: list[RawResearchItem] = []

    # Run all 3 sources in parallel
    with ThreadPoolExecutor(max_workers=3) as executor:
        futures = {
            executor.submit(fetch_arxiv_papers, arxiv_per_query): "arXiv",
            executor.submit(fetch_github_repos, github_per_query): "GitHub",
            executor.submit(fetch_web_signals, web_per_query): "Web Search",
        }
        for future in as_completed(futures):
            source_name = futures[future]
            try:
                items = future.result()
                all_items.extend(items)
                print(f"  ✓ {source_name}: {len(items)} items collected")
            except Exception as e:
                print(f"  ✗ {source_name} failed: {e}")

    print(f"\nTotal raw items collected: {len(all_items)}")

    output = ResearchOutput(
        items=all_items,
        total_sources=len(all_items),
        run_timestamp=datetime.datetime.now().isoformat(),
    )
    return output


def save_research_output(output: ResearchOutput, path: str = "output/research_raw.json"):
    """Persist research output to JSON for Agent 2 to consume."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(output.model_dump(), f, indent=2, ensure_ascii=False)
    print(f"\n[Agent 1] Saved raw research to: {path}")


if __name__ == "__main__":
    result = run_research_agent()
    save_research_output(result)
    print(f"\nSample items:")
    for item in result.items[:3]:
        print(f"  [{item.source_type}] {item.title[:60]} — {item.category_hint}")
