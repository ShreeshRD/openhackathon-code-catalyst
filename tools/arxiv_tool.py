"""
Tool 1: arXiv Paper Fetcher
Searches arXiv for recent AI papers (2025-2026) across configured tech categories.
"""

import arxiv
import datetime
from typing import List
from schemas.radar_schema import RawResearchItem


ARXIV_QUERIES = [
    "agentic AI multi-agent orchestration LLM 2025",
    "multimodal large language models vision 2025",
    "AI agents autonomous workflows tool use",
    "AI governance safety alignment 2025",
    "on-device edge AI inference optimization",
    "LLM agent benchmark GAIA SWE-Bench 2025",
    "retrieval augmented generation RAG 2025 2026",
    "AI code generation software engineering agents",
]

CATEGORY_MAP = {
    "agent": "Agentic AI",
    "multi-agent": "Agentic AI",
    "autonomous": "Autonomous Workflows",
    "workflow": "Autonomous Workflows",
    "multimodal": "Multimodal Systems",
    "vision": "Multimodal Systems",
    "governance": "Governance & Safety",
    "safety": "Governance & Safety",
    "alignment": "Governance & Safety",
    "edge": "Edge / On-Device AI",
    "on-device": "Edge / On-Device AI",
    "inference": "Edge / On-Device AI",
}


def _guess_category(title: str, abstract: str) -> str:
    """Heuristic category assignment based on keywords."""
    text = (title + " " + abstract).lower()
    for keyword, category in CATEGORY_MAP.items():
        if keyword in text:
            return category
    return "Agentic AI"  # default


def fetch_arxiv_papers(max_per_query: int = 3) -> List[RawResearchItem]:
    """
    Fetch recent papers from arXiv for all configured queries.
    Returns a deduplicated list of RawResearchItem objects.
    """
    seen_ids = set()
    results = []

    client = arxiv.Client()

    # Date filter: only 2025-01-01 onwards
    cutoff = datetime.date(2025, 1, 1)

    for query in ARXIV_QUERIES:
        try:
            search = arxiv.Search(
                query=query,
                max_results=max_per_query,
                sort_by=arxiv.SortCriterion.SubmittedDate,
                sort_order=arxiv.SortOrder.Descending,
            )
            for paper in client.results(search):
                paper_id = paper.entry_id.split("/")[-1]
                if paper_id in seen_ids:
                    continue
                if paper.published.date() < cutoff:
                    continue

                seen_ids.add(paper_id)
                excerpt = paper.summary.replace("\n", " ")[:300]
                category = _guess_category(paper.title, paper.summary)

                item = RawResearchItem(
                    source_type="arxiv",
                    url=paper.entry_id,
                    title=paper.title,
                    date=paper.published.strftime("%Y-%m-%d"),
                    excerpt=excerpt,
                    category_hint=category,
                    key_metric=f"{len(paper.authors)} authors",
                )
                results.append(item)

        except Exception as e:
            print(f"[arxiv_tool] Error for query '{query}': {e}")
            continue

    print(f"[arxiv_tool] Fetched {len(results)} unique papers from {len(ARXIV_QUERIES)} queries")
    return results


if __name__ == "__main__":
    items = fetch_arxiv_papers()
    for item in items[:3]:
        print(f"  [{item.date}] {item.title[:70]} — {item.category_hint}")
