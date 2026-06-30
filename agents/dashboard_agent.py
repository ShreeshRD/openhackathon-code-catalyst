"""
Agent 3: Dashboard Builder Agent
Generates the polished Excel workbook (emerging_tech_radar_2026.xlsx)
with 4 sheets: Main Radar, Trends & Signals, Sources & Raw Data, Executive Dashboard.
"""

import os
import json
import datetime
from typing import List

import pandas as pd
import openpyxl
from openpyxl.styles import (
    PatternFill, Font, Alignment, Border, Side, GradientFill
)
from openpyxl.utils import get_column_letter
from openpyxl.chart import BarChart, Reference
from openpyxl.chart.series import DataPoint
from openpyxl.chart import DoughnutChart
from dotenv import load_dotenv

load_dotenv()

from schemas.radar_schema import RadarOutput, ResearchOutput

# ── Color Palette ─────────────────────────────────────────────
NVIDIA_GREEN = "76B900"
DARK_BG = "1A1A2E"
MID_BG = "16213E"
ACCENT_BLUE = "0F3460"
WHITE = "FFFFFF"
LIGHT_GRAY = "F5F5F5"
DARK_TEXT = "1C1C1C"
YELLOW = "FFD700"
ORANGE = "FF6B35"
RED_SOFT = "E74C3C"

MATURITY_COLORS = {
    "Early": "E74C3C",       # Red
    "Scaling": "F39C12",     # Orange/Amber
    "Mature": "27AE60",      # Green
}

HYPE_COLORS = {
    range(1, 4): "27AE60",   # 1-3 = reality-grounded (green)
    range(4, 7): "F39C12",   # 4-6 = moderate hype (orange)
    range(7, 11): "E74C3C",  # 7-10 = high hype (red)
}


def _get_hype_color(score: int) -> str:
    if score <= 3:
        return "27AE60"
    elif score <= 6:
        return "F39C12"
    return "E74C3C"


def _fill(hex_color: str) -> PatternFill:
    return PatternFill(start_color=hex_color, end_color=hex_color, fill_type="solid")


def _font(bold=False, color=WHITE, size=10) -> Font:
    return Font(bold=bold, color=color, size=size, name="Calibri")


def _border() -> Border:
    thin = Side(style="thin", color="DDDDDD")
    return Border(left=thin, right=thin, top=thin, bottom=thin)


def _auto_width(ws, min_w=10, max_w=50):
    for col in ws.columns:
        max_len = 0
        col_letter = get_column_letter(col[0].column)
        for cell in col:
            try:
                if cell.value:
                    max_len = max(max_len, len(str(cell.value)))
            except Exception:
                pass
        ws.column_dimensions[col_letter].width = min(max(max_len + 2, min_w), max_w)


# ── Sheet 1: Main Radar ───────────────────────────────────────
def build_main_radar_sheet(ws, entries):
    # Header row
    headers = [
        "Sub-Area", "Category", "Maturity", "Key Players",
        "Hype Score", "Hype Justification", "Adoption Barriers",
        "Opportunity Size", "Signal (2025-2026)", "Source URL"
    ]

    # Title row
    ws.merge_cells("A1:J1")
    title_cell = ws["A1"]
    title_cell.value = "2026 Emerging Technology Radar — Main Radar"
    title_cell.fill = _fill(DARK_BG)
    title_cell.font = Font(bold=True, color=NVIDIA_GREEN, size=14, name="Calibri")
    title_cell.alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[1].height = 30

    # Timestamp
    ws.merge_cells("A2:J2")
    ts_cell = ws["A2"]
    ts_cell.value = f"Generated: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M UTC')}"
    ts_cell.fill = _fill(MID_BG)
    ts_cell.font = Font(color="AAAAAA", size=9, italic=True, name="Calibri")
    ts_cell.alignment = Alignment(horizontal="center")
    ws.row_dimensions[2].height = 16

    # Column headers
    for col_idx, header in enumerate(headers, 1):
        cell = ws.cell(row=3, column=col_idx, value=header)
        cell.fill = _fill(NVIDIA_GREEN)
        cell.font = Font(bold=True, color=WHITE, size=10, name="Calibri")
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = _border()
    ws.row_dimensions[3].height = 20

    # Data rows
    for row_idx, entry in enumerate(entries, 4):
        row_fill_color = LIGHT_GRAY if row_idx % 2 == 0 else WHITE
        players_str = ", ".join(entry.key_players)
        barriers_str = "\n• ".join([""] + entry.barriers).strip()

        values = [
            entry.sub_area,
            entry.category.value,
            entry.maturity.value,
            players_str,
            entry.hype_score,
            entry.hype_justification,
            barriers_str,
            entry.opportunity_size,
            entry.signal,
            entry.signal_url or "",
        ]

        for col_idx, value in enumerate(values, 1):
            cell = ws.cell(row=row_idx, column=col_idx, value=value)
            cell.fill = _fill(row_fill_color)
            cell.font = Font(color=DARK_TEXT, size=9, name="Calibri")
            cell.alignment = Alignment(
                horizontal="left", vertical="top", wrap_text=True
            )
            cell.border = _border()

            # Maturity color badge (col 3)
            if col_idx == 3:
                mat_color = MATURITY_COLORS.get(entry.maturity.value, "888888")
                cell.fill = _fill(mat_color)
                cell.font = Font(bold=True, color=WHITE, size=9, name="Calibri")
                cell.alignment = Alignment(horizontal="center", vertical="center")

            # Hype score color (col 5)
            if col_idx == 5:
                hype_color = _get_hype_color(entry.hype_score)
                cell.fill = _fill(hype_color)
                cell.font = Font(bold=True, color=WHITE, size=10, name="Calibri")
                cell.alignment = Alignment(horizontal="center", vertical="center")

        ws.row_dimensions[row_idx].height = 40

    # Freeze header rows
    ws.freeze_panes = "A4"
    _auto_width(ws)
    ws.column_dimensions["A"].width = 28
    ws.column_dimensions["B"].width = 22
    ws.column_dimensions["F"].width = 35
    ws.column_dimensions["G"].width = 30
    ws.column_dimensions["I"].width = 45
    ws.column_dimensions["J"].width = 40


