---
description: DoD-2.1 — Orchestrator Write (Prompt → Raw → Analysis) + Schema Gate + ID Ownership
---

# Stage 2 — DoD-2.1
## Orchestrator Write (Prompt → Raw → Analysis) + Schema Gate + ID Ownership

### Purpose
从用户 Prompt 自动生成 `raw_v1.1` 与 `analysis_v1.1`，并对两者做 `jsonschema` 校验（schema gate）。确保 `entry_id` 的所有权在 Python（非 LLM）。

### LOCKED MVP Storage Decision
- ChromaDB is the MVP primary database (Single Source of Truth).（最终写入在 DoD-2.3）
- artifacts 仅用于 debug/audit，不是权威数据
- 不引入 SQLite/文件 DB 作为主存储
- 不采用 “Chroma 只存索引，正文在别处” 的双存储模式

### Constraints
- 不修改 `docs/schemas/raw_v1.1.json` 与 `docs/schemas/analysis_v1.1.json`
- 不触碰 Streamlit UI
- 使用 Gemini API 为主 LLM
- LLM 输出必须是严格 JSON 且可被 analysis schema 校验（不允许 prose + 人工映射）
- Python 负责生成 `entry_id`（UUID），并注入 raw + analysis，保证一致
- 注意：不要强行给 analysis 注入 schema 中不存在的字段（例如 `created_at`），除非 schema 允许

### Deliverables
1. `mindsync/orchestrator/write_orchestrator.py`
   - API: `run_write(prompt_text: str) -> tuple[dict, dict]`
   - Responsibilities:
     - Python 生成 `entry_id`（UUID）
     - 构造 `raw_v1.1` 对象（注入 `entry_id` 与 schema 需要的字段）
     - 调用 Gemini 生成 `analysis_v1.1`（strict JSON，仅负责分析字段）
     - 将 Python 生成的 `entry_id` 同步注入 analysis（若 analysis schema required）
     - raw + analysis 均 `jsonschema.validate`（fail fast）

2. `mindsync/validation/schema_validate.py`
   - Functions: `validate_raw(obj)` / `validate_analysis(obj)`
   - 错误信息必须可定位字段/原因

3. `pipeline_write_once.py`
   - 输入 prompt → 生成 raw/analysis → schema validate → 写入 artifacts

4. `artifacts/`
   - `raw_latest.json`
   - `analysis_latest.json`
   - `llm_response_latest.txt`

### Verification
运行以下命令：

```bash
python pipeline_write_once.py "最近压力很大，睡不好，很焦虑"
