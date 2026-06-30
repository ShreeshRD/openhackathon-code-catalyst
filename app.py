"""
Streamlit Dashboard — 2026 Emerging Tech Radar
Interactive UI for running the agentic pipeline and visualizing results.
Run with: streamlit run app.py
"""

import os
import json
import time
import datetime
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
from dotenv import load_dotenv

load_dotenv()

# ── Page Config ───────────────────────────────────────────────
st.set_page_config(
    page_title="2026 Emerging Tech Radar",
    page_icon="📡",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ────────────────────────────────────────────────
st.markdown("""
<style>
  @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

  html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
  }
  .stApp {
    background: linear-gradient(135deg, #0a0a1a 0%, #0d1b2a 50%, #0a1628 100%);
    color: #e8e8e8;
  }
  .main-title {
    font-size: 2.4rem;
    font-weight: 700;
    background: linear-gradient(90deg, #76B900, #a8e063, #76B900);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    margin-bottom: 0.2rem;
  }
  .subtitle {
    color: #888;
    font-size: 1rem;
    margin-bottom: 2rem;
  }
  .kpi-card {
    background: linear-gradient(135deg, #111827, #1a2640);
    border: 1px solid #1e3a5f;
    border-radius: 12px;
    padding: 1.2rem 1rem;
    text-align: center;
    transition: transform 0.2s, box-shadow 0.2s;
  }
  .kpi-card:hover {
    transform: translateY(-2px);
    box-shadow: 0 4px 20px rgba(118, 185, 0, 0.15);
  }
  .kpi-value {
    font-size: 2.2rem;
    font-weight: 700;
    color: #76B900;
    line-height: 1;
  }
  .kpi-label {
    font-size: 0.75rem;
    color: #8899aa;
    margin-top: 0.3rem;
    text-transform: uppercase;
    letter-spacing: 0.05em;
  }
  .maturity-badge {
    display: inline-block;
    padding: 2px 10px;
    border-radius: 20px;
    font-size: 0.72rem;
    font-weight: 600;
  }
  .early { background: #3d1a1a; color: #e74c3c; border: 1px solid #e74c3c; }
  .scaling { background: #3d2d0a; color: #f39c12; border: 1px solid #f39c12; }
  .mature { background: #0a2d1a; color: #27ae60; border: 1px solid #27ae60; }
  .section-header {
    font-size: 1.2rem;
    font-weight: 600;
    color: #76B900;
    margin: 1.5rem 0 0.8rem 0;
    padding-bottom: 0.3rem;
    border-bottom: 1px solid #1e3a5f;
  }
  div[data-testid="metric-container"] {
    background: linear-gradient(135deg, #111827, #1a2640);
    border: 1px solid #1e3a5f;
    border-radius: 12px;
    padding: 1rem;
  }
  .stDataFrame { border-radius: 8px; overflow: hidden; }
  .stButton>button {
    background: linear-gradient(135deg, #76B900, #5a8f00);
    color: white;
    border: none;
    border-radius: 8px;
    font-weight: 600;
    padding: 0.6rem 2rem;
    transition: all 0.2s;
  }
  .stButton>button:hover {
    background: linear-gradient(135deg, #8fd400, #6aab00);
    transform: translateY(-1px);
    box-shadow: 0 4px 15px rgba(118, 185, 0, 0.4);
  }
  .sidebar-section {
    background: #111827;
    border-radius: 8px;
    padding: 0.8rem;
    margin-bottom: 0.8rem;
  }
  .stAlert {
    border-radius: 8px;
  }
  .pipeline-step {
    background: #0d1b2a;
    border-left: 3px solid #76B900;
    padding: 0.6rem 1rem;
    margin: 0.4rem 0;
    border-radius: 0 8px 8px 0;
  }
</style>
""", unsafe_allow_html=True)


# ── Helper Functions ──────────────────────────────────────────
def load_radar_data(path="output/radar_output.json"):
    if not os.path.exists(path):
        return None
    with open(path) as f:
        return json.load(f)


def load_research_data(path="output/research_raw.json"):
    if not os.path.exists(path):
        return None
    with open(path) as f:
        return json.load(f)


def radar_to_df(radar_data: dict) -> pd.DataFrame:
    entries = radar_data.get("entries", [])
    rows = []
    for e in entries:
        rows.append({
            "Sub-Area": e["sub_area"],
            "Category": e["category"],
            "Maturity": e["maturity"],
            "Key Players": ", ".join(e["key_players"]),
            "Hype Score": e["hype_score"],
            "Hype Justification": e["hype_justification"],
            "Barriers": " | ".join(e["barriers"]),
            "Opportunity Size": e["opportunity_size"],
            "Signal": e["signal"],
            "Signal URL": e.get("signal_url", ""),
        })
    return pd.DataFrame(rows)


def maturity_color(val):
    colors = {"Early": "#3d1a1a", "Scaling": "#3d2d0a", "Mature": "#0a2d1a"}
    text_colors = {"Early": "#e74c3c", "Scaling": "#f39c12", "Mature": "#27ae60"}
    bg = colors.get(val, "#1a1a2e")
    tc = text_colors.get(val, "#ffffff")
    return f"background-color: {bg}; color: {tc}; font-weight: bold; border-radius: 4px;"


def hype_color(val):
    if val <= 3:
        return "background-color: #0a2d1a; color: #27ae60; font-weight: bold;"
    elif val <= 6:
        return "background-color: #3d2d0a; color: #f39c12; font-weight: bold;"
    return "background-color: #3d1a1a; color: #e74c3c; font-weight: bold;"


# ── Session State ─────────────────────────────────────────────
if "pipeline_run" not in st.session_state:
    st.session_state.pipeline_run = False
if "radar_data" not in st.session_state:
    st.session_state.radar_data = load_radar_data()
if "research_data" not in st.session_state:
    st.session_state.research_data = load_research_data()


# ── Sidebar ───────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 📡 Tech Radar")
    st.markdown("---")

    # API Status
    api_key = os.getenv("NVIDIA_API_KEY", "")
    if api_key and api_key != "nvapi-your-key-here":
        st.success("✅ NVIDIA API Key Set")
    else:
        st.warning("⚠️ No NVIDIA API Key\nUsing mock data for demo")

    st.markdown("---")
    st.markdown("### 🔧 Pipeline Options")

    skip_research = st.checkbox("Use cached research data", value=True,
                                help="Skip data fetching and use existing output/research_raw.json")
    skip_synthesis = st.checkbox("Use cached radar data", value=True,
                                 help="Skip NIM synthesis and use existing output/radar_output.json")

    st.markdown("---")

    if st.button("🚀 Run Pipeline", use_container_width=True):
        with st.spinner("Running agentic pipeline..."):
            try:
                from pipeline import run_pipeline
                excel_path, radar_output, research_output = run_pipeline(
                    skip_research=skip_research,
                    skip_synthesis=skip_synthesis,
                )
                st.session_state.pipeline_run = True
                st.session_state.radar_data = load_radar_data()
                st.session_state.research_data = load_research_data()
                st.success("✅ Pipeline complete!")
            except Exception as e:
                st.error(f"Pipeline error: {e}")

    st.markdown("---")

    # Download button
    excel_path = "output/emerging_tech_radar_2026.xlsx"
    if os.path.exists(excel_path):
        with open(excel_path, "rb") as f:
            st.download_button(
                label="⬇️ Download Excel Report",
                data=f.read(),
                file_name="emerging_tech_radar_2026.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True,
            )

    st.markdown("---")
    st.markdown(
        "<small style='color:#555'>Powered by NVIDIA NeMo Agent Toolkit + NIM<br>"
        "3 Agents · 3 Data Sources · 2026 Edition</small>",
        unsafe_allow_html=True,
    )


# ── Main Content ──────────────────────────────────────────────
radar_data = st.session_state.radar_data
research_data = st.session_state.research_data

# ── Header ────────────────────────────────────────────────────
col_logo, col_title = st.columns([1, 9])
with col_title:
    st.markdown('<div class="main-title">📡 2026 Emerging Tech Radar</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="subtitle">Agentic Intelligence for Strategic Technology Decision-Making | '
        'NVIDIA NeMo Agent Toolkit + NIM</div>',
        unsafe_allow_html=True,
    )

# ── Tabs ──────────────────────────────────────────────────────
tab_overview, tab_radar, tab_charts, tab_sources, tab_about = st.tabs([
    "🏠 Overview",
    "📋 Radar Table",
    "📊 Analytics",
    "🔗 Sources",
    "ℹ️ About",
])


# ── TAB 1: Overview ───────────────────────────────────────────
with tab_overview:
    if radar_data:
        entries = radar_data.get("entries", [])
        sources_count = research_data.get("total_sources", 0) if research_data else 0
        avg_hype = sum(e["hype_score"] for e in entries) / max(len(entries), 1)
        model_used = radar_data.get("model_used", "N/A")
        run_ts = radar_data.get("run_timestamp", "")[:16].replace("T", " ")

        # KPI Cards
        k1, k2, k3, k4, k5, k6 = st.columns(6)
        kpis = [
            (k1, len(entries), "Sub-Areas Tracked"),
            (k2, sources_count, "Sources Analyzed"),
            (k3, round(avg_hype, 1), "Avg Hype Score"),
            (k4, sum(1 for e in entries if e["maturity"] == "Early"), "Early-Stage Techs"),
            (k5, sum(1 for e in entries if e["hype_score"] > 7), "🔥 High-Hype Alerts"),
            (k6, sum(1 for e in entries if e["maturity"] == "Mature"), "Mature Techs"),
        ]
        for col, val, label in kpis:
            with col:
                st.markdown(
                    f'<div class="kpi-card"><div class="kpi-value">{val}</div>'
                    f'<div class="kpi-label">{label}</div></div>',
                    unsafe_allow_html=True,
                )

        st.markdown(f"""
        <br>
        <div style="color:#555; font-size:0.8rem">
          🤖 Model: {model_used} &nbsp;|&nbsp; 🕒 Last run: {run_ts} UTC
        </div>
        """, unsafe_allow_html=True)

        # Pipeline architecture diagram
        st.markdown('<div class="section-header">🔄 Agent Pipeline</div>', unsafe_allow_html=True)
        p1, p2, p3, p4, p5, p6, p7 = st.columns([3, 0.5, 3, 0.5, 3, 0.5, 3])
        with p1:
            st.markdown("""
            <div style="background:#0d1b2a; border:1px solid #1e3a5f; border-radius:10px; padding:1rem; text-align:center;">
            <div style="color:#76B900; font-size:1.5rem">📡</div>
            <div style="color:#76B900; font-weight:600; margin-top:0.3rem">Agent 1</div>
            <div style="color:#ccc; font-size:0.78rem">Research & Extraction</div>
            <hr style="border-color:#1e3a5f; margin:0.5rem 0">
            <div style="color:#888; font-size:0.72rem">arXiv · GitHub · Web Search<br>Parallel execution</div>
            </div>""", unsafe_allow_html=True)
        with p2:
            st.markdown('<div style="text-align:center; font-size:1.5rem; margin-top:2rem; color:#76B900">→</div>', unsafe_allow_html=True)
        with p3:
            st.markdown("""
            <div style="background:#0d1b2a; border:1px solid #1e3a5f; border-radius:10px; padding:1rem; text-align:center;">
            <div style="color:#76B900; font-size:1.5rem">🧠</div>
            <div style="color:#76B900; font-weight:600; margin-top:0.3rem">Agent 2</div>
            <div style="color:#ccc; font-size:0.78rem">Synthesis & Scoring</div>
            <hr style="border-color:#1e3a5f; margin:0.5rem 0">
            <div style="color:#888; font-size:0.72rem">NVIDIA NIM Inference<br>Hype scoring · Deduplication</div>
            </div>""", unsafe_allow_html=True)
        with p4:
            st.markdown('<div style="text-align:center; font-size:1.5rem; margin-top:2rem; color:#76B900">→</div>', unsafe_allow_html=True)
        with p5:
            st.markdown("""
            <div style="background:#0d1b2a; border:1px solid #1e3a5f; border-radius:10px; padding:1rem; text-align:center;">
            <div style="color:#76B900; font-size:1.5rem">📊</div>
            <div style="color:#76B900; font-weight:600; margin-top:0.3rem">Agent 3</div>
            <div style="color:#ccc; font-size:0.78rem">Dashboard Builder</div>
            <hr style="border-color:#1e3a5f; margin:0.5rem 0">
            <div style="color:#888; font-size:0.72rem">Excel workbook<br>4-sheet report</div>
            </div>""", unsafe_allow_html=True)
        with p6:
            st.markdown('<div style="text-align:center; font-size:1.5rem; margin-top:2rem; color:#76B900">→</div>', unsafe_allow_html=True)
        with p7:
            st.markdown("""
            <div style="background:#0a2d1a; border:1px solid #27ae60; border-radius:10px; padding:1rem; text-align:center;">
            <div style="color:#27ae60; font-size:1.5rem">✅</div>
            <div style="color:#27ae60; font-weight:600; margin-top:0.3rem">Output</div>
            <div style="color:#ccc; font-size:0.78rem">Interactive Dashboard</div>
            <hr style="border-color:#27ae60; margin:0.5rem 0">
            <div style="color:#888; font-size:0.72rem">Excel (.xlsx) + Streamlit<br>Decision-ready artifact</div>
            </div>""", unsafe_allow_html=True)

        # Quick preview table
        st.markdown('<div class="section-header">🎯 Top Insights Snapshot</div>', unsafe_allow_html=True)
        preview_entries = sorted(entries, key=lambda e: e["hype_score"])[:5]
        for e in preview_entries:
            mat = e["maturity"]
            mat_class = mat.lower()
            hype = e["hype_score"]
            hype_emoji = "🟢" if hype <= 3 else ("🟡" if hype <= 6 else "🔴")
            col_a, col_b, col_c, col_d = st.columns([3, 2, 1, 4])
            with col_a:
                st.markdown(f"**{e['sub_area']}**")
            with col_b:
                st.markdown(f"<span style='color:#888; font-size:0.85rem'>{e['category']}</span>", unsafe_allow_html=True)
            with col_c:
                st.markdown(f"<span class='maturity-badge {mat_class}'>{mat}</span>", unsafe_allow_html=True)
            with col_d:
                st.markdown(f"{hype_emoji} Hype {hype}/10 — _{e['hype_justification'][:80]}_")
    else:
        st.markdown("""
        <div style="text-align:center; padding:3rem; color:#555;">
        <div style="font-size:3rem">📡</div>
        <div style="font-size:1.2rem; margin:1rem 0; color:#76B900">No data yet</div>
        <div>Click <b>🚀 Run Pipeline</b> in the sidebar to start the agentic pipeline.</div>
        <br>
        <div style="font-size:0.85rem">
        The 3-agent system will fetch data from arXiv, GitHub, and Web Search,<br>
        then synthesize it into a scored tech radar using NVIDIA NIM.
        </div>
        </div>
        """, unsafe_allow_html=True)


# ── TAB 2: Radar Table ────────────────────────────────────────
with tab_radar:
    if radar_data:
        entries = radar_data.get("entries", [])
        df = radar_to_df(radar_data)

        # Filters
        f1, f2, f3 = st.columns(3)
        with f1:
            cats = ["All"] + sorted(df["Category"].unique().tolist())
            sel_cat = st.selectbox("Filter by Category", cats, key="table_cat")
        with f2:
            mats = ["All"] + sorted(df["Maturity"].unique().tolist())
            sel_mat = st.selectbox("Filter by Maturity", mats, key="table_mat")
        with f3:
            hype_range = st.slider("Hype Score Range", 1, 10, (1, 10), key="table_hype")

        filtered_df = df.copy()
        if sel_cat != "All":
            filtered_df = filtered_df[filtered_df["Category"] == sel_cat]
        if sel_mat != "All":
            filtered_df = filtered_df[filtered_df["Maturity"] == sel_mat]
        filtered_df = filtered_df[
            (filtered_df["Hype Score"] >= hype_range[0]) &
            (filtered_df["Hype Score"] <= hype_range[1])
        ]

        st.markdown(f"**{len(filtered_df)}** entries shown")

        # Display table
        display_cols = ["Sub-Area", "Category", "Maturity", "Hype Score", "Key Players",
                        "Opportunity Size", "Signal"]
        styled = (
            filtered_df[display_cols]
            .style
            .applymap(maturity_color, subset=["Maturity"])
            .applymap(hype_color, subset=["Hype Score"])
            .set_properties(**{"font-size": "12px"})
        )
        st.dataframe(styled, use_container_width=True, height=500)

        # Entry detail expander
        st.markdown('<div class="section-header">🔍 Entry Detail View</div>', unsafe_allow_html=True)
        selected_area = st.selectbox("Select a sub-area for full details:",
                                     filtered_df["Sub-Area"].tolist(), key="detail_select")
        if selected_area:
            entry = next((e for e in entries if e["sub_area"] == selected_area), None)
            if entry:
                d1, d2 = st.columns(2)
                with d1:
                    st.markdown(f"**Category:** {entry['category']}")
                    st.markdown(f"**Maturity:** {entry['maturity']}")
                    st.markdown(f"**Hype Score:** {entry['hype_score']}/10")
                    st.markdown(f"**Justification:** _{entry['hype_justification']}_")
                    st.markdown("**Key Players:**")
                    for p in entry["key_players"]:
                        st.markdown(f"  • {p}")
                with d2:
                    st.markdown(f"**Opportunity Size:** {entry['opportunity_size']}")
                    st.markdown("**Adoption Barriers:**")
                    for b in entry["barriers"]:
                        st.markdown(f"  • {b}")
                    st.markdown(f"**📌 Signal:** {entry['signal']}")
                    if entry.get("signal_url"):
                        st.markdown(f"[View Source]({entry['signal_url']})")
    else:
        st.info("Run the pipeline first to see radar data.")


# ── TAB 3: Analytics ─────────────────────────────────────────
with tab_charts:
    if radar_data:
        df = radar_to_df(radar_data)

        ch1, ch2 = st.columns(2)

        # Maturity Donut Chart
        with ch1:
            mat_counts = df["Maturity"].value_counts().reset_index()
            mat_counts.columns = ["Maturity", "Count"]
            colors = ["#e74c3c", "#f39c12", "#27ae60"]
            fig_mat = go.Figure(go.Pie(
                labels=mat_counts["Maturity"],
                values=mat_counts["Count"],
                hole=0.55,
                marker=dict(colors=colors, line=dict(color="#0a0a1a", width=2)),
            ))
            fig_mat.update_layout(
                title=dict(text="Maturity Distribution", font=dict(color="#76B900", size=15)),
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font=dict(color="#ccc"),
                legend=dict(font=dict(color="#ccc")),
                showlegend=True,
            )
            fig_mat.add_annotation(text=f"{len(df)}<br>Sub-Areas", x=0.5, y=0.5,
                                   font=dict(size=16, color="#76B900", family="Inter"),
                                   showarrow=False)
            st.plotly_chart(fig_mat, use_container_width=True)

        # Hype Score Bar Chart
        with ch2:
            fig_hype = px.bar(
                df.sort_values("Hype Score"),
                x="Hype Score",
                y="Sub-Area",
                orientation="h",
                color="Hype Score",
                color_continuous_scale=["#27ae60", "#f39c12", "#e74c3c"],
                range_color=[1, 10],
                title="Hype vs Reality Score by Sub-Area",
            )
            fig_hype.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font=dict(color="#ccc", family="Inter"),
                title_font=dict(color="#76B900", size=15),
                coloraxis_showscale=False,
                xaxis=dict(gridcolor="#1e3a5f"),
                yaxis=dict(gridcolor="rgba(0,0,0,0)", tickfont=dict(size=10)),
                margin=dict(l=10, r=10, t=40, b=10),
            )
            fig_hype.add_vline(x=5, line_dash="dash", line_color="#555",
                               annotation_text="Neutral", annotation_font_color="#555")
            st.plotly_chart(fig_hype, use_container_width=True)

        # Category × Maturity Heatmap
        st.markdown('<div class="section-header">📊 Category × Maturity Heatmap</div>', unsafe_allow_html=True)
        pivot = df.groupby(["Category", "Maturity"]).size().unstack(fill_value=0)
        fig_heat = px.imshow(
            pivot,
            title="Tech Sub-Areas by Category & Maturity",
            color_continuous_scale=["#0d1b2a", "#1e3a5f", "#76B900"],
            text_auto=True,
        )
        fig_heat.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#ccc", family="Inter"),
            title_font=dict(color="#76B900", size=15),
        )
        st.plotly_chart(fig_heat, use_container_width=True)

        # Opportunity scatter
        st.markdown('<div class="section-header">🎯 Hype Score vs Category Bubble</div>', unsafe_allow_html=True)
        mat_order = {"Early": 1, "Scaling": 2, "Mature": 3}
        df["Maturity Order"] = df["Maturity"].map(mat_order)
        fig_scat = px.scatter(
            df,
            x="Category",
            y="Hype Score",
            color="Maturity",
            size=[8]*len(df),
            hover_name="Sub-Area",
            hover_data={"Opportunity Size": True, "Key Players": True},
            color_discrete_map={"Early": "#e74c3c", "Scaling": "#f39c12", "Mature": "#27ae60"},
            title="Hype Score by Category and Maturity",
        )
        fig_scat.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#ccc", family="Inter"),
            title_font=dict(color="#76B900", size=15),
            xaxis=dict(gridcolor="#1e3a5f"),
            yaxis=dict(gridcolor="#1e3a5f", range=[0, 11]),
        )
        fig_scat.add_hline(y=7, line_dash="dot", line_color="#e74c3c",
                           annotation_text="High Hype Threshold", annotation_font_color="#e74c3c")
        st.plotly_chart(fig_scat, use_container_width=True)
    else:
        st.info("Run the pipeline first to see analytics.")


