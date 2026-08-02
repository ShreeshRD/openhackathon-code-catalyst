# DOX framework

- DOX is highly performant AGENTS.md hierarchy installed here
- Agent must follow DOX instructions across any edits

## Core Contract

- AGENTS.md files are binding work contracts for their subtrees
- Work products, source materials, instructions, records, assets, and durable docs must stay understandable from the nearest applicable AGENTS.md plus every parent AGENTS.md above it

## Read Before Editing

1. Read the root AGENTS.md
2. Identify every file or folder you expect to touch
3. Walk from the repository root to each target path
4. Read every AGENTS.md found along each route
5. If a parent AGENTS.md lists a child AGENTS.md whose scope contains the path, read that child and continue from there
6. Use the nearest AGENTS.md as the local contract and parent docs for repo-wide rules
7. If docs conflict, the closer doc controls local work details, but no child doc may weaken DOX

Do not rely on memory. Re-read the applicable DOX chain in the current session before editing.

## Update After Editing

Every meaningful change requires a DOX pass before the task is done.

Update the closest owning AGENTS.md when a change affects:

- purpose, scope, ownership, or responsibilities
- durable structure, contracts, workflows, or operating rules
- required inputs, outputs, permissions, constraints, side effects, or artifacts
- user preferences about behavior, communication, process, organization, or quality
- AGENTS.md creation, deletion, move, rename, or index contents

Update parent docs when parent-level structure, ownership, workflow, or child index changes. Update child docs when parent changes alter local rules. Remove stale or contradictory text immediately. Small edits that do not change behavior or contracts may leave docs unchanged, but the DOX pass still must happen.

## Hierarchy

- Root AGENTS.md is the DOX rail: project-wide instructions, global preferences, durable workflow rules, and the top-level Child DOX Index
- Child AGENTS.md files own domain-specific instructions and their own Child DOX Index
- Each parent explains what its direct children cover and what stays owned by the parent
- The closer a doc is to the work, the more specific and practical it must be

## Child Doc Shape

- Create a child AGENTS.md when a folder becomes a durable boundary with its own purpose, rules, responsibilities, workflow, materials, or quality standards
- Work Guidance must reflect the current standards of the project or user instructions; if there are no specific standards or instructions yet, leave it empty
- Verification must reflect an existing check; if no verification framework exists yet, leave it empty and update it when one exists

Default section order:
- Purpose
- Ownership
- Local Contracts
- Work Guidance
- Verification
- Child DOX Index

## Style

- Keep docs concise, current, and operational
- Document stable contracts, not diary entries
- Put broad rules in parent docs and concrete details in child docs
- Prefer direct bullets with explicit names
- Do not duplicate rules across many files unless each scope needs a local version
- Delete stale notes instead of explaining history
- Trim obvious statements, repeated rules, misplaced detail, and warnings for risks that no longer exist

## Closeout

1. Re-check changed paths against the DOX chain
2. Update nearest owning docs and any affected parents or children
3. Refresh every affected Child DOX Index
4. Remove stale or contradictory text
5. Run existing verification when relevant
6. Report any docs intentionally left unchanged and why

## User Preferences

When the user requests a durable behavior change, record it here or in the relevant child AGENTS.md

## Project Contracts

Durable repo-wide rules for **Emerging Tech Radar** (pipeline + dashboard). BUILD_PLAN.md records the original build tasks; these rules outlive them.

- **Signal language:** never use buy/sell/suggested/risky-as-a-verdict language in code, strings, or UI. Use `momentum` (`elevated`/`stable`/`declining`), `attention_score` (0-100), and `risk_indicators` (list of short strings). Every signal carries a `source_url` and a short `explanation`.
- **No fabrication:** if a live API call fails or is rate-limited, never invent plausible-looking real data. Return clearly-labeled placeholder content with `is_mock=True` (or an empty list) and log the failure.
- **Raw item shape** (all sources): `{"headline", "summary", "source_url", "source_name", "fetched_at", "is_mock"}`.
- **Signal shape:** `{"company_id", "momentum", "attention_score", "risk_indicators", "explanation", "source_url", "generated_at"}`.
- **Persistence:** SQLite via `data_store.py` (default DB `radar.db`). Pipeline re-runs are idempotent: transient rows (`signals`, `stock_snapshots`, `news_items`) are cleared and seeds re-inserted.
- **Dashboard:** `dashboard.py` reads only from SQLite (no live API calls); the sole exception is the explicit "re-run pipeline" button. All Streamlit work must follow `.agents/skills/developing-with-streamlit`.
- **Verification:** `.venv/bin/python verify_tasks.py` covers Tasks 1-10 with mocked fetchers against temp DBs; the live end-to-end run is `.venv/bin/python main.py`.

## Child DOX Index

- `agents/AGENTS.md` — data-pipeline agents package (research, synthesis, stock fetch, analysis)
- Root-owned files: `README.md`, `.env.example`, `config.py`, `data_store.py`, `orchestrator.py`, `dashboard.py`, `main.py`, `verify_tasks.py`, `requirements.txt`, `BUILD_PLAN.md`, and this `AGENTS.md`
- Tooling (documented by its own SKILL.md, no child doc): `.agents/skills/developing-with-streamlit`
- Generated/transient (not durable boundaries): `.venv/`, `__pycache__/`, `agents/__pycache__/`, `radar.db`, `.env` (secrets; `.env.example` is the tracked template)
