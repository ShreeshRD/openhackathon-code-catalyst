"""Entry point: initialize the database, then run the full data pipeline.

Usage:
    .venv/bin/python main.py
"""

import data_store
from orchestrator import run_pipeline


def main():
    data_store.init_db()
    run_pipeline()


if __name__ == "__main__":
    main()
