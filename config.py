import os
from dotenv import load_dotenv

load_dotenv()

# Emerging Tech Sub-Areas
SUB_AREAS = [
    {
        "id": "ai_agents",
        "name": "AI Agents",
        "description": "Autonomous software entities capable of perceiving their environment, making decisions, and taking actions to achieve specific goals."
    },
    {
        "id": "quantum_computing",
        "name": "Quantum Computing",
        "description": "Computation systems utilizing quantum-mechanical phenomena such as superposition and entanglement to solve complex problems."
    },
    {
        "id": "synthetic_biology",
        "name": "Synthetic Biology",
        "description": "Redesigning organisms for useful purposes by engineering them to have new abilities."
    }
]

# Companies mapped to each sub-area
COMPANIES = {
    "ai_agents": [
        {"name": "Microsoft Corporation", "ticker": "MSFT"},
        {"name": "Alphabet Inc.", "ticker": "GOOGL"}
    ],
    "quantum_computing": [
        {"name": "International Business Machines", "ticker": "IBM"},
        {"name": "IonQ, Inc.", "ticker": "IONQ"},
        {"name": "Rigetti Computing, Inc.", "ticker": "RGTI"}
    ],
    "synthetic_biology": [
        {"name": "Twist Bioscience Corporation", "ticker": "TWST"},
        {"name": "Ginkgo Bioworks Holdings, Inc.", "ticker": "DNA"},
        {"name": "Illumina, Inc.", "ticker": "ILMN"}
    ]
}

# API Keys and configuration placeholders read from environment variables
NEWSAPI_KEY = os.environ.get("NEWSAPI_KEY", "")
