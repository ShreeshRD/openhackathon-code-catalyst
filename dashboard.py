"""Emerging Tech Radar Dashboard (Streamlit).

Reads ONLY from the SQLite database written by the pipeline — no live API
calls in this file. The single exception is the optional "re-run pipeline"
button, which triggers orchestrator.run_pipeline() explicitly.

Run:
    .venv/bin/streamlit run dashboard.py
"""

import streamlit as st

import data_store
from orchestrator import run_pipeline

DISCLAIMER = "Informational signals only, not investment advice."

MOMENTUM_LABEL = {
    "elevated": "🟢 Elevated",
    "stable": "🔵 Stable",
    "declining": "🔴 Declining",
}


def _mock_badge() -> str:
    return (
        '<span style="background-color:#b45309;color:#fff;padding:2px 8px;'
        'border-radius:10px;font-size:0.75rem;font-weight:600;">MOCK DATA</span>'
    )


st.set_page_config(page_title="Emerging Tech Radar Dashboard", page_icon="📡", layout="wide")

# --- Disclaimer banner: rendered unconditionally, so it is always visible ---
st.warning(f"⚠️ **{DISCLAIMER}**")

st.title("📡 Emerging Tech Radar Dashboard")
st.caption("Momentum signals synthesized from news, research, and stock data.")

# --- Load data from SQLite (no live API calls here) ---
try:
    sub_areas = data_store.get_sub_areas()
    companies = data_store.get_companies()
    news_items = data_store.get_news_items()
    snapshots = data_store.get_stock_snapshots()
    signals = data_store.get_signals()
except Exception:
    # DB not created yet (pipeline never ran): show empty state instead of crashing.
    sub_areas, companies, news_items, snapshots, signals = [], [], [], [], []

area_name_by_id = {a["id"]: a["name"] for a in sub_areas}
area_id_by_name = {a["name"]: a["id"] for a in sub_areas}
company_name_by_ticker = {c["ticker"]: c["name"] for c in companies}
area_id_by_ticker = {c["ticker"]: c["sub_area_id"] for c in companies}
price_by_ticker = {s["company_id"]: s["price"] for s in snapshots}
mock_snapshot_by_ticker = {s["company_id"]: s["is_mock"] for s in snapshots}
signal_by_ticker = {s["company_id"]: s for s in signals}

news_by_area: dict = {}
for item in news_items:
    news_by_area.setdefault(item["sub_area_id"], []).append(item)
for area_items in news_by_area.values():
    area_items.sort(key=lambda it: it.get("fetched_at") or "", reverse=True)

# --- Interactive controls (max 2 for V1) ---
with st.sidebar:
    st.header("Controls")
    if sub_areas:
        all_names = [a["name"] for a in sub_areas]
        selected_names = st.multiselect("Sub-areas", options=all_names, default=all_names)
        selected_ids = [area_id_by_name[name] for name in selected_names]
    else:
        selected_names, selected_ids = [], []

    if st.button("🔄 Re-run pipeline"):
        with st.spinner("Fetching news, research, and stock data… this can take a minute."):
            run_pipeline()
        st.rerun()

if not sub_areas:
    st.info("Database is empty. Click **Re-run pipeline** in the sidebar to fetch data.")
    st.stop()

# --- Section 1: Important News / Research ---
st.header("🗞️ Important News & Research")
for area_id in selected_ids:
    area_name = area_name_by_id[area_id]
    items = news_by_area.get(area_id, [])
    with st.expander(f"**{area_name}** — {len(items)} item(s)", expanded=True):
        if not items:
            st.write("No news or research items recorded yet.")
        for item in items:
            headline = item.get("headline") or "(untitled)"
            source_url = item.get("source_url")
            if source_url:
                st.markdown(f"- **[{headline}]({source_url})**")
            else:
                st.markdown(f"- **{headline}**")
            if item.get("summary"):
                st.markdown(f"  {item['summary']}")
            meta = f"  📎 {item['source_name']} · {item['fetched_at']}"
            if item.get("is_mock"):
                st.markdown(meta + " " + _mock_badge(), unsafe_allow_html=True)
            else:
                st.write(meta)

# --- Section 2: Company Signals ---
st.header("📊 Company Signals")
for area_id in selected_ids:
    area_name = area_name_by_id[area_id]
    tickers = [c["ticker"] for c in companies if c["sub_area_id"] == area_id]
    st.subheader(area_name)
    if not tickers:
        st.write("No companies tracked in this sub-area.")
        continue
    cols = st.columns(2)
    for i, ticker in enumerate(tickers):
        sig = signal_by_ticker.get(ticker)
        name = company_name_by_ticker.get(ticker, ticker)
        with cols[i % 2]:
            with st.container(border=True):
                st.markdown(f"**{name}** (`{ticker}`)")
                if sig is None:
                    st.write("No signal generated yet.")
                    continue
                momentum = sig["momentum"]
                label = MOMENTUM_LABEL.get(momentum, momentum)
                st.markdown(f"**Momentum:** {label}")
                st.markdown(f"**Attention:** {sig['attention_score']} / 100")
                st.progress(min(max(sig["attention_score"], 0), 100) / 100)
                risks = sig.get("risk_indicators") or []
                risks_text = "; ".join(risks) if risks else "—"
                st.markdown(f"**Risk indicators:** {risks_text}")
                st.markdown(f"*{sig.get('explanation', '')}*")
                if sig.get("source_url"):
                    st.markdown(f"🔗 [Source]({sig['source_url']})")
                price = price_by_ticker.get(ticker)
                if price is not None:
                    st.markdown(f"💹 Latest price: ${price:,.2f}")
                else:
                    st.markdown("💹 Latest price: unavailable")
                if mock_snapshot_by_ticker.get(ticker):
                    st.markdown(_mock_badge(), unsafe_allow_html=True)

st.divider()
st.caption(f"{DISCLAIMER} · Signals are heuristic scores of momentum, attention, and risk indicators.")
