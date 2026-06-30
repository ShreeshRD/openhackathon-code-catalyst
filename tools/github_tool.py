"""
Tool 2: GitHub Repository Stats Fetcher
Fetches trending AI/ML framework repositories from GitHub REST API.
Identifies key players and adoption signals for each tech category.
"""

import os
import requests
from typing import List, Optional
from schemas.radar_schema import RawResearchItem


GITHUB_SEARCH_QUERIES = [
    # Agentic AI
    {"q": "topic:ai-agents language:python stars:>500", "category": "Agentic AI"},
    {"q": "topic:langchain language:python stars:>500", "category": "Agentic AI"},
    {"q": "topic:langgraph language:python stars:>200", "category": "Agentic AI"},
    {"q": "topic:multi-agent-systems language:python stars:>200", "category": "Agentic AI"},
    # Multimodal
    {"q": "topic:multimodal language:python stars:>500", "category": "Multimodal Systems"},
    {"q": "topic:vision-language-model language:python stars:>300", "category": "Multimodal Systems"},
    # Autonomous Workflows
    {"q": "topic:autonomous-agents language:python stars:>300", "category": "Autonomous Workflows"},
    {"q": "topic:computer-use language:python stars:>200", "category": "Autonomous Workflows"},
    # Governance & Safety
    {"q": "topic:ai-safety language:python stars:>300", "category": "Governance & Safety"},
    {"q": "topic:llm-guardrails language:python stars:>100", "category": "Governance & Safety"},
    # Edge / On-Device AI
    {"q": "topic:on-device-llm language:python stars:>200", "category": "Edge / On-Device AI"},
    {"q": "topic:edge-ai language:python stars:>300", "category": "Edge / On-Device AI"},
]

GITHUB_API_BASE = "https://api.github.com/search/repositories"


def _get_headers() -> dict:
    token = os.getenv("GITHUB_TOKEN", "")
    headers = {"Accept": "application/vnd.github.v3+json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    return headers


def fetch_github_repos(max_per_query: int = 3) -> List[RawResearchItem]:
    """
    Fetch top repositories for AI tech categories from GitHub Search API.
    Returns a deduplicated list of RawResearchItem objects.
    """
    seen_repos = set()
    results = []
    headers = _get_headers()

    for query_config in GITHUB_SEARCH_QUERIES:
        params = {
            "q": query_config["q"] + " pushed:>2024-12-01",
            "sort": "stars",
            "order": "desc",
            "per_page": max_per_query,
        }
        try:
            resp = requests.get(GITHUB_API_BASE, params=params, headers=headers, timeout=10)
            if resp.status_code == 403:
                print("[github_tool] Rate limit hit — add GITHUB_TOKEN to .env for higher limits")
                break
            resp.raise_for_status()
            repos = resp.json().get("items", [])

            for repo in repos:
                full_name = repo.get("full_name", "")
                if full_name in seen_repos:
                    continue
                seen_repos.add(full_name)

                stars = repo.get("stargazers_count", 0)
                forks = repo.get("forks_count", 0)
                description = (repo.get("description") or "No description")[:200]
                pushed = (repo.get("pushed_at") or "")[:10]

                item = RawResearchItem(
                    source_type="github",
                    url=repo.get("html_url", ""),
                    title=full_name,
                    date=pushed,
                    excerpt=description,
                    category_hint=query_config["category"],
                    key_metric=f"{stars:,} ⭐ | {forks:,} forks",
                )
                results.append(item)

        except Exception as e:
            print(f"[github_tool] Error for query '{query_config['q']}': {e}")
            continue

    print(f"[github_tool] Fetched {len(results)} unique repos across {len(GITHUB_SEARCH_QUERIES)} queries")
    return results


if __name__ == "__main__":
    items = fetch_github_repos()
    for item in items[:5]:
        print(f"  [{item.category_hint}] {item.title} — {item.key_metric}")
