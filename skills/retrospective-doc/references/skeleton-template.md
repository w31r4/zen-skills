# Skeleton Template

The default 13-section structure for a system / feature retrospective. Most retros need 10-13 sections; pure incident retros need 6-8.

## Default 13-section structure

| # | Section | Purpose | Typical length |
|---|---|---|---|
| 1 | TL;DR | Anchor the reader. Three bullets max + one orienting paragraph. | 80-150 words |
| 2 | 起点 / Origin | The original small problem. Why the simple solution didn't work. | 120-250 words |
| 3 | 第一次走偏 / First wrong turn | What was tried first and why it broke. Quote the user's confused moment. | 200-400 words |
| 4 | 概念厘清 / Concept cleanup | The abstraction or naming change that fixed the confusion. Often includes a small comparison table. | 200-400 words |
| 5 | 意识到不止于此 / Wider scope | The realization that scope was bigger (e.g., "this isn't only for X, Y needs the same lifecycle"). Includes the why-not-merge tradeoff. | 200-400 words |
| 6 | 当前架构 / Current architecture | Components and their responsibilities. **Diagram 1** here — unified main lifecycle. | 400-700 words + diagram |
| 7 | 边界 / Boundaries | Session swap, lifecycle edges, failure paths. **Diagram 2** here — boundary case. | 300-500 words + diagram |
| 8 | 专题 / Deep dive | One subsystem with non-obvious reasoning (notification routing, permission pipeline). **Diagram 3** here. | 300-500 words + diagram |
| 9 | 被否决的方案 / Rejected | Each proposal that was considered and dropped, with explicit reason. | 250-450 words |
| 10 | 事故复盘 / Incident retro | 2-4 bugs that forced current invariants. Format: phenomenon → discovery → fix → invariant exposed. | 300-500 words |
| 11 | UI / 用户面 / Surface | What the user-facing form is and why. Often "we picked X because it's restrained, not Y because it's overkill". | 150-300 words |
| 12 | Tradeoff 对照表 / Comparison | Wide table comparing this system vs alternatives or peer products. 10-20 dimensions. | mostly table |
| 13 | 当前 limit / 下一步 / Limits & roadmap | What's known not done, in priority order. Each limit gets one paragraph. | 250-450 words |

## Total target

A full retro typically lands at **600-900 lines of markdown** including tables, diagrams, and prose. If your draft is sub-400, you're probably underdeveloping sections 9 and 10. If it's >1200, you've probably duplicated content already in the underlying design docs — point at them instead.

## Per-section pitfalls

### Section 1 (TL;DR)
- Don't repeat the doc title.
- Don't list features. List components and the one defining choice.

### Section 2 (Origin)
- Don't romanticize. Show the actual original code path or pseudo-code that the simple solution used.
- Resist "we needed X because of Y" framing. Lead with the user-visible pain, not the engineering need.

### Section 3 (First wrong turn)
- This section needs at least one direct quote (depersonalized). Without a quote it reads like reverse-engineered justification.
- The wrong turn must be specific. "We didn't think about X" is weak. "We named the abstraction `Task` and immediately couldn't explain what `Task` was" is strong.

### Section 4 (Concept cleanup)
- Often a small 3-column comparison table (kind / tool / ID space).
- Don't lecture the reader on why naming matters. Show the before-and-after.

### Section 5 (Wider scope)
- Two-column "X vs Y runtime" tables work well here.
- Explicitly state why the two flavors can't share runtime.

### Section 6 (Current architecture)
- Component list as a literal block (`text` code block), then prose for each component.
- Diagram 1 goes here. The diagram should show one full lifecycle, not a static component graph.
- Always include 2-3 sentences after the diagram explaining the non-obvious nodes.

### Section 7 (Boundaries)
- This is where invariants get stated explicitly. Use blockquote.
- Diagram 2 should show the swap / cleanup / failure path as a numbered sequence.

### Section 8 (Deep dive)
- Pick one thing where the reasoning is non-obvious. Don't try to deep-dive everything.
- Often the section that justifies the most surprising design decision.

### Section 9 (Rejected)
- Each rejection: name the proposal, give the explicit reason (quoted if possible), state what was kept instead.
- 4-6 rejections is the sweet spot. Less makes the design look uncontested; more reads like padding.

### Section 10 (Incident retro)
- Format per incident: phenomenon (1-2 sentences) → discovery (how it surfaced) → fix → invariant exposed.
- End the section with a small "incidents → invariants" recap table.

### Section 11 (Surface)
- Compare to 1-2 peer products. State the chosen reference and why.
- List 2-4 things explicitly NOT done with reasons.

### Section 12 (Tradeoff table)
- Be ruthless about column count. 3 systems × 15-20 dimensions is the limit before the table breaks.
- Last 2 rows of the table should summarize ("this system is closer to X on lifecycle, closer to Y on UI").

### Section 13 (Limits)
- Don't apologize. State each limit factually.
- End with a 4-5 item priority order — not a roadmap with dates.

## Prune rules for shorter retros

If the user asks for a leaner version:

| Drop priority | Sections | When to drop |
|---|---|---|
| 1 (drop first) | 11 (Surface), 12 (Tradeoff table) | When the retro is internal-only and there's no peer product comparison to make |
| 2 | 5 (Wider scope) | When the system genuinely was scoped to one runtime from day one |
| 3 | 8 (Deep dive) | When the architecture is small enough that section 6 covered everything |
| 4 (last to drop) | 9 (Rejected), 10 (Incident) | These are what makes a retro a retro. If both are gone, you're writing a README, not a retrospective. |

## Pure incident-retro variant (6-8 sections)

For a single incident or focused bug fix:

```
1. TL;DR
2. Phenomenon — what users / monitors saw
3. Timeline — discovery → escalation → fix
4. Root cause analysis — the actual bug, not the symptom
5. Fix — what was changed, with diff scope
6. Why not the alternative fixes — what was considered and rejected
7. Invariants now in place — what won't regress
8. Action items — fully scoped, with owners
```

Even this short variant retains the "rejected alternatives" section. That's the part that prevents future engineers from re-litigating the same decision.

## Anti-patterns

- **Generating a perfect skeleton without showing the user**: lock in the structure with `AskUserQuestion` first. Choosing 10 vs 13 sections is a real decision.
- **Identical section length across the doc**: section 6 (architecture) and section 12 (table) should be the long ones. Sections 1, 11, 13 should be short.
- **Putting incident retros (section 10) at the end as an afterthought**: they belong in the middle, between architecture (where they're generated) and roadmap (where they shape priorities).
- **Cross-referencing future sections too aggressively**: "we'll see in section 7 why this matters" twice per page is fine. Five times means the order is wrong.
