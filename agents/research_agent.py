import os
from datetime import datetime, timezone
import requests
import xml.etree.ElementTree as ET
import config

NEWSAPI_URL = "https://newsapi.org/v2/everything"
ARXIV_URL = "http://export.arxiv.org/api/query"


def get_mock_news(query: str) -> list[dict]:
    """Return fallback mock news items when NewsAPI is unavailable or rate-limited."""
    now = datetime.now(timezone.utc).isoformat()
    return [
        {
            "headline": f"[MOCK] Recent Developments in {query}",
            "summary": f"Placeholder mock summary of news related to '{query}'.",
            "source_url": "https://example.com/mock-news-1",
            "source_name": "mock_newsapi",
            "fetched_at": now,
            "is_mock": True,
        },
        {
            "headline": f"[MOCK] Market Trends Impacting {query}",
            "summary": f"Placeholder mock analysis for '{query}'.",
            "source_url": "https://example.com/mock-news-2",
            "source_name": "mock_newsapi",
            "fetched_at": now,
            "is_mock": True,
        },
    ]


def fetch_news(query: str) -> list[dict]:
    """Fetch news items from NewsAPI for a given query string."""
    api_key = os.environ.get("NEWSAPI_KEY")
    if not api_key:
        return get_mock_news(query)

    try:
        headers = {
            "User-Agent": "EmergingTechRadar/1.0",
            "X-Api-Key": api_key,
        }
        params = {
            "q": query,
            "pageSize": 5,
            "language": "en",
            "sortBy": "publishedAt",
        }
        response = requests.get(NEWSAPI_URL, headers=headers, params=params, timeout=10)
        if response.status_code != 200:
            return get_mock_news(query)

        data = response.json()
        if data.get("status") != "ok":
            return get_mock_news(query)

        articles = data.get("articles", [])
        if not articles:
            return get_mock_news(query)

        now = datetime.now(timezone.utc).isoformat()
        items = []
        for art in articles:
            headline = art.get("title") or ""
            summary = art.get("description") or art.get("content") or ""
            source_url = art.get("url") or ""
            source_info = art.get("source") or {}
            source_name = source_info.get("name") or "NewsAPI"

            items.append({
                "headline": headline,
                "summary": summary,
                "source_url": source_url,
                "source_name": source_name,
                "fetched_at": now,
                "is_mock": False,
            })

        return items
    except Exception:
        return get_mock_news(query)


def fetch_arxiv(query: str) -> list[dict]:
    """Fetch research items from arXiv for a given query string."""
    try:
        params = {
            "search_query": f"all:{query}",
            "start": 0,
            "max_results": 5,
            "sortBy": "submittedDate",
            "sortOrder": "descending",
        }
        response = requests.get(ARXIV_URL, params=params, timeout=10)
        if response.status_code != 200:
            return []

        root = ET.fromstring(response.content)
        # arXiv namespaces
        ns = {"atom": "http://www.w3.org/2005/Atom"}
        entries = root.findall("atom:entry", ns)
        
        now = datetime.now(timezone.utc).isoformat()
        items = []
        for entry in entries:
            title = entry.find("atom:title", ns).text.strip().replace("\n", " ")
            summary = entry.find("atom:summary", ns).text.strip().replace("\n", " ")
            link = entry.find("atom:id", ns).text.strip()
            
            items.append({
                "headline": title,
                "summary": summary,
                "source_url": link,
                "source_name": "arxiv",
                "fetched_at": now,
                "is_mock": False,
            })
            
        return items
    except Exception:
        return []