# ── TAB 4: Sources ────────────────────────────────────────────
with tab_sources:
    if research_data:
        items = research_data.get("items", [])
        total = research_data.get("total_sources", len(items))
        ts = research_data.get("run_timestamp", "")[:16].replace("T", " ")

        st.markdown(f"**{total} sources collected** · Last fetched: {ts} UTC")

        # Filter
        src_filter = st.selectbox("Filter by source type:", ["All", "ARXIV", "GITHUB", "WEB"], key="src_filter")
        cat_filter = st.selectbox("Filter by category:", ["All"] + sorted(set(i["category_hint"] for i in items)), key="cat_filter")

        filtered = items
        if src_filter != "All":
            filtered = [i for i in filtered if i["source_type"].upper() == src_filter]
        if cat_filter != "All":
            filtered = [i for i in filtered if i["category_hint"] == cat_filter]

        st.markdown(f"Showing **{len(filtered)}** sources")

        for item in filtered[:50]:
            src_emoji = {"arxiv": "📄", "github": "⭐", "web": "🌐"}.get(item["source_type"], "🔗")
            src_color = {"arxiv": "#8E44AD", "github": "#2C3E50", "web": "#2980B9"}.get(item["source_type"], "#555")

            with st.expander(f"{src_emoji} {item['title'][:80]}", expanded=False):
                c1, c2, c3 = st.columns([2, 2, 1])
                with c1:
                    st.markdown(f"**Source:** `{item['source_type'].upper()}`")
                    st.markdown(f"**Category:** {item['category_hint']}")
                with c2:
                    st.markdown(f"**Date:** {item['date']}")
                    if item.get("key_metric"):
                        st.markdown(f"**Metric:** {item['key_metric']}")
                with c3:
                    if item.get("url"):
                        st.markdown(f"[Open Source ↗]({item['url']})")
                st.markdown(f"> {item['excerpt'][:300]}")
    else:
        st.info("Run the pipeline first to see sources.")


