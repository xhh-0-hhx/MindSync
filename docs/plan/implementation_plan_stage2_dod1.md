# Implementation Plan - Stage 2 DoD 1 (Orchestrator Write + Schema Gate)

**Status**: DRAFT
**Date**: 2026-01-12
**Authored By**: Antigravity

## Goal Description
Implement the core "Write" path of the MindSync orchestrator. This involves taking a user prompt, constructing a raw entry (Python-owned ID/Metadata), asking the LLM for analysis (Strict JSON), and validating both against locked schemas (`raw_v1.1`, `analysis_v1.1`).
Critically, this step establishes the **Schema Gate** to prevent bad data from entering the system.

## User Review Required
> [!IMPORTANT]
> **Strict Schema Compliance**: No new fields will be added. `created_at` is NOT in analysis schema and will be omitted there.
> **ID Ownership**: Python generates UUIDs. LLM is instructed NOT to generate IDs. Python injects `entry_id` into the analysis result.
> **LLM Client**: Assuming `google-generativeai` library or similar is available or will be used for Gemini API. If no API key is present in env, the script might fail or need a mock (User instruction implies running it, so I will attempt to use standard env vars or placeholder).

## Proposed Changes

### 1. Validation Logic
#### [MODIFY] `mindsync/validation/schema_validate.py`
- Functions: `validate_raw(data)`, `validate_analysis(data)`
- Uses `jsonschema` library.
- Loads schemas from `docs/schemas/`.
- STRICT validation (no extra properties).

### 2. Orchestration Logic
#### [MODIFY] `mindsync/orchestrator/write_orchestrator.py`
- **Class/Func**: `WriteOrchestrator` or `run_write(prompt)`
- **Flow**:
    1. Generate UUID (`entry_id`).
    2. Construct `RawEntry` dict (Time, ID, Source=Manual, ContentType=Journal, RawText=Prompt).
    3. Construct LLM Prompt (System instructions + User prompt).
    4. Call LLM (Gemini).
    5. Parse LLM JSON.
    6. Inject `entry_id` and `schema_version` into Analysis dict.
    7. Validate both dicts using `schema_validate`.
    8. Return `(raw, analysis)`.

### 3. Pipeline Script
#### [NEW] `pipeline_write_once.py`
- CLI entry point.
- Usage: `python pipeline_write_once.py "This is my journal entry"`
- Output:
    - Prints success message.
    - Saves `artifacts/raw_latest.json`, `artifacts/analysis_latest.json`.
    - If error, prints validation check failure details.

## Verification Plan

### Automated Tests
- None specified in DoD, but the pipeline script serves as an integration test.

### Manual Verification
- Run: `python pipeline_write_once.py "最近压力很大，睡不好，很焦虑"`
- Check `artifacts/` for valid JSONs.
- Verify `entry_id` matches in both files.
- Verify no extra fields in analysis.
