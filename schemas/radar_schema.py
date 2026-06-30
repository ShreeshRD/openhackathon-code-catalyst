"""
Pydantic schemas for the Emerging Tech Radar data models.
Used by all three agents to ensure consistent structured output.
"""

from pydantic import BaseModel, Field
from typing import List, Optional
from enum import Enum


class MaturityLevel(str, Enum):
    EARLY = "Early"
    SCALING = "Scaling"
    MATURE = "Mature"


class TechCategory(str, Enum):
    AGENTIC_AI = "Agentic AI"
    MULTIMODAL = "Multimodal Systems"
    AUTONOMOUS_WORKFLOWS = "Autonomous Workflows"
    GOVERNANCE_SAFETY = "Governance & Safety"
    EDGE_ON_DEVICE = "Edge / On-Device AI"


class RawResearchItem(BaseModel):
    """Raw data item produced by Agent 1 (Research Agent)."""
    source_type: str = Field(description="arxiv | github | web")
    url: str
    title: str
    date: str = Field(description="Publication or retrieval date (YYYY-MM-DD)")
    excerpt: str = Field(description="Key quote or summary (max 300 chars)")
    category_hint: str = Field(description="Rough tech category this belongs to")
    key_metric: Optional[str] = Field(
        None, description="Stars, citations, benchmark score, market size, etc."
    )


class RadarEntry(BaseModel):
    """Fully scored radar entry produced by Agent 2 (Synthesis Agent)."""
    sub_area: str = Field(description="Name of the technology sub-area")
    category: TechCategory
    maturity: MaturityLevel
    key_players: List[str] = Field(
        description="Top 3-5 frameworks, companies, or projects"
    )
    hype_score: int = Field(ge=1, le=10, description="Hype vs Reality score (1=all reality, 10=all hype)")
    hype_justification: str = Field(description="One sentence justification for the hype score")
    barriers: List[str] = Field(
        description="2-3 adoption barriers"
    )
    opportunity_size: str = Field(
        description="Qualitative or quantitative market opportunity estimate"
    )
    signal: str = Field(
        description="One verifiable 2025-2026 signal (news, paper, benchmark)"
    )
    signal_url: Optional[str] = Field(None, description="URL to the signal source")


class ResearchOutput(BaseModel):
    """Complete output from Agent 1."""
    items: List[RawResearchItem]
    total_sources: int
    run_timestamp: str


class RadarOutput(BaseModel):
    """Complete output from Agent 2."""
    entries: List[RadarEntry]
    run_timestamp: str
    model_used: str
