# Diagram Decisions

When to draw, how many to draw, and which mermaid syntax silently breaks.

## When to draw at all

Draw a diagram when **at least one** is true:

- The flow has branching (if/else, polymorphic dispatch).
- There are 4+ stages in a pipeline.
- There are concurrent participants whose handoff is non-obvious.
- The boundary case (cleanup, swap, failure) has 5+ ordered steps.

Don't draw when:

- The structure is "3 components that talk to each other" — a sentence beats a diagram.
- Everything is sequential with no branching — bullets beat a diagram.
- You'd need to label every edge with text to make it readable — that's a sign the diagram should be split.

## How many

For a 13-section retrospective: **2-3 mermaid diagrams**, plus 0-2 ASCII boxes.

| Diagram # | Purpose | Section |
|---|---|---|
| 1 | Unified main lifecycle: request → execution → terminate → notify → consume. Branches inside subgraphs, not as separate diagrams. | 6 (Architecture) |
| 2 | Boundary case: session swap / cleanup / failure path. Numbered steps. | 7 (Boundaries) |
| 3 | One subsystem deep dive (notification routing / permission pipeline / etc.) | 8 (Deep dive) |

If you find yourself wanting a 4th or 5th, the doc is doing too much; consider splitting into multiple docs or pruning sections.

## ASCII vs mermaid

Use **ASCII boxes inside a `text` code block** when:

- 3-5 components with no flow logic.
- Listing component responsibilities (use indentation, not boxes).

Use **mermaid** when:

- Flow logic exists.
- Subgraphs are needed (stage grouping).
- Multi-color classDef adds meaning (poly node, key node, terminal nodes).

ASCII boxes render in every viewer including plain `cat`. Mermaid only renders in markdown viewers that support it. If the doc will be read in plain terminals, prefer ASCII.

## Color palette

If the project has the `code-flow-diagrams` skill installed, reuse its classDef set verbatim for visual consistency. Standard palette:

```
classDef baseline   fill:#eee,    stroke:#333,    stroke-width:1px
classDef poly       fill:#bfdbfe, stroke:#2563eb, stroke-width:2px, color:#1e3a8a
classDef keyNode    fill:#fca5a5, stroke:#7f1d1d, stroke-width:3px, color:#450a0a
classDef stageBg    fill:#fef3c7, stroke:#ca8a04, stroke-width:1px
classDef autoMode   fill:#93c5fd, stroke:#2563eb, stroke-width:2px, color:#1e3a8a
classDef allowTerm  fill:#a7f3d0, stroke:#065f46, stroke-width:2px, color:#064e3b
classDef denyTerm   fill:#fca5a5, stroke:#991b1b, stroke-width:2px, color:#7f1d1d
classDef askTerm    fill:#fdba74, stroke:#9a3412, stroke-width:2px, color:#7c2d12
classDef virtualUI  fill:#fff,    stroke:#6b7280, stroke-width:2px, stroke-dasharray:5 5, color:#374151
linkStyle default stroke:#6b7280, stroke-width:1.5px
```

Conventions:

- `baseline` — generic node
- `poly` — polymorphic dispatch (Bash vs Agent, dispatch on type)
- `keyNode` — the one or two nodes the prose calls out by name afterward (mark with `★` in the label)
- `stageBg` — used on subgraph IDs to background-color stages
- `autoMode` — async / notification / queue nodes
- `allowTerm` / `denyTerm` / `askTerm` — terminal states
- `virtualUI` — entry/exit nodes that are not part of the runtime (model, user, host)

Keep edges grey. Only nodes get color.

## Mermaid syntax pitfalls (ranked by silent-break risk)

### Pitfall 1 (high risk) — parallelogram with `/` in the text

The `[/...../]` shape is parallelogram. Mermaid uses `/` as the closing delimiter, so any `/` inside the text breaks parsing **silently**:

```
WRONG:  C4[/TUI: /ps · /stop/]            -- breaks; mermaid sees the / as terminator
RIGHT:  C4[/TUI · ps command · stop command/]
RIGHT:  C4["TUI: /ps · /stop"]            -- if you must keep the /, switch to rectangle with quotes
```

Same risk applies to `[/clear`, `[/api/v1`, file paths, etc. **Grep for `\[/[^]]*/[^]]*/\]` before declaring a diagram done.**

### Pitfall 2 (high risk) — angle brackets in node text

`<task-notification>`, `<system-reminder>`, `<thinking>` need HTML-entity escaping inside node labels:

```
WRONG:  F3[投递 <task-notification> 给当前 Agent]
RIGHT:  F3[投递 &lt;task-notification&gt; 给当前 Agent]
```

### Pitfall 3 (medium risk) — quoted strings vs raw labels

Most node shapes accept either raw text or quoted text. Quoted is more permissive (allows special chars), but inconsistency across nodes in the same diagram becomes a maintenance issue. Pick one style per diagram and stick to it.

### Pitfall 4 (medium risk) — subgraph titles need quoting if they contain special chars

```
WRONG:  subgraph LAUNCH [Stage 1 · 同步启动 · 父 agent 立刻拿到 launch result]
RIGHT:  subgraph LAUNCH ["Stage 1 · 同步启动 · 父 agent 立刻拿到 launch result"]
```

The `·` (middle dot) is fine, but defensive quoting of subgraph titles is a good habit.

### Pitfall 5 (low risk) — `{` and `}` in regex / Go interface notation

Inside node labels, `{` introduces a rhombus. To use literal braces, switch to a different shape:

```
WRONG:  L1{interface{} dispatch}
RIGHT:  L1["interface{} dispatch"]
```

### Pitfall 6 (low risk) — long edge labels with line breaks

`<br/>` works inside node labels, but on edge labels the support varies. Keep edge labels short (3-5 words). If you need more, put the explanation in prose after the diagram.

## Pre-commit checklist for every diagram

Before declaring a diagram done:

1. Grep for `\[/[^]]*/[^]]*/\]` — must return nothing.
2. Grep for `<[a-z]` inside node labels — escape with `&lt;`.
3. Eyeball-render in a markdown preview (VS Code preview, GitHub render, etc.) — don't ship a diagram you haven't rendered once.
4. Verify every classDef referenced in `class X foo` is actually defined at the top of the diagram.
5. Verify every node referenced in an edge or a `class` line is actually defined.

If `mmdc` is installed locally, run it as a final check:

```bash
echo '<your mermaid block>' | mmdc -i /远端分支 -o /tmp/test.svg
```

## When to defer to code-flow-diagrams

If the diagram is a pure code path (function call tree, decision tree, dispatch graph) with no narrative around it, the right tool is the `code-flow-diagrams` skill, not this one. The retrospective doc skill expects diagrams to be *embedded in prose* and to support the storyline. A standalone code path diagram belongs in its own doc.
