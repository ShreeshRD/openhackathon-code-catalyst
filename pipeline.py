"""
Pipeline Orchestrator
Runs all 3 agents in sequence:
  Agent 1 → Research & Extraction (parallel data fetching)
  Agent 2 → Synthesis & Scoring  (NIM LLM analysis)
  Agent 3 → Dashboard Builder    (Excel + data prep)
"""

import os
import json
import time
import argparse
from dotenv import load_dotenv

load_dotenv()

from agents.research_agent import run_research_agent, save_research_output
from agents.synthesis_agent import run_synthesis_agent, save_radar_output
from agents.dashboard_agent import run_dashboard_agent
from schemas.radar_schema import ResearchOutput, RadarOutput


def run_pipeline(
    skip_research: bool = False,
    skip_synthesis: bool = False,
    output_dir: str = "output",
):
    """
    Full 3-agent pipeline.
    
    Args:
        skip_research: If True, load cached research_raw.json (saves API calls during dev)
        skip_synthesis: If True, load cached radar_output.json (saves NIM tokens during dev)
        output_dir: Directory for all output files
    """
    os.makedirs(output_dir, exist_ok=True)
    research_path = f"{output_dir}/research_raw.json"
    radar_path = f"{output_dir}/radar_output.json"
    excel_path = f"{output_dir}/emerging_tech_radar_2026.xlsx"

    total_start = time.time()

    print("\n" + "🚀 " + "="*58)
    print("  2026 EMERGING TECH RADAR — AGENTIC PIPELINE")
    print("="*60)

    # ── Agent 1: Research ──────────────────────────────────────
    if skip_research and os.path.exists(research_path):
        print("\n[Pipeline] Loading cached research (--skip-research)")
        with open(research_path) as f:
            research_output = ResearchOutput(**json.load(f))
        print(f"  Loaded {research_output.total_sources} raw items from cache")
    else:
        t0 = time.time()
        research_output = run_research_agent()
        save_research_output(research_output, research_path)
        print(f"\n[Pipeline] Agent 1 done in {time.time()-t0:.1f}s")

    # ── Agent 2: Synthesis ─────────────────────────────────────
    if not os.getenv("NVIDIA_API_KEY") or os.getenv("NVIDIA_API_KEY") == "nvapi-your-key-here":
        print("\n⚠️  WARNING: NVIDIA_API_KEY not set in .env")
        print("   Agent 2 (synthesis) will be skipped.")
        print("   To get a free key: https://build.nvidia.com")
        print("   Loading fallback mock data for demo...")
        radar_output = _load_or_create_mock_radar(research_output, radar_path)
    elif skip_synthesis and os.path.exists(radar_path):
        print("\n[Pipeline] Loading cached radar (--skip-synthesis)")
        with open(radar_path) as f:
            radar_output = RadarOutput(**json.load(f))
        print(f"  Loaded {len(radar_output.entries)} entries from cache")
    else:
        t0 = time.time()
        radar_output = run_synthesis_agent(research_output)
        save_radar_output(radar_output, radar_path)
        print(f"\n[Pipeline] Agent 2 done in {time.time()-t0:.1f}s")

    # ── Agent 3: Dashboard ─────────────────────────────────────
    t0 = time.time()
    excel_path = run_dashboard_agent(radar_output, research_output, excel_path)
    print(f"\n[Pipeline] Agent 3 done in {time.time()-t0:.1f}s")

    total_time = time.time() - total_start
    print("\n" + "="*60)
    print(f"✅ Pipeline complete in {total_time:.1f}s")
    print(f"   📊 Excel: {excel_path}")
    print(f"   📁 Raw data: {research_path}")
    print(f"   🧠 Radar JSON: {radar_path}")
    print("="*60 + "\n")

    return excel_path, radar_output, research_output


