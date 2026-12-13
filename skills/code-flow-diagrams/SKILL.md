---
name: code-flow-diagrams
description: "Create code-grounded Mermaid flowcharts and concise prose for architecture, permissions, pipelines, state machines, dispatchers, or branching multi-file flows. Use when asked to visualize, document, or explain code execution."
---

# Code Flow Diagrams

A methodology for documenting complex code systems using **colored mermaid diagrams** + **plain-language prose**. Developed through iterative refinement on a Claude Code permission system doc and an 目标平台 CLI permission doc. Works well for permission pipelines, execution flows, decision trees, dispatch tables, and any multi-file system with branching logic.

The methodology has three components:
1. **Visual conventions** — colors and symbols that stay consistent across all diagrams in a document
2. **Writing style** — fact-first plain language, no AI-ism metaphors, code-grounded references
3. **Workflow** — read code → plan diagrams → draw → write → reader-test → iterate

## Core principles

These aren't decorative. Every one of them was learned the hard way by making the opposite mistake.

### 1. Read the code. Don't guess.

Every factual claim in a diagram or prose must trace back to a `文件:行号` reference you actually read. If you don't understand a code path, read more of it. If the reader asks "how does X work?", the right move is usually to re-read the code and update the doc, not to answer from memory.

**Bad pattern**: "I think `checkWritePermission` probably handles path matching..."
**Good pattern**: Read `engine.go:230-250`, then write "`checkWritePermission` does 1a deny → 1.5 internal path → 1.6 session rule → 2 safetyCheck → 3 path rules (see `engine.go:230`)".

### 2. Colors and symbols have meaning. The meaning stays consistent across diagrams.

If 🔴 means DENY in figure 1, it must mean DENY in figure 7 too. A reader building mental muscle memory for colors in figure 1 should be able to skim figure 7 and see "red = deny" without re-reading legends.

Copy the standardized classDef palette from `assets/classdef-palette.md` into every diagram. Never re-invent colors per diagram.

### 3. Plain language. Fact-first.

State the fact, don't editorialize. Never write "最反直觉的发现是..." / "核心卖点" / "值得读者留意" / "这张图最重要的是...". Just say the thing.

Avoid AI-ism metaphorical verbs: 接住 / 碰 / 拦 / 兜住 / 塞进 / 打成 / 卡住. Replace with: 处理 / 涉及 / 拒绝 / 覆盖 / 发送到 / 标记为 / 被阻止. See `references/writing-style.md` for the full list.

### 4. Abstractions lose info. Lost info must be recovered in labels or prose.

A diagram is an abstraction of code. Abstraction means information loss. That lost information must be recovered somewhere — either in the node label, in the prose below the diagram, or in a cross-reference to a detail diagram.

If a reader has to read the actual code to understand what a diagram is saying, the diagram has failed its job.

### 5. Multi-diagram docs need navigation.

For any doc with more than 3 diagrams, readers will drill down from overview to detail. Make this easy:
- Use `★` prefix on nodes that have deeper content elsewhere
- Put `详见图 X` inside the label or in the prose immediately after
- Maintain a consistent node-label style across diagrams so readers know what to expect

## Workflow

### Stage 1: Understand the code

Before drawing anything, read the actual source files. Not greps, not summaries — actual reading.

1. Identify the main entry point(s) and follow the code path top-down
2. List all multi-dispatch points: polymorphic interfaces, type assertions, switch statements, function pointers
3. Note any "looks parallel but isn't" patterns — e.g., four post-processing branches from one function return value that look like four independent checks
4. Record `文件:行号` for every fact you plan to claim

If this feels like a lot of work, it is. Diagrams without this grounding produce misinformation that's hard to detect until a reader asks a specific question.

### Stage 2: Plan the diagrams

Design the document structure before drawing anything.

1. **Draft a numbered list of diagrams** (图 1, 图 2, ... 图 N) with the title and 1-sentence purpose of each
2. **Figure 1 is always the overview** — the biggest picture, 4-6 layers, each layer collapsed into a subgraph, polymorphic entries marked with `★` and cross-referenced to detail figures
3. **Later figures are drill-downs** — each answers one specific question ("what does X check?", "how does Y dispatch?", "what are the terminal states of Z?")
4. **Reserve special figures** for subtle behaviors: bypass-immune zones, nested function calls (sequence diagrams), state machines (stateDiagram-v2)

Show the user the numbered list before drawing so they can catch structural problems early.

### Stage 3: Draw each diagram

Follow `references/visual-conventions.md`. Copy the classDef palette from `assets/classdef-palette.md` verbatim.

Per-diagram checklist:
- [ ] Terminal nodes colored 🔴 DENY / 🟠 ASK / 🟢 ALLOW (if applicable)
- [ ] Polymorphic entry nodes marked with `★` and include "详见图 X"
- [ ] Conditional nodes marked with `⚠`
- [ ] Bypass-immune / safety checks wrapped in a red `🛡 Zone` subgraph (if applicable)
- [ ] Key decision points use `{{ }}` hexagons
- [ ] Virtual / out-of-scope nodes (UI, user, external) use `[/... /]` parallelograms with dashed borders
- [ ] Short-circuit edges to terminals are dashed; main flow edges are solid
- [ ] classDef block at the end, matching `assets/classdef-palette.md`

See `references/diagram-patterns.md` for pattern templates (layered overview, bypass-immune zone, polymorphic dispatch, sequence diagram for nested calls, state machine).

### Stage 3.5: Render-validate before showing anyone (hard gate)

A diagram that doesn't render is not done, no matter how correct its content is. Mermaid syntax errors (mixed edge-label syntax, `\n` instead of `<br/>` in a node label, unquoted special characters) are easy to write and invisible in your own output — they only surface when a human pastes the text into a live renderer, or (for `\n`) may not surface at all in the CLI check but still render wrong for the user.

