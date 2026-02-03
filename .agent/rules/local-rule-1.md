---
trigger: always_on
---

# MindSync Workspace Rules (MVP)

## Project Identity
- Project: MindSync
- Type: LLM-based Agentic System with long-term memory (RAG)
- Current Stage: MVP
- Guiding Principle: Stability > Completeness

## Locked Technology Stack
- UI: Streamlit
- Memory: ChromaDB + RAG
- Data: Synthetic Data only
- Core control logic must stay in Orchestrator (no logic sinking into UI)

## Locked Schemas (Hard Constraint)
- raw_v1.1
- analysis_v1.1
- Field names and semantics must NOT be changed.
- Any proposed schema change must be labeled:
  - Blocking / Acceptable Debt / Future Upgrade
  and include a versioning + migration note.

## Safety Semantics (MindSync-only)
- risk_flag defaults to false.
- risk_flag = true ONLY for:
  - Explicit self-harm or suicide ideation
  - Concrete self-harm planning
  - Severe physiological depression signals
- When risk_flag is true:
  - Do NOT generate casual CBT advice
  - Route to a crisis-aware response path (design-level allowed in MVP)

## RAG Strategy Baseline (Must Not Drift)
- Retrieval principle: Metadata First, Vector Second
- MVP chunking: 1 Entry = 1 Document/Vector
- Embedding uses analysis-derived semantic representation (events/emotions/summary)
- Top-k default: 5–7

## Early-Warning System (Project-Specific)
- Warn when a trend indicates future problems, not only after failure.
- Classify issues explicitly:
  - Blocking
  - Acceptable Debt (add TODO)
  - Future Upgrade

## Scope Control
- MVP is single-agent pipeline:
  Generate → Analyze → Store → Retrieve → Summarize
- Multi-agent (anthropology / behavior / health) is Future Upgrade only.
- Do not introduce new frameworks or abstractions unless explicitly requested.

## Deliverable Discipline
- Every task must define:
  - Key Deliverable (what can be run or demonstrated)
  - Definition of Done
- Acceptable Debt and Future Upgrade items must be recorded as TODOs.

## Implementation Plan Persistence (Workspace Standard)

- Any generated MVP Implementation Plan must be output as a complete, standalone Markdown document.
- The document must be suitable for direct saving under:
  `/docs/plan/`
- The output must clearly indicate:
  - Suggested filename
  - Status (e.g., LOCKED / DRAFT)
  - Generation date
- The agent must not assume file system write access.
  It must explicitly instruct the user to save the document at the specified path.
