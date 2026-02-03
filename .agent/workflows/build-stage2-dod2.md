---
description: 
---

# Stage 2 — DoD-2.2
## Chroma Record Shape + Embedding + Metadata Flattening

### Purpose
定义并实现 Chroma 中“一条记忆记录”的 MVP 存储形态（document + metadata + embedding），并验证可检索回同一条记录。

### LOCKED MVP Storage Decision
- ChromaDB 作为 MVP 阶段的主数据库（Single Source of Truth）
- UI 展示内容直接来自 Chroma 的 `document` 与 `metadata`
- 不引入 SQLite / 文件 DB 作为主存储
- 不采用 “Chroma 只存索引，正文在别处” 的双存储模式

### Critical Trap Fix (MUST)
- Chroma metadata 可能不稳定支持 `list` / `dict`
- 写入前必须对 metadata 做 flattening：
  - `list` / `dict` → `json.dumps(value, ensure_ascii=False)`
  - 禁止使用 `",".join()` / `.split(",")`

### Constraints
- 不修改任何 schema 文件
- 输入数据来自 DoD-2.1 生成的 artifacts：
  - `artifacts/raw_latest.json`
  - `artifacts/analysis_latest.json`

### Chroma Record Shape (MVP)
- `id`：使用 `entry_id`
- `document`：`raw_text`（用户原话，用于 UI 展示）
- `metadata`（flatten 后）至少包含：
  - `entry_id`
  - `schema_version`
  - `primary_emotions`
  - `risk_flag`
  - `mood_score`
  - `key_events`
  - `cbt_suggestion`
- `embedding_text`：
  - `raw_text + "\n" + key_events(joined by newline)`

### Deliverables
1. `mindsync/embedding/embedding_text.py`
   - `build_embedding_text(raw_obj, analysis_obj) -> str`

2. `mindsync/storage/db_manager.py`
   - `flatten_metadata(metadata: dict) -> dict`
   - `upsert_memory(entry_id, document, metadata, embedding_text)`

3. `verify_embedding_store.py`
   - 读取 artifacts
   - 构建 embedding_text
   - flatten metadata
   - 写入 Chroma 并 query 验证

### Verification
```bash
python verify_embedding_store.py