Before showing any diagram to the user, or moving on to Stage 4:

```bash
python3 <skill-dir>/scripts/validate_mermaid.py <path/to/doc.md>
```

This actually renders every ` ```mermaid ` block via `mmdc` (catching parse errors) and separately greps for literal `\n` inside mermaid blocks (catching the silent line-break bug that doesn't always crash the renderer). Reports `[OK]`/`[FAIL]` per diagram, with the reason printed for any failure. Exit code 0 required before proceeding.

- **If it fails**: fix the reported diagram, re-run. Don't hand-wave a fix without re-running — the same class of error is easy to reintroduce while fixing another one.
- **If `mmdc`/`npx` isn't available in the environment**: say so explicitly to the user ("diagrams are unverified — no renderer in this sandbox") rather than silently skipping the check.
- This is a mechanical check on top of the manual checklist above, not a replacement for it — it catches "does this parse", not "is this the right diagram".

### Stage 4: Write prose

Rules in `references/writing-style.md`. Short version:

- State facts, don't editorialize
- No AI-ism metaphorical verbs (see the anti-pattern list)
- Cite `文件:行号` for factual claims
- Use tables for enumerable things (states, branches, tools)
- Keep bold emphasis rare (less than one bolded phrase per paragraph)
- Keep section headers short and informative
- Technical loanwords are OK: bypass, passthrough, dispatch, hook, fallback

### Stage 5: Reader testing

Spawn a fresh subagent with no context, give it the doc + 5-8 realistic reader questions. Mix of:
- **"what happens when X?"** — tests whether the doc explains the main flow
- **"why is Y designed this way?"** — tests whether design decisions are explained
- **"how does Z work in detail?"** — tests drill-down navigation
- **near-miss / edge case questions** — tests whether unusual cases are covered

Read the subagent's answers carefully. Look for:
- **Answers that pull info from 3+ places** → a gap, needs consolidation
- **Answers where the subagent guesses** → a factual gap, add code reference
- **Misreadings of diagrams** → a visual gap, fix label or add prose

Don't use reader testing to validate "the doc is good". Use it to find specific gaps.

### Stage 6: Iterate on real reader feedback

The real user will find things the subagent missed. Common feedback patterns and fixes:

| User feedback | What it actually means | Fix |
|---|---|---|
| "我看不到 X" | Sub-system collapsed into single node without cross-ref | Add `★` + "详见图 X" or expand label |
| "为什么这样设计" | Design decision not explained | Add a short "为什么" subsection |
| "接住 / 碰 / 拦 这些词" | AI-ism metaphors | Run grep + replace with plain verbs |
| "浮夸了" | Superlatives and editorializing | Strip "最..." / "核心..." / "值得..." |
| "感觉哪里不对" | Often a factual error | Re-read code, verify every claim |
| "加粗太多了" | Emphasis inflation | Keep bolded phrases < 1 per paragraph |

When the user asks a question, the correct response is usually two parts:
1. Answer in chat
2. **Update the doc** to make that answer findable next time

### Stage 7: Evaluation-gated self-iteration on this skill (rare)

If you find yourself wanting to edit *this skill's own files* (SKILL.md, references/, scripts/) because of something that happened in a session — stop and apply the gate first: **no self-edit without evidence, before and after.**

1. Confirm it's a systemic gap, not a one-off.
2. Encode it as a mechanical check (extend `scripts/validate_mermaid.py` or add a case to `evals/evals.json`) rather than only adding a paragraph of prose.
3. Confirm baseline: show the check fails against the *current* skill's typical output.
4. Make the edit.
5. Re-run the check, show it now passes.
6. Report the before/after evidence — don't just say "updated the skill."

Full detail and rationale in `references/workflow.md` Stage 8.

## When to use this skill

Good fits:
- Documenting a permission system, execution pipeline, decision engine
- Visualizing a multi-file codebase's execution flow
- Turning a complex code path into a reference document for teammates
- Improving an existing flowchart doc that feels AI-generated or confusing

Bad fits:
- Single-function explanations (just write a paragraph)
- API reference tables (use a table, not a flowchart)
- High-level architecture pitches to non-engineers (use boxes-and-arrows or a story, not mermaid)
- One-shot user questions that don't need persistence

## References

- `references/visual-conventions.md` — Color palette, classDef, symbol conventions, node shape semantics
- `references/diagram-patterns.md` — Composition templates for common patterns
- `references/writing-style.md` — Prose rules, AI-ism anti-pattern list, section structure
- `references/workflow.md` — Detailed workflow with worked examples from the Claude Code + 目标平台 CLI permission docs, including the render-validation gate (Stage 3.5) and the self-iteration gate (Stage 8)

## Scripts

- `scripts/validate_mermaid.py <doc.md>` — Renders every mermaid block via `mmdc` (catches parse errors) and greps for literal `\n` (catches the silent line-break bug). Reports OK/FAIL per diagram. Run before showing any diagram to the user (Stage 3.5) and again on the final doc after all iteration settles, per `references/workflow.md`'s polish checklist.

## Assets

- `assets/classdef-palette.md` — Standardized mermaid classDef block to copy into every diagram

## Lineage

This methodology was developed across two large permission-system documentation efforts:
- Claude Code v2.1.88 permission system (7 main diagrams + 10 sub-diagrams, ~1800 lines)
- 目标平台 CLI permission system (11 diagrams, ~1600 lines)

Both docs went through 5+ rounds of feedback-driven refinement including subagent reader testing, removing AI-ism language, adding cross-diagram references, and correcting misunderstood code. The patterns captured here are the ones that survived the revision process and actually helped readers.
