"""Verification script for BUILD_PLAN.md Tasks 1-10.

Run:
    .venv/bin/python verify_tasks.py

Note: Tasks 8-9 run the pipeline with mocked fetchers (no network) against a
throwaway temp DB so they are deterministic and repeatable. Task 10 renders the
dashboard headlessly via streamlit.testing AppTest against a seeded temp DB.
The real end-to-end run against live APIs is verified separately via
`python main.py` / `python orchestrator.py`.
"""

import json
import os
import re
import tempfile
from datetime import datetime, timezone
from unittest import mock

import config
import data_store
import orchestrator
from agents import stock_fetcher, research_agent, synthesis_agent, analysis_agent

DISCLAIMER_TEXT = "Informational signals only, not investment advice."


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

    # ---- Task 5: research_agent.py (arXiv) ----
    print("=== Task 5: research_agent.py (arXiv) ===")
    query = "AI agents"
    items = research_agent.fetch_arxiv(query)
    sources_used = list({item["source_name"] for item in items})
    has_mock = any(item.get("is_mock", False) for item in items)
    contract = {
        "stage": "research_agent",
        "sub_area": query,
        "status": "partial" if has_mock else ("ok" if items else "failed"),
        "items_returned": len(items),
        "sources_used": sources_used,
        "sources_failed": ["arxiv"] if not items else [],
        "sample": items,
    }
    print(json.dumps(contract, indent=2))
    assert len(items) > 0, "fetch_arxiv returned no items"
    expected_keys = {"headline", "summary", "source_url", "source_name", "fetched_at", "is_mock"}
    for item in items:
        assert set(item.keys()) == expected_keys, f"Item keys mismatch: {item.keys()}"
        assert item["source_name"] == "arxiv"
        assert item["is_mock"] is False
    print("Task 5 OK\n")

    # ---- Task 6: synthesis_agent.py ----
    print("=== Task 6: synthesis_agent.py ===")
    fd2, db_path2 = tempfile.mkstemp(suffix=".db")
    os.close(fd2)
    try:
        data_store.init_db(db_path2)
        data_store.insert_sub_area("ai_agents", "AI Agents", "AI agent companies", db_path2)
        data_store.insert_company("MSFT", "ai_agents", "Microsoft Corporation", db_path2)
        data_store.insert_company("GOOGL", "ai_agents", "Alphabet Inc.", db_path2)

        now = datetime.now(timezone.utc).isoformat()
        fake_items = [
            {"headline": "Microsoft launches new AI agent platform",
             "summary": "Microsoft Corporation unveiled a new agent framework.",
             "source_url": "https://example.com/1", "source_name": "test",
             "fetched_at": now, "is_mock": False},
            {"headline": "Microsoft launches new AI agent platform today",
             "summary": "Microsoft Corp unveiled a new agent framework today.",
             "source_url": "https://example.com/2", "source_name": "test",
             "fetched_at": now, "is_mock": False},
            {"headline": "Alphabet advances quantum research",
             "summary": "Alphabet Inc. published new quantum computing results.",
             "source_url": "https://example.com/3", "source_name": "test",
             "fetched_at": now, "is_mock": False},
            {"headline": "Open source AI tools gain traction",
             "summary": "Community-driven AI tools are seeing rapid adoption.",
             "source_url": "https://example.com/4", "source_name": "test",
             "fetched_at": now, "is_mock": False},
            {"headline": "Alphabet advances quantum research efforts",
             "summary": "Alphabet released new quantum computing findings.",
             "source_url": "https://example.com/5", "source_name": "test",
             "fetched_at": now, "is_mock": False},
        ]

        company_map = {"Microsoft Corporation": "MSFT", "Alphabet Inc.": "GOOGL"}
        result = synthesis_agent.synthesize(fake_items, "ai_agents", company_map, db_path2)

        deduped_count = len(fake_items) - len(result)
        output = {
            "input_count": len(fake_items),
            "output_count": len(result),
            "deduped_count": deduped_count,
            "items": result,
        }
        print(json.dumps(output, indent=2))
        assert len(result) < len(fake_items), "expected some items to be deduped"
        assert any(item["company_id"] == "MSFT" for item in result), "expected MSFT tag"
        assert any(item["company_id"] == "GOOGL" for item in result), "expected GOOGL tag"
        assert any(item["company_id"] is None for item in result), "expected untagged item"

        db_rows = data_store.get_news_items(db_path2)
        assert len(db_rows) == len(result), f"DB has {len(db_rows)} rows, expected {len(result)}"
        print("Task 6 OK\n")
    finally:
        os.unlink(db_path2)

    # ---- Task 7: analysis_agent.py ----------------
    print("=== Task 7: analysis_agent.py ===")
    now = datetime.now(timezone.utc).isoformat()
    sample_news = [
        {"headline": "Microsoft unveils new AI agent platform",
         "summary": "Microsoft Corporation announced a new agent framework with enterprise tooling.",
         "source_url": "https://example.com/1", "source_name": "test",
         "fetched_at": now, "is_mock": False},
        {"headline": "Regulators scrutinize agentic AI deployments",
         "summary": "New oversight may slow enterprise rollout of autonomous agents.",
         "source_url": "https://example.com/2", "source_name": "test",
         "fetched_at": now, "is_mock": False},
        {"headline": "Partners expand agent ecosystem integrations",
         "summary": "Third-party tools are adding agent orchestration support.",
         "source_url": "https://example.com/3", "source_name": "test",
         "fetched_at": now, "is_mock": False},
    ]
    sample_stock = {"ticker": "MSFT", "price": 464.72, "fetched_at": now,
                    "source_name": "yfinance", "is_mock": False}
    signal = analysis_agent.score_company("MSFT", sample_news, sample_stock)
    print(json.dumps(signal, indent=2))

    required_keys = {"company_id", "momentum", "attention_score", "risk_indicators",
                     "explanation", "source_url", "generated_at"}
    assert set(signal.keys()) == required_keys, f"Signal keys mismatch: {signal.keys()}"
    assert signal["company_id"] == "MSFT"
    assert signal["momentum"] in {"elevated", "stable", "declining"}
    assert 0 <= signal["attention_score"] <= 100
    assert isinstance(signal["risk_indicators"], list)
    assert all(isinstance(r, str) for r in signal["risk_indicators"])
    assert isinstance(signal["explanation"], str) and len(signal["explanation"]) > 0
    assert isinstance(signal["source_url"], str) and signal["source_url"]
    assert isinstance(signal["generated_at"], str)

    # Hard rule: no buy/sell/suggestion language anywhere in the signal content.
    banned = re.compile(
        r"\b(buy|sell|recommend(?:ation|ed)?|suggest(?:ed|ion)?|invest(?:ment advice)?)\b",
        re.IGNORECASE,
    )
    signal_text = signal["explanation"] + " " + " ".join(signal["risk_indicators"])
    assert not banned.search(signal_text), f"Signal contains banned language: {signal_text}"
    print("Task 7 OK\n")

    # ---- Task 8: orchestrator.py ------------------
    print("=== Task 8: orchestrator.py (mocked fetchers, temp DB) ===")
    fd3, db_path3 = tempfile.mkstemp(suffix=".db")
    os.close(fd3)
    try:
        now = datetime.now(timezone.utc).isoformat()

        def fake_news(query: str) -> list[dict]:
            return [
                {"headline": f"Latest industry update on {query}",
                 "summary": f"A summary of recent developments in {query}.",
                 "source_url": "https://example.com/news/1", "source_name": "newsapi",
                 "fetched_at": now, "is_mock": False},
                {"headline": f"Market roundup: {query} momentum",
                 "summary": f"Analysts track adoption signals for {query}.",
                 "source_url": "https://example.com/news/2", "source_name": "newsapi",
                 "fetched_at": now, "is_mock": False},
            ]

        def fake_arxiv(query: str) -> list[dict]:
            return [
                {"headline": f"New preprint advances {query}",
                 "summary": f"A recent paper surveys progress in {query}.",
                 "source_url": "https://arxiv.org/abs/0000.00000", "source_name": "arxiv",
                 "fetched_at": now, "is_mock": False},
            ]

        def fake_stock(ticker: str) -> dict:
            return {"ticker": ticker, "price": 100.0, "fetched_at": now,
                    "source_name": "yfinance", "is_mock": False}

        original_conn = data_store.get_db_connection
        with mock.patch.object(orchestrator, "fetch_news", fake_news), \
             mock.patch.object(orchestrator, "fetch_arxiv", fake_arxiv), \
             mock.patch.object(orchestrator, "fetch_stock_price", fake_stock), \
             mock.patch.object(data_store, "get_db_connection",
                               lambda *a, **k: original_conn(db_path3)):
            orchestrator.run_pipeline()

        sub_areas = data_store.get_sub_areas(db_path3)
        companies = data_store.get_companies(db_path3)
        news_items = data_store.get_news_items(db_path3)
        snapshots = data_store.get_stock_snapshots(db_path3)
        signals = data_store.get_signals(db_path3)
        counts = {
            "sub_areas": len(sub_areas),
            "companies": len(companies),
            "news_items": len(news_items),
            "stock_snapshots": len(snapshots),
            "signals": len(signals),
        }
        print("Final DB counts:", json.dumps(counts, indent=2))

        assert counts["sub_areas"] == 3, "expected 3 sub-areas"
        assert counts["companies"] == 8, "expected 8 companies"
        assert counts["news_items"] == 9, f"expected 9 news items (3 per sub-area), got {counts['news_items']}"
        assert counts["stock_snapshots"] == 8, "expected 8 stock snapshots"
        assert counts["signals"] == 8, "expected 8 signals"

        for sig in signals:
            assert sig["momentum"] in {"elevated", "stable", "declining"}
            assert 0 <= sig["attention_score"] <= 100
            assert isinstance(sig["risk_indicators"], list)
            assert sig["source_url"]
            text = sig["explanation"] + " " + " ".join(sig["risk_indicators"])
            assert not banned.search(text), f"Signal contains banned language: {text}"
        for item in news_items:
            assert isinstance(item["is_mock"], bool)
        print("Task 8 OK\n")
    finally:
        os.unlink(db_path3)

    # ---- Task 9: main.py -----------------------------
    # main() wires init_db() -> run_pipeline(); verify the wiring against a
    # temp DB with the same mocked fetchers as Task 8.
    print("=== Task 9: main.py (mocked fetchers, temp DB) ===")
    fd9, db_path9 = tempfile.mkstemp(suffix=".db")
    os.close(fd9)
    try:
        import main as main_module

        original_conn9 = data_store.get_db_connection
        with mock.patch.object(orchestrator, "fetch_news", fake_news), \
             mock.patch.object(orchestrator, "fetch_arxiv", fake_arxiv), \
             mock.patch.object(orchestrator, "fetch_stock_price", fake_stock), \
             mock.patch.object(data_store, "get_db_connection",
                               lambda *a, **k: original_conn9(db_path9)):
            main_module.main()

        counts9 = {
            "sub_areas": len(data_store.get_sub_areas(db_path9)),
            "companies": len(data_store.get_companies(db_path9)),
            "news_items": len(data_store.get_news_items(db_path9)),
            "stock_snapshots": len(data_store.get_stock_snapshots(db_path9)),
            "signals": len(data_store.get_signals(db_path9)),
        }
        print("DB counts after main():", json.dumps(counts9, indent=2))
        expected9 = {"sub_areas": 3, "companies": 8, "news_items": 9,
                     "stock_snapshots": 8, "signals": 8}
        assert counts9 == expected9, f"counts mismatch: {counts9}"
        print("Task 9 OK\n")
    finally:
        os.unlink(db_path9)

    # ---- Task 10: dashboard.py -----------------------
    print("=== Task 10: dashboard.py (AppTest against seeded temp DB) ===")
    fd10, db_path10 = tempfile.mkstemp(suffix=".db")
    os.close(fd10)
    try:
        data_store.init_db(db_path10)
        now = datetime.now(timezone.utc).isoformat()
        for area in config.SUB_AREAS:
            data_store.insert_sub_area(area["id"], area["name"], area["description"], db_path10)
        for area_id, comps in config.COMPANIES.items():
            for comp in comps:
                data_store.insert_company(comp["ticker"], area_id, comp["name"], db_path10)

        # One real + one mock news item per sub-area, and a signal + snapshot
        # per company, so every dashboard section has data.
        for area in config.SUB_AREAS:
            data_store.insert_news_item(
                area["id"], None, f"Real headline for {area['name']}",
                f"A genuine summary about {area['name']}.",
                "https://example.com/real", "newsapi", now, False, db_path10)
            data_store.insert_news_item(
                area["id"], None, f"Mock headline for {area['name']}",
                f"A clearly-labeled placeholder for {area['name']}.",
                "https://example.com/mock", "mock_newsapi", now, True, db_path10)
        for area_id, comps in config.COMPANIES.items():
            for comp in comps:
                data_store.insert_stock_snapshot(comp["ticker"], 123.45, now,
                                                 "yfinance", False, db_path10)
                data_store.insert_signal(
                    comp["ticker"], "stable", 55, ["Mention of regulation"],
                    "Signal generated from seeded test data for dashboard verification.",
                    "https://example.com/source", now, db_path10)

        from streamlit.testing.v1 import AppTest

        original_conn10 = data_store.get_db_connection
        with mock.patch.object(data_store, "get_db_connection",
                               lambda *a, **k: original_conn10(db_path10)):
            at = AppTest.from_file("dashboard.py", default_timeout=30)
            at.run()

        assert not at.exception, f"Dashboard raised: {at.exception}"
        text_parts = []
        for attr, field in (("title", "value"), ("header", "value"),
                            ("subheader", "value"), ("caption", "value"),
                            ("markdown", "value"), ("warning", "value"),
                            ("info", "value"), ("expander", "label"),
                            ("button", "label"), ("multiselect", "value")):
            for el in getattr(at, attr, []):
                text_parts.append(str(getattr(el, field, "")))
        dash_text = "\n".join(text_parts)

        assert DISCLAIMER_TEXT in dash_text, "disclaimer banner missing"
        for area in config.SUB_AREAS:
            assert area["name"] in dash_text, f"sub-area {area['name']} missing"
        assert "Real headline for AI Agents" in dash_text, "real news not rendered"
        assert "MOCK DATA" in dash_text, "mock-data flag not rendered"
        assert "Momentum" in dash_text and "Attention" in dash_text, "signals not rendered"
        print("Task 10 OK\n")
    finally:
        os.unlink(db_path10)

    print("All tasks 1-10 verified.")


if __name__ == "__main__":
    main()