# ── Sheet 2: Trends & Signals ─────────────────────────────────
def build_trends_sheet(ws, entries):
    ws.merge_cells("A1:E1")
    cell = ws["A1"]
    cell.value = "Trends & Signals — Category Heatmap"
    cell.fill = _fill(DARK_BG)
    cell.font = Font(bold=True, color=NVIDIA_GREEN, size=13, name="Calibri")
    cell.alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[1].height = 28

    headers = ["Category", "Sub-Areas Count", "Avg Hype Score", "Maturity Mix", "Top Signal"]
    for col_idx, h in enumerate(headers, 1):
        cell = ws.cell(row=2, column=col_idx, value=h)
        cell.fill = _fill(ACCENT_BLUE)
        cell.font = Font(bold=True, color=WHITE, size=10, name="Calibri")
        cell.alignment = Alignment(horizontal="center", vertical="center")
        cell.border = _border()

    # Group by category
    from collections import defaultdict
    cat_groups = defaultdict(list)
    for e in entries:
        cat_groups[e.category.value].append(e)

    row = 3
    for cat, cat_entries in cat_groups.items():
        avg_hype = sum(e.hype_score for e in cat_entries) / len(cat_entries)
        maturity_counts = {}
        for e in cat_entries:
            maturity_counts[e.maturity.value] = maturity_counts.get(e.maturity.value, 0) + 1
        maturity_str = " | ".join(f"{k}:{v}" for k, v in maturity_counts.items())
        top_signal = cat_entries[0].signal[:100] if cat_entries else ""

        row_values = [cat, len(cat_entries), round(avg_hype, 1), maturity_str, top_signal]
        fill_color = LIGHT_GRAY if row % 2 == 0 else WHITE
        for col_idx, val in enumerate(row_values, 1):
            cell = ws.cell(row=row, column=col_idx, value=val)
            cell.fill = _fill(fill_color)
            cell.font = Font(color=DARK_TEXT, size=9, name="Calibri")
            cell.border = _border()
            cell.alignment = Alignment(wrap_text=True, vertical="top")

            # Color avg hype score
            if col_idx == 3:
                hc = _get_hype_color(int(avg_hype))
                cell.fill = _fill(hc)
                cell.font = Font(bold=True, color=WHITE, size=9, name="Calibri")
                cell.alignment = Alignment(horizontal="center")
        ws.row_dimensions[row].height = 30
        row += 1

    _auto_width(ws)
    ws.freeze_panes = "A3"


