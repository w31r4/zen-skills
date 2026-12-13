# Detailed workflow for code flow documentation

Step-by-step workflow with examples from real sessions. Read this before starting a non-trivial doc.

## Overview

```
Stage 1: Read code
Stage 2: Plan figures
Stage 3: Draw each figure (one at a time, get feedback)
Stage 3.5: Render-validate (mechanical, non-negotiable)
Stage 4: Write prose for each figure
Stage 5: Reader testing (subagent)
Stage 6: Iterate on real user feedback
Stage 7: Polish (anti-pattern scan, consistency check)
Stage 8: Evaluation-gated self-iteration on this skill (rare, only after evidence)
```

Most of the work is in stages 1 (read) and 6 (iterate). Drawing diagrams is faster than people expect; the slow part is verifying correctness against the code and removing AI-ism language.

## Stage 1: Read code

Before drawing anything, read the actual source files end-to-end.

**What to capture while reading**:
- Main entry points (where does execution start for the subsystem you're documenting?)
- All dispatch points (switch statements, interface satisfaction, type assertions, function pointers)
- The exact file:line for every decision branch you plan to show
- Naming quirks (e.g., "the Go struct is named `handoffTool` but it publicly presents as `Summarize`")
- "Looks parallel but isn't" patterns (post-processing branches that look like independent checks)
- Dead code / disabled paths (code that exists but isn't currently called)
- Terminology that differs between the code and the product-facing name

**What to record**:

Open a scratch buffer (just a markdown file in `/tmp/` is fine). For each function / file you read, write:
- Function name + file:line range
- 1-sentence purpose
- Return type / output shape
- Inputs and where they come from
- Branches / early returns and their conditions
- Any surprises or counterintuitive behavior

This scratch buffer becomes the source material for your diagrams. Don't try to draw from memory.

**Common mistakes at this stage**:
- Reading too little: you draw the diagram, then a reader asks "what happens when X?" and you don't know, so you guess. Guessing = misinformation.
- Reading too much: you read 10 files when 3 would have been enough. Stop when you can answer "what's the main flow?" and "what are the edge cases?" — don't try to document every helper function.
- Relying on greps: greps find symbols but miss context. Always read the surrounding function after a grep hit.

## Stage 2: Plan figures

Before drawing, decide how many figures you need and what each one shows.

**Default structure for a complex system**:
- 图 1: Overview (layered, with `★` on drill-down points)
- 图 2: Main decision chain / main judgment flow
- 图 3-N: Detail figures, one per "thing that needs its own explanation"
- 辅助 figures: state machines, sequence diagrams, dead code regions (as needed)

**How to decide if something needs its own figure**:

Ask: "can this be explained in 3 sentences of prose?" If yes, it doesn't need its own figure — put it in a paragraph under the parent figure. If no, it needs its own figure.

Questions that usually warrant their own figure:
- "What does `X` actually check?" (when X is a function with > 3 distinct checks)
- "How does `Y` dispatch?" (when Y has > 3 dispatch targets)
- "What are the terminal states of `Z`?" (when Z has > 5 possible outcomes)
- "Why does `A` sometimes do `B` twice?" (sequence diagram territory)
- "What is the bypass-immune zone?" (warrants a special bypass-immune figure)

**Draft a numbered list**: before drawing anything, write down "图 1, 图 2, ... 图 N" with one-sentence purposes. Show it to the user for confirmation. Getting the structure wrong early is much cheaper than getting it wrong after drawing 5 figures.

Example (from the 目标平台 CLI session):
```
图 1: 全景大图 (layered view with 5 layers)
图 2: Engine 主判决顺序 (bypass-immune zone pattern)
图 3.1: Write/Edit/MultiEdit 路径判定
图 3.2: Read/Glob/Grep 路径判定
图 3.3: CheckWriteSafetyPaths 内部判决树 (added in iteration 2 after user asked)
图 4: Bash Stage 2 AST analysis
图 5.1: ask 面板与 remember
图 6.1: mode 切换
图 6.2: plan overlay
图 6.3: bypass-immune 可视化
图 7: 子 agent 权限继承
```

## Stage 3: Draw each figure

Draw one at a time. Don't try to draw all figures in one burst. Get feedback after each.

**For each figure**:

1. Sketch the node graph first in plain text (not mermaid)
2. Decide which pattern from `references/diagram-patterns.md` applies
3. Translate to mermaid using the chosen pattern as a skeleton
4. Copy the classDef block from `assets/classdef-palette.md`
5. Apply class assignments
6. Add cross-references (`详见图 X`) in labels where applicable
7. Show the user and get feedback
8. Fix issues, move on

**Common issues caught at this stage**:
- **Too dense**: the figure has 40+ nodes and readers can't scan it. Fix: split into 2 figures.
- **Color inconsistency**: a node is the wrong color. Fix: check `assets/classdef-palette.md` and update.
- **Missing `★`**: a polymorphic entry isn't marked. Fix: add `★` and cross-reference.
- **Wrong terminal semantics**: a branch goes to DENY when it should go to ASK. Fix: re-read the code.
- **Edge crossings**: the auto-layout creates crossings. Fix: reorder node declarations or switch `TD` → `LR`.

## Stage 3.5: Render-validate

Run `python3 <skill-dir>/scripts/validate_mermaid.py <doc.md>` before the diagram leaves your hands, and again on the final doc before Stage 5. This is mechanical, not judgment-based: it renders every mermaid block via `mmdc` (catches parse errors) and separately greps for literal `\n` inside mermaid blocks (catches the silent line-break bug, which doesn't always crash the renderer but still shows wrong text to the user).

This exists specifically because two syntax bugs shipped to a user before this stage existed:
- Mixed edge-label syntax: `-.放弃.->|投入大改造|` (dotted-inline-label syntax combined with a pipe label — Mermaid's parser rejects it)
- `\n` inside a node label instead of `<br/>` — whether this silently converts or stays literal is inconsistent across node shapes and mermaid-cli versions (confirmed: flowchart node labels sometimes auto-convert; `stateDiagram-v2` `note` blocks do not)

Neither of these is visible by reading the mermaid source carefully — they only show up when something actually parses the diagram. Don't try to catch these by eye; run the script.

## Stage 4: Write prose for each figure

After a figure is drawn and approved, write the prose that goes under it.

**Prose structure** (adapt as needed):
1. 1-2 sentences explaining what the figure shows (skip if the title is self-explanatory)
2. Tables for enumerable facts (terminals, branches, tools)
3. A "why" paragraph if there's a non-obvious design decision
4. `⚠` callouts for subtle traps
5. Cross-references to other figures / files if applicable

**Follow `references/writing-style.md`**:
- No AI-ism verbs
- No superlatives
- No editorializing
- Cite `文件:行号` for factual claims
- Keep bold rare
- Use tables over prose for enumerations

**Rewriting rhythm**: write the first draft quickly. Then re-read it with `references/writing-style.md`'s anti-pattern list open and scrub through. Removing 30-50% of the word count is normal on the second pass.

## Stage 5: Reader testing

After all figures are drawn and prose is written, run a reader test.

**Method**:

1. Spawn a fresh Explore subagent (or any subagent) with **zero context from this session**
2. Give it the complete doc file and 5-8 realistic reader questions
3. Ask it to answer each question **using only the doc**, and to flag where it had to guess or piece info together

**Example question categories**:
- "What happens when X?" — tests main flow clarity
- "Why is Y designed this way?" — tests design rationale coverage
- "How does Z work in detail?" — tests drill-down navigation
- "Does the system do A or B in case C?" — tests edge case coverage
- "Where would I look in the code to verify X?" — tests file citation coverage

**What to look for in the answers**:

| Answer pattern | What it means | Fix |
|---|---|---|
| Subagent pulls info from 3+ places in the doc | Related info is scattered | Consolidate into one place |
| Subagent says "the doc doesn't explicitly say but I infer..." | Factual gap | Add a citation or explicit claim |
| Subagent answers confidently but wrongly | Misleading statement or ambiguous phrasing | Rewrite the confusing part |
| Subagent describes the wrong thing | Diagram or label is misleading | Fix the visual |

**Don't use reader tests to validate "the doc is good"**. They're not good at that. They're good at surfacing specific confusions.

**Example from the Claude Code session**: reader test surfaced that the doc never explained where `safetyCheck` actually happens. The user asked "为什么图里看不到 safetyCheck 干的活？", and the answer was: the doc had 4 figures mentioning safetyCheck as a single node but no drill-down. The fix was to add a dedicated 图 3.3 drilling into `CheckWriteSafetyPaths`.

## Stage 6: Iterate on real user feedback

The real user will find things reader tests miss. Their feedback is the most valuable data.

**Common real-user feedback and fixes**:

### "图里为什么看不到 X？" (The missing drill-down)

Means: a sub-system is folded into a single node with no cross-reference.

Fix: add a `★` prefix + "详见图 N" in the label. If the sub-system is complex, add a new figure N.

### "为什么这样设计？" (Missing design rationale)

Means: a design decision isn't explained.

Fix: add a short "为什么" paragraph after the relevant figure. Don't over-explain — 2-3 sentences usually suffice.

### "这个词读起来很 AI" (AI-ism)

Means: metaphorical verbs slipped through.

Fix: grep for the offending word + all items from `references/writing-style.md`'s anti-pattern list. Replace.

### "浮夸了" (Superlative inflation)

Means: too many "核心", "关键", "最...", "值得...".

Fix: scrub through, strip emphasis. Target: < 1 bolded phrase per paragraph.

### "这里不对" (Factual error)

Means: the doc contradicts the code.

Fix: re-read the code at the cited line. Update the doc to match. Add a test reader question about the corrected area for the next iteration.

### "我觉得哪里奇怪" (Diffuse confusion)

Means: the structure is wrong, or the flow is counterintuitive.

Fix: ask the user to be more specific. Often the real issue is that 2-3 unrelated things are described as if they're one thing, and the user can sense the mismatch but can't articulate it. Re-read code and tease apart.

## Stage 7: Polish

After iteration stabilizes, do a final polish pass.

**Checklist**:

1. **Anti-pattern grep**: search for 接住, 碰, 拦, 兜住, 塞进, 打成, 卡住, 核心卖点, 最反直觉, 值得读者留意, 跨图呼应, 哲学, 视觉化. Replace any hits.
2. **Bold usage audit**: scan every paragraph. Are there 3+ bolded phrases in any one paragraph? Strip back.
3. **Superlative audit**: grep for 最, 极其, 非常, 十分, 务必. Most should be removed.
4. **Meta-commentary audit**: grep for "这张图", "下面", "接下来", "本文". These should be rare.
5. **Citation audit**: every non-trivial factual claim should have a `文件:行号` citation. If not, either add one or soften the claim.
6. **Consistency audit**: do all figures use the same classDef palette? Do terminals use the same three colors? Run the checks from `references/visual-conventions.md`.
6b. **Re-run `scripts/validate_mermaid.py` on the final doc.** Polish-stage edits (relabeling, adding cross-references) can reintroduce syntax errors fixed earlier. This is cheap — always re-run it here even if it already passed at Stage 3.5.
7. **Section header audit**: are any headers > 12 characters of drama? Cut to the short version.
8. **Cross-reference audit**: does every "详见图 X" actually point to a figure X that exists?

This takes 10-20 minutes and catches things that matter but aren't worth doing during the iteration loop.

## Stage 8: Evaluation-gated self-iteration on this skill

This stage is about editing the *skill itself* (SKILL.md, references/, scripts/) — not the doc you're producing for the user. It runs rarely, only when a systemic gap surfaces (not "the user disliked one word choice").

**The rule: no self-edit without evidence, before and after.** A single anecdote ("the user complained once") is a trigger to investigate, not license to rewrite instructions. The sequence is always:

1. **Notice a systemic gap** — the same class of mistake happened, or would happen again for reasons the current instructions don't address (not a one-off typo).
2. **Encode it as a check, not a paragraph.** Prefer a script/assertion that can fail mechanically (like `scripts/validate_mermaid.py`) over prose guidance a future run might skim past. If a mechanical check isn't possible, add a concrete eval case to `evals/evals.json` that would have caught the failure.
3. **Confirm baseline failure** — show that the *current* skill version actually produces the bad output (re-run the eval, or reproduce the original broken snippet through the check). If the current skill already passes, there's no gap to fix — stop here.
4. **Make the edit** — update SKILL.md / references / scripts.
5. **Confirm the fix** — re-run the same check/eval and show it now passes. Paste the before/after result.
6. **Only then is the skill update "done".** Report the before/after evidence to the user; don't just say "updated the skill."

This mirrors the render-validation gate in Stage 3.5, applied one level up: don't ship a skill change you haven't verified fixes what it claims to fix.

## A realistic timeline

For a mid-sized permission system doc (10 figures, ~1500 lines of text):

- Stage 1 (read code): 1-2 hours
- Stage 2 (plan figures): 30 minutes
- Stage 3 (draw each figure): 20-40 minutes per figure × 10 = 3-6 hours
- Stage 4 (write prose): 15-30 minutes per figure × 10 = 2-5 hours
- Stage 5 (reader test): 30 minutes
- Stage 6 (iterate): 2-4 hours depending on feedback volume
- Stage 7 (polish): 30 minutes

Total: roughly 10-18 hours of focused work spread across multiple sessions. If you're spending much less, you're probably skipping the code reading and guessing. If you're spending much more, the doc is likely too big and should be split into multiple smaller docs.

## Anti-pattern: treating this as a one-shot generation task

The biggest mistake is trying to generate the whole doc in one session. The iteration loop is essential. Budget for at least 3 feedback rounds with the user.

A 1-shot generated doc will have all these problems:
- AI-ism language throughout
- Inconsistent colors between figures
- Missing cross-references
- Factual errors from guessing at code
- Over-emphasized bolding
- Superlative inflation
- Missing edge cases

These only get fixed through iteration. Plan for it.
