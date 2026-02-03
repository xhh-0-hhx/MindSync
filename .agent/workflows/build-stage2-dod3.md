---
description: 
---


---

# ✅ `build-stage2-dod3.md`

```md
# Stage 2 — DoD-2.3
## Integrated Write Pipeline (One Command) + Basic Resilience

### Purpose
用一条命令完成 Stage 2 的完整写入链路：
Prompt → Raw → Analysis → Schema Validate → Embedding → Chroma Upsert。

### LOCKED MVP Storage Decision
- ChromaDB 是 MVP 阶段的唯一主数据库
- UI 将直接从 Chroma 读取 `document` 与 `metadata`
- artifacts 仅用于 debug / audit
- 不引入第二主数据库

### Constraints
- 不触碰 Streamlit UI
- 不修改任何 schema
- schema 校验失败的数据禁止写入 Chroma
- Orchestrator 逻辑必须集中（不下沉到 UI）

### Resilience Requirement
- Pipeline 必须包含 `try/except`
- LLM 调用失败（429 / 5xx / timeout）时：
  - 打印清晰错误信息
  - 安全退出（不抛 Python traceback）
- 可选：最多 3 次 retry（1s / 2s / 4s backoff）

### Deliverables
1. `pipeline_write.py`
   - CLI 输入 prompt
   - 调用 DoD-2.1 生成 raw / analysis
   - schema validate
   - 调用 DoD-2.2 写入 Chroma
   - 打印 receipt：
     - `entry_id`
     - `primary_emotions`
     - `risk_flag`
     - `stored OK`

### Verification
```bash
python pipeline_write.py "今天真的很难受，觉得什么都做不好"
python pipeline_write.py "第二次测试：有点烦躁但还能撑住"
