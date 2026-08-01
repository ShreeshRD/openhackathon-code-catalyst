"""Verification script for BUILD_PLAN.md Tasks 1-3.

Run:
    .venv/bin/python verify_tasks_1_3.py
"""

import json
import os
import tempfile
from datetime import datetime, timezone

import config
import data_store
from agents import stock_fetcher, research_agent


def main():
    # ---- Task 1: config.py ----
    print("=== Task 1: config.py ===")
    print("SUB_AREAS:", json.dumps(config.SUB_AREAS, indent=2))
    print("COMPANIES:", json.dumps(config.COMPANIES, indent=2))
    assert len(config.SUB_AREAS) == 3, "expected 3 sub-areas"
    assert set(config.COMPANIES.keys()) == {sa["id"] for sa in config.SUB_AREAS}
    assert all(2 <= len(cs) <= 3 for cs in config.COMPANIES.values())
    print("Task 1 OK\n")

    # ---- Task 2: data_store.py ----
    print("=== Task 2: data_store.py ===")
    fd, db_path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    try:
        data_store.init_db(db_path)
        now = datetime.now(timezone.utc).isoformat()
        # Insert one dummy row per table, then read each back.
        data_store.insert_sub_area("test_area", "Test Area", "A dummy sub-area", db_path)
        data_store.insert_company("TEST", "test_area", "Test Company Inc.", db_path)
        news_id = data_store.insert_news_item(
            "test_area", "TEST", "Dummy headline", "Dummy summary",
            "https://example.com", "dummy_source", now, False, db_path
        )
        snap_id = data_store.insert_stock_snapshot("TEST", 123.45, now, "dummy_source", False, db_path)
        sig_id = data_store.insert_signal(
            "TEST", "stable", 50, ["volatility"], "Dummy explanation",
            "https://example.com", now, db_path
        )
        print("sub_areas:", json.dumps(data_store.get_sub_areas(db_path), indent=2))
        print("companies:", json.dumps(data_store.get_companies(db_path), indent=2))
        print("news_items:", json.dumps(data_store.get_news_items(db_path), indent=2))
        print("stock_snapshots:", json.dumps(data_store.get_stock_snapshots(db_path), indent=2))
        print("signals:", json.dumps(data_store.get_signals(db_path), indent=2))
        assert all([news_id, snap_id, sig_id]), "insert helpers returned no ids"
        print("Task 2 OK\n")
    finally:
        os.unlink(db_path)

    # ---- Task 3: stock_fetcher.py ----
    print("=== Task 3: stock_fetcher.py ===")
    result = stock_fetcher.fetch_stock_price("NVDA")
    print(json.dumps(result, indent=2))
    assert set(result.keys()) == {"ticker", "price", "fetched_at", "source_name", "is_mock"}
    assert result["source_name"] == "yfinance"
    assert isinstance(result["is_mock"], bool)
    if result["is_mock"]:
        assert result["price"] is None
    print("Task 3 OK\n")

    # ---- Task 4: research_agent.py (News) ----
    print("=== Task 4: research_agent.py (News) ===")
    query = "AI agents"
    items = research_agent.fetch_news(query)
    sources_used = list({item["source_name"] for item in items})
    has_mock = any(item.get("is_mock", False) for item in items)
    contract = {
        "stage": "research_agent",
        "sub_area": query,
        "status": "partial" if has_mock else "ok",
        "items_returned": len(items),
        "sources_used": sources_used,
        "sources_failed": ["newsapi"] if has_mock else [],
        "sample": items,
    }
    print(json.dumps(contract, indent=2))
    assert len(items) > 0, "fetch_news returned no items"
    expected_keys = {"headline", "summary", "source_url", "source_name", "fetched_at", "is_mock"}
    for item in items:
        assert set(item.keys()) == expected_keys, f"Item keys mismatch: {item.keys()}"
        assert isinstance(item["is_mock"], bool)
    print("Task 4 OK\n")

    print("All tasks 1-4 verified.")


if __name__ == "__main__":
    main()
