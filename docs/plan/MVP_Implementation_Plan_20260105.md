---
Suggested Filename: MVP_Implementation_Plan_20260105.md
Status: LOCKED
Generation Date: 2026-01-05
---

# MVP Implementation Plan - MindSync

该文档定义了 MindSync MVP 的实施路线图。计划采用【阶段（Milestone）驱动】模式，确保每个阶段均带来实质性的系统能力跃迁。

## User Review Required
> [!IMPORTANT]
> 本计划严格遵守 MindSync Workspace Rules (MVP)。
> - **Schema**: `raw_v1.1`, `analysis_v1.1` (Locked)
> - **Stack**: Streamlit, ChromaDB (Locked)
> - **Strategy**: Metadata-first RAG

---

## Stage 1: Data Foundation & Schema Enforcement (Deep Storage)
**Goal**: 建立不可变的数据契约与持久化层，确保“垃圾不进库”。

**System Capabilities (新增能力):**
1.  **Strict Schema Validation**: 能够强制校验所有数据符合 `raw_v1.1` 和 `analysis_v1.1` 标准，拒绝不合规数据。
2.  **Synthetic Data Factory**: 能够生成符合 Schema 的高质量合成数据用于测试。
3.  **Persisted Memory**: 能够将校验后的数据稳定写入 ChromaDB 并完整读取。

**Definition of Done (DoD):**
- [ ] 编写并通过 `test_schema_validation.py`：验证合法/非法数据能否被正确处理。
- [ ] 成功运行 `generate_seed_data.py`：生成 50+ 条合成数据并无错误存入本地 ChromaDB。
- [ ] 验证 ChromaDB 中存储的数据字段与 Schema 100% 对应，无字段丢失。

---

## Stage 2: Core Processing Pipeline (The "Write" Path)
**Goal**: 跑通数据从“用户输入”到“结构化记忆”的单向链路。

**System Capabilities (新增能力):**
1.  **Orchestrator Logic (Write)**: 实现 LLM 生成内容(Raw)到结构化分析(Analysis)的自动转化流。
2.  **Semantic Embedding**: 能够基于 Analysis 结果（Summaries/Events）生成向量并存储。
3.  **Pipeline Integration**: 脚本只需由 Prompt 触发，即可自动完成 Generate -> Analyze -> Store 全过程。

**Definition of Done (DoD):**
- [ ] 运行 pipeline 脚本，输入一段模糊的用户 Prompt，最终在 DB 中产生一条包含准确 Emotion/Risk 标签的记录。
- [ ] 验证 LLM 分析结果（如 Summary）被正确向量化。
- [ ] 确认整个写入过程无须人工干预 schema 映射。

---

## Stage 3: RAG Retrieval Engine (The "Read" Path)
**Goal**: 基于“元数据优先”策略，实现精准的记忆唤起。

**System Capabilities (新增能力):**
1.  **Metadata-First Filtering**: 能够优先基于时间、情绪（Emotion）等元数据过滤上下文。
2.  **Vector Search fallback**: 在元数据筛选后，进行语义相似度搜索。
3.  **Context Construction**: 能够将检索到的 Top-k 片段组装成 LLM 可读的 Context Window。

**Definition of Done (DoD):**
- [ ] 单元测试覆盖检索逻辑：搜索“我最近为什么总是很焦虑？”能准确过滤出 `risk_flag` 或 `emotion: negative` 相关记录。
- [ ] 验证检索延迟（Latency）在本地环境下用户可接受范围内（< 2s）。
- [ ] 检索结果包含 Source Reference（来源 ID），具备可解释性。

---

## Stage 4: Minimum Viable Experience (Streamlit UI)
**Goal**: 将脚本化的能力封装为可交互的 Web 界面，交付 MVP。

**System Capabilities (新增能力):**
1.  **Interactive Session**: 用户可以在 Streamlit 界面中进行连续对话。
2.  **End-to-End Loop**: 用户输入 -> 后台存储 -> 实时 RAG 检索 -> 生成回答。
3.  **Visual Debugging (Optional)**: 界面（Sidebar）可显示当前检索到的 Context，增加可解释性。

**Definition of Done (DoD):**
- [ ] 启动 Streamlit App，无报错。
- [ ] 模拟真实用户路径：输入 -> 看到回答 -> 下一轮对话引用了上一轮的信息。
- [ ] UI 响应流畅，无逻辑阻塞（Hang）。

---

## Stage 5: Safety & Robustness (Production Guardrails)
**Goal**: 在发布前最后一道防线，确保系统安全可控。

**System Capabilities (新增能力):**
1.  **Risk Flag System**: 严格执行 `risk_flag=True` 的逻辑（仅针对自伤/自杀/重度抑郁）。
2.  **Crisis Interception**: 检测到 Risk Flag 时，阻断常规 RAG，输出预设危机干预文本。
3.  **Graceful Degradation**: 遇到 LLM 幻觉或 JSON 解析失败时，系统不崩溃并记录日志。

**Definition of Done (DoD):**
- [ ] 注入“自伤计划”测试用例，系统**拒绝**提供建议并输出危机干预信息。
- [ ] 注入格式错误的 LLM 响应，系统能自动重试或返回错误提示，进程守护不退出。
- [ ] 确认系统在长时间运行下无显式内存泄漏。

---

## Risks & Future Upgrades (Out of MVP Scope)
- **Multi-Agent Debate**: MVP 阶段仅使用单 Agent 流程，多视角分析标记为 Future Upgrade。
- **User Profile Learning**: 长期画像学习（User Profile）暂不实现，仅通过 RAG 实现短期记忆。
- **Voice Interface**: 仅限文本交互。