def _load_or_create_mock_radar(research_output: ResearchOutput, path: str) -> RadarOutput:
    """Create mock radar data for demo when NIM API key is not set."""
    import datetime
    from schemas.radar_schema import RadarEntry, TechCategory, MaturityLevel

    if os.path.exists(path):
        with open(path) as f:
            return RadarOutput(**json.load(f))

    mock_entries = [
        RadarEntry(
            sub_area="Agentic AI Orchestration",
            category=TechCategory.AGENTIC_AI,
            maturity=MaturityLevel.SCALING,
            key_players=["LangGraph", "CrewAI", "AutoGen", "NVIDIA NAT"],
            hype_score=7,
            hype_justification="High media buzz, growing enterprise pilots, but production deployments still limited",
            barriers=["Hallucination in long-horizon tasks", "Security sandboxing complexity", "Token cost at scale"],
            opportunity_size="$47B by 2030 (projected, multiple analyst estimates)",
            signal="METR task horizon doubling every ~4 months as of early 2026",
            signal_url="https://metr.org/blog",
        ),
        RadarEntry(
            sub_area="Multi-Agent Collaboration",
            category=TechCategory.AGENTIC_AI,
            maturity=MaturityLevel.EARLY,
            key_players=["AutoGen", "CrewAI", "LangGraph Multi-Agent", "NVIDIA Blueprints"],
            hype_score=8,
            hype_justification="Research-heavy, very few production-grade multi-agent systems deployed",
            barriers=["Agent coordination overhead", "Debugging agent-to-agent interactions", "Consensus failure modes"],
            opportunity_size="Large — enables parallelized research and complex task decomposition",
            signal="NVIDIA AI-Q Blueprint for multi-agent research launched Q1 2026",
            signal_url="https://build.nvidia.com",
        ),
        RadarEntry(
            sub_area="AI Coding Agents",
            category=TechCategory.AGENTIC_AI,
            maturity=MaturityLevel.SCALING,
            key_players=["GitHub Copilot Workspace", "Devin (Cognition AI)", "SWE-agent", "Cursor"],
            hype_score=6,
            hype_justification="Concrete productivity gains measured, SWE-Bench scores improving rapidly",
            barriers=["Complex codebase navigation", "Test environment access", "Enterprise security review"],
            opportunity_size="$14B developer tools market transformation by 2027",
            signal="SWE-Bench Verified: best agents hit >50% resolution in 2026",
            signal_url="https://swe-bench.github.io",
        ),
        RadarEntry(
            sub_area="Vision-Language Models",
            category=TechCategory.MULTIMODAL,
            maturity=MaturityLevel.MATURE,
            key_players=["GPT-4o", "Claude 3.5 Sonnet", "Gemini 1.5 Pro", "LLaVA", "Qwen-VL"],
            hype_score=4,
            hype_justification="Rapidly maturing, broad enterprise adoption, benchmarks improving steadily",
            barriers=["Video understanding latency", "Hallucination in fine-grained image details", "Cost per token"],
            opportunity_size="$30B+ integrated into enterprise applications by 2028",
            signal="GPT-4o achieves human-level performance on multiple vision benchmarks (2025)",
            signal_url="https://openai.com/research",
        ),
        RadarEntry(
            sub_area="Multimodal RAG",
            category=TechCategory.MULTIMODAL,
            maturity=MaturityLevel.SCALING,
            key_players=["LlamaIndex", "LangChain", "Weaviate", "NVIDIA NIM Retrieval"],
            hype_score=5,
            hype_justification="Strong practical use cases, growing toolkit support, deployment increasing",
            barriers=["PDF/image parsing quality", "Multi-modal embedding alignment", "Storage costs"],
            opportunity_size="$8B RAG market by 2026 (GrandView Research)",
            signal="NVIDIA NIM microservices for document retrieval and embeddings (2025)",
            signal_url="https://build.nvidia.com",
        ),
        RadarEntry(
            sub_area="Computer Use / Desktop Automation",
            category=TechCategory.AUTONOMOUS_WORKFLOWS,
            maturity=MaturityLevel.EARLY,
            key_players=["Anthropic Computer Use", "OpenAI Operator", "Microsoft UFO", "UiPath AI"],
            hype_score=9,
            hype_justification="Early prototypes impressive but error rates too high for unsupervised production use",
            barriers=["Reliability on diverse UI layouts", "Security risk of screen access", "Latency per action"],
            opportunity_size="$22B RPA market being disrupted — large TAM",
            signal="Anthropic Computer Use API released Oct 2024, widespread prototyping in 2025",
            signal_url="https://www.anthropic.com/news/3-5-models-and-computer-use",
        ),
        RadarEntry(
            sub_area="LLM Guardrails & Safety Rails",
            category=TechCategory.GOVERNANCE_SAFETY,
            maturity=MaturityLevel.SCALING,
            key_players=["NVIDIA NeMo Guardrails", "LlamaGuard", "Llama-Guard-2", "Azure AI Content Safety"],
            hype_score=3,
            hype_justification="Enterprise necessity, not hype — adoption driven by compliance requirements",
            barriers=["Latency overhead", "False positive rates", "Coverage gaps in non-English content"],
            opportunity_size="$4.5B AI safety tools market by 2027",
            signal="EU AI Act compliance deadline driving rapid enterprise guardrail adoption (2025-2026)",
            signal_url="https://digital-strategy.ec.europa.eu/en/policies/regulatory-framework-ai",
        ),
        RadarEntry(
            sub_area="On-Device LLM Inference",
            category=TechCategory.EDGE_ON_DEVICE,
            maturity=MaturityLevel.SCALING,
            key_players=["Apple Intelligence", "Qualcomm AI Hub", "MediaTek NeuroPilot", "ONNX Runtime"],
            hype_score=5,
            hype_justification="Real shipping products (Apple, Samsung), genuine privacy advantages, rapidly improving",
            barriers=["Model size constraints", "Battery impact", "Fragmented hardware ecosystem"],
            opportunity_size="$15B on-device AI chip market by 2028 (IDC)",
            signal="Apple Intelligence ships 3B parameter on-device model in iPhone 16 (2024)",
            signal_url="https://apple.com/apple-intelligence",
        ),
    ]

    radar = RadarOutput(
        entries=mock_entries,
        run_timestamp=datetime.datetime.now().isoformat(),
        model_used="mock-data (set NVIDIA_API_KEY for real synthesis)",
    )

    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        json.dump(radar.model_dump(), f, indent=2)
    print(f"  Mock radar saved to: {path}")
    return radar


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run Emerging Tech Radar pipeline")
    parser.add_argument("--skip-research", action="store_true",
                        help="Use cached research_raw.json instead of fetching new data")
    parser.add_argument("--skip-synthesis", action="store_true",
                        help="Use cached radar_output.json instead of calling NIM")
    parser.add_argument("--output-dir", default="output",
                        help="Directory for output files (default: output/)")
    args = parser.parse_args()

    run_pipeline(
        skip_research=args.skip_research,
        skip_synthesis=args.skip_synthesis,
        output_dir=args.output_dir,
    )
