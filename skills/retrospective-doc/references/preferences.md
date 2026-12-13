# User Preferences and Error Prevention

This skill is tuned for users who value the following preferences. Many of them are inherited from how this skill was originally extracted — but they generalize to most engineering retrospectives.

## Conservative scope

The user expects you to do exactly what was asked, not what you think would be more impressive. In the retrospective context this means:

- Don't add a section the user didn't agree to. If you spot a missing section, surface it as a question.
- Don't expand "write me a doc" into "write me a doc plus refactor the code plus open a PR". Stop at the doc.
- When the user says "directional change X", that's not a license to make 5 related changes. Quote the intended change scope before drafting.
- If the doc could be 600 lines or 1200 lines, default to the shorter one and ask before expanding.

A common failure mode: drafting a 1500-line "comprehensive" version when the user wanted a 600-line "authoritative overview". Always pitch the target length in the skeleton sign-off.

## Anti-fabrication

Never invent specifics:

- Durations ("we worked on this for 3 weeks" — unless documented somewhere)
- Counts ("there are 5 review comments" — unless you read them)
- Sizes ("output truncates at 100MB" — unless you read the constant)
- Version / date specifics ("in v0.9.28 we shipped..." — unless verified from changelog or git tag)
- Names of people / roles ("the reviewer said..." — unless the rollout has the name)

Safe alternatives:

- "early in the implementation" instead of "in the first week"
- "an earlier review" instead of "the second review on April 23"
- "the output is truncated at a documented limit" instead of "100MB"
- "the previous version" instead of "v0.9.28"

If the user is going to act on the doc (e.g., showing it to someone, basing a decision on it), every specific number must be verifiable. The reader will trust quotes and numbers; abuse of that trust hurts the document.

## Quote handling — depersonalize by default

When a user-volunteered quote enters the doc:

| Step | Rule |
|---|---|
| 1 | Strip first-person pronouns. `我觉得` → `项目作者认为`, `I think` → `the author judged`. |
| 2 | Strip nicknames and pet names. `宝宝` → omit. `老板` → `决策者`. |
| 3 | Strip emotional fillers. `我擦` → omit. `wtf` → omit. `好烦` → omit. |
| 4 | **Keep the force of the judgment.** Don't soften "this is wrong" into "this might benefit from reconsideration". |
| 5 | Mark the quote with blockquote `> ...` or single quotes inside the prose. Don't pretend it's prose. |

Always confirm with the user before drafting whether the quote treatment is verbatim, depersonalized, or paraphrased. Defaulting to depersonalized is safest for docs intended for an audience beyond the user.

## Root cause over patches

The user prefers root-cause explanations. In the retrospective context:

- Section 10 (incident retro) should explain the underlying invariant that was missing, not just "we added a nil check".
- Section 9 (rejected) should give the design-level reason for rejection ("multiple IDs add cognitive cost without control benefit"), not the surface reason ("we didn't have time").
- When describing a fix, end with "the invariant now in place" — that generalizes the fix to future bugs.

A doc that explains "what we changed" is a changelog. A doc that explains "why this had to change" is a retrospective.

## Render-correct diagrams

A diagram that fails to render is worse than no diagram. Before declaring a diagram done:

1. Grep for the parallelogram-slash trap (`references/diagram-decisions.md` Pitfall 1).
2. Grep for unescaped `<` in node labels.
3. Render once in a markdown preview if available.

If the diagram is non-trivially complex and you're unsure it'll render, ask the user to paste it into a renderer before merging.

## Cross-reference hygiene

If you reference `current/foo.md` from inside the new doc, verify the file exists:

```bash
ls /path/to/dir/foo.md  # via Bash, or use Read directly
```

Stale cross-refs are one of the most common things readers complain about. They break trust in the rest of the doc.

## Don't ask "is this OK" — ask the actual choice

When you need user input, frame it as a choice between concrete options, not a yes/no. Use the `AskUserQuestion` tool with 2-4 options.

Bad: "Does this skeleton look right?"
Good: "Should I drop sections 9 and 10, or keep them at full length?"

The user's time is finite. Open-ended questions force them to do work that should be yours.

## When in doubt about scope

If you find yourself doing something the user didn't explicitly ask for, stop. Ask. The cost of asking is one round-trip; the cost of an unwanted 1000-line addition is much higher.

This is especially important after the skeleton is locked in. Once the user has signed off on a 13-section structure, do not silently add a 14th.

## Structured incident reports

When the retro is for a bug or incident, the user expects this exact structure:

```
现象 / Phenomenon
怎么发生 / How it happened
为什么发生 / Why it happened (root cause)
怎么复现 / How to reproduce
值不值得修 / Worth fixing? (yes / no, with reason)
修了的副作用 / Side effects of the fix (if fixed)
```

"Not fixing" is a legal answer if the trigger condition is rare and the impact is bounded. Don't default to recommending a fix.

## Anti-patterns specific to retrospectives

- **Sanitizing the story to make it look planned**: real designs evolve through wrong turns. A doc that pretends every decision was foreseen is less useful and less believable.
- **Treating the rollout as canonical**: rollouts capture conversations, not commits. The actual code may differ. Verify before quoting.
- **Asking for permission to use the user's quotes**: you should have asked once at skeleton sign-off how to handle quotes. Don't re-ask each time.
- **Embedding internal Slack / chat content without thinking about audience**: if the doc might be shared beyond the team, scrub identifying details.
