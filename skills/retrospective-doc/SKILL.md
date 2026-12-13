---
name: retrospective-doc
description: Write authoritative retrospective documentation for completed work — system designs, long-running PRs, multi-week features, incidents, refactors. Use whenever the user asks to "write up", "总结一下", "summarize / document / 复盘 / 整理一下" a project they have already finished or substantially completed, especially when there is existing source material (design docs, session rollouts, PR threads, chat logs) that needs to be turned into one coherent overview document. Differs from doc-coauthoring (which drafts forward-looking proposals from scratch) — this skill works backward from real artifacts and lived decisions. Trigger when the user mentions writing a single overview document that should "replace the rest", or wants to capture "why we did X this way / what we tried first / what we rejected / what bugs forced this design".
---

# Retrospective Doc

Help the user turn completed work into one authoritative overview document. The output is a markdown file — usually 600-800 lines — that explains what the system is, why it ended up this way, what was tried first, what was rejected, and what tradeoffs were made.

This skill exists because finished work has a story that is hard to recover after the fact. The "why" lives in scattered places: the original design doc, the session rollouts, the review comments, the user's own corrections in chat. By the time someone writes a final overview, the temptation is to skip straight to "here is the architecture" — which strips out exactly the parts that make the document worth reading. The job here is to put the story back in.

## When to use

**Good fits:**
- A multi-week feature is implemented and the user wants one document that replaces a folder of working notes.
- A long PR or refactor is about to merge and needs a written record of decisions.
- An incident is resolved and needs a structured post-mortem.
- A subsystem has accumulated several design docs and the user says "write me a single overview".

**Bad fits — use a different skill:**
- The user is starting a new proposal / spec / RFC from scratch with no implementation yet → use **doc-coauthoring**.
- The user just wants release notes for a version → use **release-notes**.
- The user wants a flowchart of one specific code path with no narrative → use **code-flow-diagrams** directly.

If the user has both already-built material AND asks for a forward-looking proposal, ask which they want first.

## Workflow

The core loop has five steps. Do not skip any of them; each prevents a specific failure mode.

### Step 1 — Inventory the source material

Before asking the user anything, look at what already exists:

- Run `ls` / `Glob` on the doc directory the user pointed at.
- Read the `README.md` index if one exists.
- Read the 2-3 highest-signal markdown files end-to-end. Skip files marked `history/` or `archive/` unless they contain decisions still in force.
- Check if the user has session rollouts (Codex `~/.codex/sessions/`, Claude Code transcripts, or similar) that might contain decision-time conversations not captured in the docs.

The point is to come into Step 2 already knowing roughly what the system is, so your alignment questions land on the actual gaps and not on basics the user has already documented.

### Step 2 — Pitch a story line, ask the user to correct it

Do not start with open-ended interview questions like "what's the system about?" — the user already wrote files explaining that and will get frustrated re-explaining.

Instead, present the story line you reconstructed from the material as a numbered list, and ask the user to correct, confirm, or add. This shifts the work from generation (hard for the user) to review (easy).

A good story-line pitch covers:

1. The original starting point / pain
2. The first wrong turn (and why it was wrong)
3. The conceptual clarification that fixed it
4. The realization that the scope was bigger than first thought
5. The current architecture in one sentence
6. The boundary cases handled
7. The big things that were rejected
8. The notable bugs / incidents that forced current invariants
9. What is explicitly out of scope

Then ask 2-4 sharp questions about positioning (who's the audience, can this replace existing files), and ask whether there is hidden context the user wants to feed in (other tools' session logs, internal chat threads, PR comments). See `references/material-mining.md` for how to mine session rollouts when the user points to one.

### Step 3 — Mine for decision-time material

The most valuable content in a retrospective is the user's own words at the moment of a decision — confused questions, corrections, rejections, frustrated "no don't do that". These rarely make it into design docs because they were said in chat or review comments.

If the user pointed at a session rollout file (often 50-100MB JSONL), do not try to read it inline. Spawn a research subagent with a focused prompt — see `references/material-mining.md` for a battle-tested template that asks for novel narrative supplements rather than a re-summary of what's already in the docs.

What you are mining for:
- Direct quotes that show confusion, correction, or decision force
- "Going wrong → being pulled back" moments
- Rejected proposals with the explicit reason
- How specific bugs were discovered and triaged (not just the fix)
- Naming evolution
- Comparisons to other tools where the user expressed an opinion

This step is what separates a real retrospective from a sanitized README.

### Step 4 — Pitch the skeleton and figure plan, then wait for sign-off

Before writing prose, present:

- The proposed section list (use the template in `references/skeleton-template.md` as a starting point — typically 10-13 sections, prune for the user's situation)
- How many diagrams, what each diagram is responsible for, and where they go
- How quotes will be handled (verbatim / depersonalized / paraphrased)
- The expected total length

Use `AskUserQuestion` to lock in the few choices that matter (positioning, quote handling, number of diagrams). Don't ask "is the skeleton OK?" — ask the specific tradeoffs. See `references/skeleton-template.md` for the canonical 13-section skeleton and the prune rules.

### Step 5 — Fill in section by section, then self-audit

Write the doc in one pass top-to-bottom. After each major section is drafted, do not ask the user to review yet — finish the whole thing first, then run a self-audit pass:

1. Grep for AI-ism words (`references/ai-ism-watch.md`) and rewrite hits.
2. Grep for invented numbers (durations, sizes, counts you don't have a source for) and either remove or hedge.
3. Verify any inline file/function references actually exist (`Read` or `Grep`).
4. Check that mermaid diagrams pass the syntax pitfalls in `references/diagram-decisions.md` — especially the `[/.../]` parallelogram with `/` in the text trap.
5. Confirm any `current/foo.md` cross-reference still resolves.

Then update the index README in the same directory so the new document is discoverable. Don't leave it stranded.

Optional: offer to run a reader-testing pass (spawn a subagent with no context, give it the doc and 5-8 questions, see what it gets wrong). This is the same pattern as doc-coauthoring's Stage 3.

## Skeleton at a glance

The full template is in `references/skeleton-template.md`. The default 13-section structure:

```
1.  TL;DR
2.  起点 / Origin — the original small pain
3.  第一次走偏 / First wrong turn — what was tried and why it broke
4.  概念厘清 / Concept cleanup — the abstraction that fixed it
5.  意识到不止于此 / Wider scope — the realization that scope was larger
6.  当前架构 / Current architecture — components + Diagram 1
7.  边界 / Boundaries — session swap / lifecycle edges + Diagram 2
8.  专题 / Deep dive — one feature with non-obvious reasoning + Diagram 3
9.  被否决的方案 / Rejected alternatives — each with the explicit reason
10. 事故复盘 / Incident retro — bugs that forced current invariants
11. UI / 用户面 / Surface choices — what the user-facing form looks like and why
12. Tradeoff 对照表 / Comparison table — vs alternatives or peer products
13. 当前 limit 与下一步 / Known limits and roadmap
```

Sections 9 and 10 are what makes a retrospective valuable — never silently drop them. If the user wants them out, surface that as an explicit choice.

## Diagram decisions

Default: aim for **2-3 mermaid diagrams**, not 1, not 5+. One diagram cannot carry both a lifecycle and a state boundary; five diagrams becomes its own document.

Recommended split:
- **Diagram 1** — unified main lifecycle (request → run → terminate → notify → consume), with branches inside subgraphs
- **Diagram 2** — boundary case (session swap / cleanup / failure path)
- **Diagram 3** — one specific subsystem deep dive (notification routing, permission pipeline, etc.)

Use ASCII boxes (in a code block) when the structure has 3-5 components and no flow logic. Use mermaid when there is branching, multi-stage progression, or polymorphic dispatch. See `references/diagram-decisions.md` for the syntax pitfalls — especially the parallelogram-with-slash trap which silently breaks rendering.

If the project has the `code-flow-diagrams` skill installed locally, prefer its color palette and conventions. Use the multi-color classDef pattern (baseline / keyNode / autoMode / allowTerm / denyTerm / askTerm / virtualUI / stageBg) so diagrams across the project look consistent.

## Honoring user preferences

This skill assumes the user values:

- **Conservative scope**: don't add sections the user didn't ask for. If you think a section is missing, surface it as a question, not a fait accompli.
- **No fabrication**: never invent a duration, file count, byte size, or version number. If you don't have a source, either omit or write "early implementation" / "the first version" / "an earlier review" without specifics.
- **Quote handling, depersonalized by default**: when a user-provided original quote enters the doc, strip first-person pronouns, nicknames, and emotional fillers. Keep the force of the judgment. Mark the choice explicitly with the user before drafting (verbatim / depersonalized / paraphrased) — don't assume.
- **Render-correct diagrams**: a mermaid diagram that fails to render is worse than no diagram. Always do the syntax-pitfall pass.
- **Cross-reference hygiene**: when you reference another doc by filename, verify the file exists in the same commit.

See `references/preferences.md` for more nuance. See `references/ai-ism-watch.md` for the word/phrase list to scrub.

## Anti-patterns to actively avoid

- Asking the user open-ended interview questions before reading the source material yourself.
- Writing the doc top-to-bottom without first pitching a skeleton (locks the user out of structural feedback).
- Treating each section as independently final — sections refer to each other; final coherence pass at the end is mandatory.
- Adding emojis or decorative formatting unless the user explicitly asks.
- Using `MUST` / `ALWAYS` / `NEVER` in normative all-caps inside the document body — softens credibility.
- Inventing fake review comments or incident timestamps to "make the story flow". If it didn't happen, leave it out.
- Forgetting to update the index README — a new authoritative doc that no one can find is a wasted document.

## Reference files

- `references/material-mining.md` — How to extract decision-time quotes from large session rollouts (Codex / Claude Code) using a focused subagent prompt.
- `references/skeleton-template.md` — The 13-section template, with per-section purpose, common pitfalls, and prune rules for shorter retros.
- `references/diagram-decisions.md` — When to draw, how many to draw, mermaid syntax pitfalls (with worked examples), the parallelogram-slash trap.
- `references/preferences.md` — User preference patterns this skill is tuned for: conservative changes, anti-fabrication, root-cause over patches, depersonalized quotes.
- `references/ai-ism-watch.md` — Word and phrase list to grep for before declaring a section done.