# ── Sheet 3: Sources & Raw Data ───────────────────────────────
def build_sources_sheet(ws, research_output: ResearchOutput):
    ws.merge_cells("A1:F1")
    cell = ws["A1"]
    cell.value = f"Sources & Raw Data — {research_output.total_sources} items collected"
    cell.fill = _fill(DARK_BG)
    cell.font = Font(bold=True, color=NVIDIA_GREEN, size=13, name="Calibri")
    cell.alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[1].height = 28

    headers = ["#", "Source Type", "Category", "Title", "Date", "URL", "Excerpt", "Key Metric"]
    for col_idx, h in enumerate(headers, 1):
        cell = ws.cell(row=2, column=col_idx, value=h)
        cell.fill = _fill(ACCENT_BLUE)
        cell.font = Font(bold=True, color=WHITE, size=9, name="Calibri")
        cell.border = _border()
        cell.alignment = Alignment(horizontal="center")

    for row_idx, item in enumerate(research_output.items, 3):
        fill_color = LIGHT_GRAY if row_idx % 2 == 0 else WHITE
        values = [
            row_idx - 2,
            item.source_type.upper(),
            item.category_hint,
            item.title[:100],
            item.date,
            item.url,
            item.excerpt[:200],
            item.key_metric or "",
        ]
        for col_idx, val in enumerate(values, 1):
            cell = ws.cell(row=row_idx, column=col_idx, value=val)
            cell.fill = _fill(fill_color)
            cell.font = Font(color=DARK_TEXT, size=8, name="Calibri")
            cell.border = _border()
            cell.alignment = Alignment(wrap_text=True, vertical="top")

            # Source type badge
            if col_idx == 2:
                src_colors = {"ARXIV": "8E44AD", "GITHUB": "2C3E50", "WEB": "2980B9"}
                c = src_colors.get(str(val), "888888")
                cell.fill = _fill(c)
                cell.font = Font(bold=True, color=WHITE, size=8, name="Calibri")
                cell.alignment = Alignment(horizontal="center")

        ws.row_dimensions[row_idx].height = 35

    ws.freeze_panes = "A3"
    _auto_width(ws, min_w=8, max_w=60)
    ws.column_dimensions["A"].width = 5


# ── Sheet 4: Executive Dashboard ─────────────────────────────
def build_executive_sheet(ws, entries, research_output: ResearchOutput):
    ws.merge_cells("A1:H1")
    cell = ws["A1"]
    cell.value = "EXECUTIVE DASHBOARD — 2026 Emerging Tech Radar"
    cell.fill = _fill(DARK_BG)
    cell.font = Font(bold=True, color=NVIDIA_GREEN, size=15, name="Calibri")
    cell.alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[1].height = 36

    # KPI Cards row
    kpis = [
        ("Tech Sub-Areas Tracked", len(entries)),
        ("Sources Analyzed", research_output.total_sources),
        ("Avg Hype Score", round(sum(e.hype_score for e in entries) / max(len(entries), 1), 1)),
        ("Early-Stage Techs", sum(1 for e in entries if e.maturity.value == "Early")),
        ("High-Hype Alerts (>7)", sum(1 for e in entries if e.hype_score > 7)),
        ("Mature Techs", sum(1 for e in entries if e.maturity.value == "Mature")),
    ]

    for kpi_idx, (label, value) in enumerate(kpis):
        col = kpi_idx + 1
        ws.merge_cells(start_row=3, start_column=col, end_row=3, end_column=col)
        ws.merge_cells(start_row=4, start_column=col, end_row=4, end_column=col)

        label_cell = ws.cell(row=3, column=col, value=label)
        label_cell.fill = _fill(ACCENT_BLUE)
        label_cell.font = Font(bold=False, color="AAAAAA", size=8, name="Calibri")
        label_cell.alignment = Alignment(horizontal="center", vertical="bottom")
        ws.row_dimensions[3].height = 18

        val_cell = ws.cell(row=4, column=col, value=value)
        val_cell.fill = _fill(MID_BG)
        val_cell.font = Font(bold=True, color=NVIDIA_GREEN, size=20, name="Calibri")
        val_cell.alignment = Alignment(horizontal="center", vertical="center")
        ws.row_dimensions[4].height = 36

    # Maturity distribution data for chart
    ws["A7"] = "Maturity"
    ws["B7"] = "Count"
    ws["A7"].font = Font(bold=True, color=DARK_TEXT, name="Calibri")
    ws["B7"].font = Font(bold=True, color=DARK_TEXT, name="Calibri")

    maturity_counts = {"Early": 0, "Scaling": 0, "Mature": 0}
    for e in entries:
        maturity_counts[e.maturity.value] += 1

    row = 8
    for mat, count in maturity_counts.items():
        ws.cell(row=row, column=1, value=mat)
        ws.cell(row=row, column=2, value=count)
        row += 1

    # Hype score distribution
    ws["D7"] = "Hype Range"
    ws["E7"] = "Count"
    ws["D7"].font = Font(bold=True, color=DARK_TEXT, name="Calibri")
    ws["E7"].font = Font(bold=True, color=DARK_TEXT, name="Calibri")
    hype_buckets = {"Low (1-3)": 0, "Medium (4-6)": 0, "High (7-10)": 0}
    for e in entries:
        if e.hype_score <= 3:
            hype_buckets["Low (1-3)"] += 1
        elif e.hype_score <= 6:
            hype_buckets["Medium (4-6)"] += 1
        else:
            hype_buckets["High (7-10)"] += 1
    row2 = 8
    for bucket, count in hype_buckets.items():
        ws.cell(row=row2, column=4, value=bucket)
        ws.cell(row=row2, column=5, value=count)
        row2 += 1

    # BarChart: Maturity Distribution
    bar_chart = BarChart()
    bar_chart.type = "col"
    bar_chart.title = "Maturity Distribution"
    bar_chart.y_axis.title = "Count"
    bar_chart.x_axis.title = "Maturity Level"
    bar_chart.width = 14
    bar_chart.height = 10
    data_ref = Reference(ws, min_col=2, min_row=7, max_row=10)
    cats_ref = Reference(ws, min_col=1, min_row=8, max_row=10)
    bar_chart.add_data(data_ref, titles_from_data=True)
    bar_chart.set_categories(cats_ref)
    bar_chart.shape = 4
    ws.add_chart(bar_chart, "A12")

    # Hype BarChart
    hype_chart = BarChart()
    hype_chart.type = "col"
    hype_chart.title = "Hype Score Distribution"
    hype_chart.y_axis.title = "Count"
    hype_chart.width = 14
    hype_chart.height = 10
    data_ref2 = Reference(ws, min_col=5, min_row=7, max_row=10)
    cats_ref2 = Reference(ws, min_col=4, min_row=8, max_row=10)
    hype_chart.add_data(data_ref2, titles_from_data=True)
    hype_chart.set_categories(cats_ref2)
    ws.add_chart(hype_chart, "E12")

    # Top 5 Opportunities table
    ws["A30"] = "Top Opportunities by Opportunity Size"
    ws["A30"].font = Font(bold=True, size=11, color=DARK_BG, name="Calibri")

    opp_headers = ["Sub-Area", "Category", "Maturity", "Opportunity"]
    for col_idx, h in enumerate(opp_headers, 1):
        cell = ws.cell(row=31, column=col_idx, value=h)
        cell.fill = _fill(NVIDIA_GREEN)
        cell.font = Font(bold=True, color=WHITE, size=9, name="Calibri")
        cell.border = _border()

    sorted_entries = sorted(entries, key=lambda e: e.hype_score)[:8]
    for row_idx, entry in enumerate(sorted_entries, 32):
        fill_color = LIGHT_GRAY if row_idx % 2 == 0 else WHITE
        vals = [entry.sub_area, entry.category.value, entry.maturity.value, entry.opportunity_size]
        for col_idx, val in enumerate(vals, 1):
            cell = ws.cell(row=row_idx, column=col_idx, value=val)
            cell.fill = _fill(fill_color)
            cell.font = Font(color=DARK_TEXT, size=9, name="Calibri")
            cell.border = _border()
            cell.alignment = Alignment(wrap_text=True)

    _auto_width(ws, min_w=12, max_w=45)


