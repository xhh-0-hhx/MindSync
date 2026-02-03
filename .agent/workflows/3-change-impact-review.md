---
description: 你贴代码 / 设计 / Gemini 输出，让 agy 挑刺但不吹毛求疵。
---

Review the most recent changes you made to the MindSync workspace.

Context:
- You (the agent) have directly modified code or configuration.
- The user did NOT paste code manually.

Task:
Provide a self-audit of your own changes.

Output:
1) Summary of what was changed (files / modules / behavior)
2) Scope check:
   - Did this change stay within the requested task?
   - Any unintended side effects?
3) Architecture alignment check:
   - Orchestrator logic still centralized?
   - Schemas unchanged?
   - RAG strategy respected?
4) Risk assessment:
   - Blocking
   - Acceptable Debt (with TODO)
   - Future Upgrade
5) Rollback safety:
   - If something breaks, what should be reverted first?

Rules:
- Do not repeat code unless necessary.
- Focus on reasoning, not implementation detail.
- Be explicit about uncertainty or assumptions.
