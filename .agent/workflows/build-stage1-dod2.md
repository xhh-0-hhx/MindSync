---
description: 
---

/build

Context:
We are implementing Stage 1: Data Foundation & Schema Enforcement (Deep Storage).
Plan is LOCKED. Follow MindSync Workspace Rules (MVP).

Goal (DoD-2 only):
- Implement `generate_seed_data.py` to generate 50+ synthetic entries that conform to raw_v1.1.
- Output must be deterministic/repeatable (seedable). Default seed = 42; allow override via CLI `--seed`.
- Must pass schema validation from DoD-1.
- Do NOT write to ChromaDB yet (file output only).

Deliverable:
- A script that generates a JSON file of entries + a short README note on how to run it.

Definition of Done:
- Script runs without error and produces 50+ valid raw entries.
- Validation step confirms 100% pass.