# ── Main Dashboard Builder ────────────────────────────────────
def run_dashboard_agent(
    radar_output: RadarOutput,
    research_output: ResearchOutput,
    output_path: str = "output/emerging_tech_radar_2026.xlsx",
) -> str:
    """
    Agent 3 main entrypoint.
    Generates the polished 4-sheet Excel workbook.
    """
    print("\n" + "="*60)
    print("AGENT 3: DASHBOARD BUILDER")
    print("="*60)
    print(f"Building Excel workbook with {len(radar_output.entries)} entries...")

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    wb = openpyxl.Workbook()
    wb.remove(wb.active)  # remove default sheet

    # Sheet 1: Main Radar
    ws_radar = wb.create_sheet("Main Radar")
    ws_radar.sheet_view.showGridLines = False
    build_main_radar_sheet(ws_radar, radar_output.entries)
    print("  ✓ Sheet 1: Main Radar")

    # Sheet 2: Trends & Signals
    ws_trends = wb.create_sheet("Trends & Signals")
    ws_trends.sheet_view.showGridLines = False
    build_trends_sheet(ws_trends, radar_output.entries)
    print("  ✓ Sheet 2: Trends & Signals")

    # Sheet 3: Sources & Raw Data
    ws_sources = wb.create_sheet("Sources & Raw Data")
    ws_sources.sheet_view.showGridLines = False
    build_sources_sheet(ws_sources, research_output)
    print("  ✓ Sheet 3: Sources & Raw Data")

    # Sheet 4: Executive Dashboard
    ws_exec = wb.create_sheet("Executive Dashboard", 0)  # put first
    ws_exec.sheet_view.showGridLines = False
    build_executive_sheet(ws_exec, radar_output.entries, research_output)
    print("  ✓ Sheet 4: Executive Dashboard")

    wb.save(output_path)
    print(f"\n[Agent 3] Excel saved to: {output_path}")
    return output_path


if __name__ == "__main__":
    with open("output/radar_output.json") as f:
        radar_data = json.load(f)
    with open("output/research_raw.json") as f:
        research_data = json.load(f)

    radar = RadarOutput(**radar_data)
    research = ResearchOutput(**research_data)
    path = run_dashboard_agent(radar, research)
    print(f"\nDone! Open: {path}")
