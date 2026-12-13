# Material Mining

How to recover decision-time material that wasn't captured in design docs.

## What you're mining for

Design docs record conclusions. They rarely record:

- The user's confused question that triggered the redesign
- The exact moment someone realized "the name we picked was wrong"
- The proposal that was considered for an hour and rejected
- How a bug was discovered (the doc only records what was fixed)
- Why one tool's pattern was rejected as a model

These are the parts that make a retrospective worth reading. They typically live in:

- Session rollouts (`~/.codex/sessions/YYYY/MM/DD/rollout-*.jsonl`, Claude Code transcript stores, Cursor history)
- PR review comments
- Internal chat threads
- The user's own scratch notes

If the user volunteers any of these, mine them before drafting prose.

## Scale problem

Session rollouts are typically 30-100MB JSONL files. You cannot read them inline. Spawn a research subagent with a focused prompt and let it do the grep + extraction.

## How to spawn the mining agent (fire-and-forget, not block-and-wait)

This is the only step in the skill where you'll spawn a subagent. Do it as a **background agent** and let the notification drive your next step — do **not** spawn and immediately block.

```
Agent({
  subagent_type: "general-purpose",
  description: "Mine session rollouts for retro material",
  prompt: <see template below>,
  run_in_background: true,         // <- important
})
```

Once spawned, switch to **independent work that doesn't depend on the mining result**:

- Re-read the existing markdown docs more thoroughly than your initial pass.
- Draft the section skeleton from `skeleton-template.md` and pitch it to the user.
- Sketch the diagrams' shape and pick which sections each diagram supports.
- Update or write the `current/README.md` index for where the new doc will live.

When the `<task-notification>` arrives, `Read` the output file (path is in the notification) and continue. **Avoid** these footguns:

- `BackgroundTaskOutput(task_id, block=true)` immediately after spawn — that defeats the purpose of background mode and reduces it to a synchronous RPC. Only use `block=true` after you've genuinely run out of independent work, with a bounded timeout.
- Spawning multiple mining agents in parallel and then `Promise.all`-style waiting on all of them. If you need multiple cuts of the same rollout, prefer one focused agent over fan-out.

> **Meta-principle for tool design (relevant if you're documenting an agent system).** The `block=true` footgun is a specific instance of a broader rule: **once a system has a completion-notification channel, read/query tools should default to non-blocking**. Otherwise a casual "check status" call silently turns the async task back into a synchronous join. Claude Code's `TaskOutput` defaults `block=true` because it has no notification channel; 目标平台 has `<task-notification>`, so its `BackgroundTaskOutput` defaults `block=false`. When you write a retrospective that touches default values, surface the notification-channel premise — without it the default looks arbitrary.

The mining step typically takes 1-5 minutes depending on rollout size. That is exactly the right window to lock in the skeleton with the user via `AskUserQuestion`.

## Subagent prompt template

Use this template when spawning the mining agent. Customize the bracketed parts.

```
Background: User [name] designed [system] over the past few weeks via [Codex / Claude Code / etc.]. I'm writing a single authoritative retrospective document and need to extract decision-time material that wasn't captured in the existing markdown docs.

Existing docs are in [path]. They already cover:
- [bullet list of conclusions you've already read]
- [...]

Do not re-summarize these. Your job is to find narrative supplements:

1. **Direct quotes**: things the user said in chat that show confusion, correction, force of judgment. Casual / informal / native-language quotes are fine — keep them as-is.
2. **Going wrong → being pulled back**: specific moments where the agent went down a wrong path and the user corrected course. Include both the wrong direction and the correction.
3. **Rejected proposals**: designs that were considered and dropped, with the explicit reason given at the time.
4. **Bug / incident discovery paths**: not the fix (already in docs), but how the bug was first noticed and how blame was triaged.
5. **Naming evolution**: were there other names tried first? Why was the final name chosen?
6. **Comparison-tool commentary**: what did the user say about [Claude Code / Codex / other tool] when borrowing or rejecting their patterns?

Files to analyze (by relevance):
1. [path/to/most-relevant-rollout.jsonl] (size, why most relevant)
2. [path/to/secondary-rollout.jsonl] (...)

Format: each rollout line is a JSON object. Use grep + jq to extract user/assistant messages. Useful keywords:
- [system-specific terms]
- [naming variants the user might have tried]
- Native-language judgment words (in Chinese: 不对, 走偏, 重命名, 决定, 别做; English: wait, no, actually, let's not, scrap that)

Output requirements:
- Report in [user's native language]
- Organize by the 6 categories above
- Each finding: one quote (verbatim, in original language) + source file + approximate line number
- Do NOT repeat anything already documented in the markdown above
- Cap at ~1500 words; prefer 5-10 high-density findings over a long list

This is research only. Do not write any code, do not modify any files.
```

## What to do with the result

The subagent typically returns 5-10 findings. Read them carefully and decide:

1. Which ones go straight into the doc as quotes (with depersonalization per `preferences.md`).
2. Which ones inform the *framing* of a section even if not quoted (e.g., "the user was confused by X" → the section should explain X clearly without saying "the user was confused").
3. Which ones reveal a structural truth you missed (e.g., the user spent a whole hour debating naming → the doc needs a "naming evolution" subsection you didn't plan).

If a finding contradicts what the existing docs say, flag it to the user — the docs may be stale, or the rollout may capture a since-reversed decision.

## When the user has no rollouts

If the user hasn't pointed at any session history, ask once: "Do you have a [Codex session / Claude Code transcript / chat log] from when you were building this? It usually has the decision-time conversations that don't make it into the design docs."

If the answer is no, work from the docs alone. Explicitly tell the user that sections 9 (rejected) and 10 (incident retro) will be thinner because the source material isn't there — don't fabricate either.

## Anti-patterns

- **Reading the rollout inline**: it'll exhaust context and you'll only see a tiny window. Always delegate to a subagent.
- **Asking the subagent to "summarize the conversation"**: that produces low-density output that overlaps with what's already documented. Always ask for *narrative supplements* with explicit categories.
- **Quoting verbatim with personal nicknames or emotional fillers**: see `preferences.md` for the depersonalization rule.
- **Treating subagent findings as sealed truth**: the agent's line numbers may be approximate, the quote may be slightly paraphrased. If you'll quote it in the final doc, ask the user to confirm or grep the exact phrase yourself.
