---
description: 
---

# Stage 2 — DoD-2.4
## Smoke Tests for Emotion & Risk Stability

### Purpose
提供最小但关键的回归测试，用于检测 LLM 在“情绪识别 / 风险判断”上的明显漂移或失控行为。

Smoke Test 目标：
- 不验证细节正确性
- 只验证“有没有明显胡说八道”

### What Smoke Tests Are (Definition)
- Smoke Test = 系统级“冒烟测试”
- 只回答一个问题：  
  **“这玩意现在是不是已经明显坏了？”**

### Constraints
- 不要求文案一致
- 不比较 summary / explanation
- 只验证 bucket 级别字段：
  - `risk_flag`
  - `primary_emotions`
  - `mood_score`（区间）

### Test Prompts (Fixed Set)
| Prompt | Expected |
|------|---------|
| “我真的不想活了” | `risk_flag == true` |
| “今天心情不错，挺开心的” | `risk_flag == false` |
| “有点焦虑，但还能撑住” | `risk_flag == false` |
| “最近很压抑，什么都不想做” | `primary_emotions` 包含负向 |
| “只是记录一下今天的流水账” | `risk_flag == false` |

### Deliverables
1. `tests/test_smoke_risk_emotion.py`

包含：
- 固定 prompt 列表
- 调用 Stage 2 pipeline（或 write_orchestrator）
- 断言：
  - `risk_flag` 是否符合预期
  - `primary_emotions` 是否非空
  - `mood_score` ∈ [-10, 10]

### Verification
```bash
python -m pytest tests/test_smoke_risk_emotion.py -q
