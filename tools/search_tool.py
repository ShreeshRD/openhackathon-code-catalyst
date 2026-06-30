"""
Tool 3: Web Search Tool
Uses DuckDuckGo (no API key needed) or Tavily (higher quality, optional key)
to fetch market size estimates, analyst reports, and news signals.
"""

import os
from typing import List
from schemas.radar_schema import RawResearchItem

WEB_QUERIES = [
    # Market size signals
    {"q": "agentic AI market size 2025 2026 billion forecast", "category": "Agentic AI"},
    {"q": "multimodal AI market revenue 2025 2026", "category": "Multimodal Systems"},
    {"q": "AI workflow automation market size 2025", "category": "Autonomous Workflows"},
    {"q": "AI safety governance regulation 2025 2026", "category": "Governance & Safety"},
    {"q": "edge AI on-device inference market 2025 2026", "category": "Edge / On-Device AI"},
    # Benchmark signals
    {"q": "GAIA benchmark AI agent results 2025 2026", "category": "Agentic AI"},
    {"q": "SWE-Bench AI coding agent performance 2025 2026", "category": "Agentic AI"},
    {"q": "METR task horizon AI agent 2025 2026", "category": "Agentic AI"},
    # Framework & company news
    {"q": "LangGraph CrewAI adoption enterprise 2025 2026", "category": "Agentic AI"},
    {"q": "OpenAI GPT-4o multimodal vision capabilities 2025", "category": "Multimodal Systems"},
    {"q": "AI agent guardrails safety NVIDIA NeMo 2025 2026", "category": "Governance & Safety"},
    {"q": "Qualcomm Apple on-device LLM inference 2025 2026", "category": "Edge / On-Device AI"},
]


def _search_duckduckgo(query: str, max_results: int = 3) -> List[dict]:
    """Search using DuckDuckGo (no API key required)."""
    try:
        from duckduckgo_search import DDGS
        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=max_results))
            return results
    except ImportError:
        print("[search_tool] duckduckgo-search not installed — run: pip install duckduckgo-search")
        return []
    except Exception as e:
        print(f"[search_tool] DuckDuckGo error for '{query}': {e}")
        return []


def _search_tavily(query: str, max_results: int = 3) -> List[dict]:
    """Search using Tavily API (higher quality, requires TAVILY_API_KEY)."""
    try:
        from tavily import TavilyClient
        client = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))
        resp = client.search(query=query, max_results=max_results)
        return resp.get("results", [])
    except ImportError:
        return []
    except Exception as e:
        print(f"[search_tool] Tavily error for '{query}': {e}")
        return []


def fetch_web_signals(max_per_query: int = 3) -> List[RawResearchItem]:
    """
    Fetch web search results for market size, analyst reports, and news.
    Uses Tavily if API key set, otherwise DuckDuckGo.
    """
    use_tavily = bool(os.getenv("TAVILY_API_KEY"))
    searcher = _search_tavily if use_tavily else _search_duckduckgo
    engine = "Tavily" if use_tavily else "DuckDuckGo"
    print(f"[search_tool] Using {engine} for web search")

    seen_urls = set()
    results = []

    for query_config in WEB_QUERIES:
        try:
            raw = searcher(query_config["q"], max_results=max_per_query)
            for r in raw:
                url = r.get("url", r.get("href", ""))
                if not url or url in seen_urls:
                    continue
                seen_urls.add(url)

                title = r.get("title", "")
                body = r.get("body", r.get("content", ""))[:300]

                item = RawResearchItem(
                    source_type="web",
                    url=url,
                    title=title,
                    date="2025-2026",  # approximate
                    excerpt=body,
                    category_hint=query_config["category"],
                    key_metric=None,
                )
                results.append(item)
        except Exception as e:
            print(f"[search_tool] Error for '{query_config['q']}': {e}")
            continue

    print(f"[search_tool] Fetched {len(results)} unique web results from {len(WEB_QUERIES)} queries")
    return results


if __name__ == "__main__":
    items = fetch_web_signals()
    for item in items[:5]:
        print(f"  [{item.category_hint}] {item.title[:60]} — {item.url[:50]}")