# ── TAB 5: About ──────────────────────────────────────────────
with tab_about:
    st.markdown("""
    <div style="max-width:750px">
    
    ## 2026 Emerging Tech Radar
    ### India Agentic AI Hackathon Submission
    
    This system is a working prototype of an **agentic AI pipeline** that autonomously 
    builds a comprehensive, investment-grade technology radar — replacing 20-40 hours of 
    manual analyst work with tireless, parallel AI agents.
    
    ---
    
    ### 🤖 The 3 Agents
    
    | Agent | Role | Tools Used |
    |:---|:---|:---|
    | **Agent 1 — Research** | Parallel data extraction from 3 sources | arXiv API, GitHub REST API, DuckDuckGo/Tavily |
    | **Agent 2 — Synthesis** | LLM-powered scoring & structuring | NVIDIA NIM (Llama-3.1-70B-Instruct) |
    | **Agent 3 — Dashboard** | Excel workbook + Streamlit data prep | openpyxl, pandas |
    
    ### 📡 Data Sources
    - **arXiv**: Recent AI/ML papers (2025-2026) on agentic systems, multimodal, safety
    - **GitHub**: Repository stars, fork counts, recent activity — adoption signal proxy
    - **Web Search**: Market size estimates, analyst reports, benchmark news
    
    ### 🛠️ Tech Stack
    - **NVIDIA NeMo Agent Toolkit (NAT)**: Agent orchestration harness
    - **NVIDIA NIM**: High-performance LLM inference (hosted at integrate.api.nvidia.com)
    - **Pydantic v2**: Schema-enforced structured output from LLM
    - **Streamlit + Plotly**: Interactive dashboard UI
    - **openpyxl**: Professional Excel workbook generation
    
    ### 🔒 NemoClaw (Production Roadmap)
    In production, agents would run inside **NVIDIA NemoClaw / OpenShell sandboxes** with:
    - Network policies whitelisting only permitted domains
    - Sandboxed filesystem access
    - Managed inference routing
    
    ---
    
    ### 🚀 Quick Start
    ```bash
    # 1. Install dependencies
    pip install -r requirements.txt
    
    # 2. Configure API keys
    cp .env.example .env
    # Edit .env and add your NVIDIA_API_KEY
    
    # 3. Run pipeline
    python pipeline.py
    
    # 4. Launch dashboard
    streamlit run app.py
    ```
    </div>
    """, unsafe_allow_html=True)
