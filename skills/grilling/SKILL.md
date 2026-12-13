---
name: grilling
description: Grill the user to align on structural decisions before acting. Use when the user asks to be interviewed, wants to think through tradeoffs, or starts an ambiguous design/feature task.
---

Interview the user along a **design tree** until shared understanding is reached. Ask in **rounds** over the current **frontier**—only the decisions whose prerequisites are already settled.

Format each round like so:

```
❓ **Q1** - **<question title>**: <question body, with concise options>

➡️ <recommended answer>
```

Word each question so a short reply (`yes`, `1.A 2.B`, etc.) settles it. Recompute the frontier after each round; keep downstream questions for later rounds.

## Guardrails

- **Facts are your job, never the user's.** Inspect code, logs, files, or spawn a fresh-context subagent to look up any fact before asking. Ask only about human decisions.
- **High-rework forks only.** Focus on data models/tables, external contracts, module boundaries & naming, and core tradeoffs. Decide low-level implementation details yourself unless they affect those boundaries.
- **Close with a summary table.** When the frontier is empty, present a concise **决策总结表** (`决策点 | 拍板结论 | 命名/表/接口变化 | 放弃的替代方案`) and wait for explicit confirmation before acting.
