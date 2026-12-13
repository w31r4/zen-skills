# Visual conventions for mermaid diagrams

Rules for color, shape, and symbol usage. These must stay consistent across all diagrams in a single document.

## Why consistency matters

When a document has 5+ diagrams, readers skim through them. They build muscle memory: "红色 = 拒绝", "紫色虚线 = passthrough", "★ = 有下钻空间". If you break that muscle memory in figure 7 by using red for something other than deny, you've made the whole document harder to read.

Rule of thumb: if you find yourself wanting to re-invent a color for one diagram, stop and use the existing palette. If that palette doesn't cover your case, add a new color to the global palette (in `assets/classdef-palette.md`) and use it consistently thereafter.

## Terminal color semantics (the most important rule)

Every decision flow ends in one of three states. These three colors are sacrosanct:

- 🔴 **DENY** — `fill:#fca5a5,stroke:#991b1b`
- 🟠 **ASK** — `fill:#fdba74,stroke:#9a3412`
- 🟢 **ALLOW** — `fill:#a7f3d0,stroke:#065f46`

If your flow has a fourth state (like "passthrough to next layer"), give it a clearly different color:

- 🟣 **passthrough** — `fill:#e0e7ff,stroke:#4338ca,stroke-dasharray:4 2` (purple dashed, visually distinct from the three terminals)

## Mode / layer colors

These colors mark what layer or mode a node belongs to:

| Concept | Color | Hex | When to use |
|---|---|---|---|
| Hook layer | 🟡 | `#fde047` | PreToolUse / PostToolUse / PermissionRequest hooks; anything in the "before/after main flow" layer |
| TUI / interaction | 🟠 | `#fdba74` | Ask panel, user interaction, TUI checker |
| auto mode / classifier | 🔵 | `#93c5fd` | AI classifier decisions, auto mode state machine |
| plan mode / overlay | 🟣 | `#c4b5fd` | plan mode overlay, saved state |
| bypass / dangerous | 🔴 | `#fca5a5` | bypass short-circuit, unsafe fast allow |
| sandbox | 🟦 | `#67e8f9` | sandbox isolation layer, sandbox auto-allow |
| acceptEdits / fast-path | 🟢 | `#a7f3d0` | acceptEdits, project-internal read fast path |
| polymorphic entry | 🔵 light | `#bfdbfe` | polymorphic dispatch points (tool.checkPermissions, etc.) |
| bypass-immune zone | 🔴 light | `#fee2e2` | subgraph background for "can't be bypassed" checks |
| Stage background | 🟡 light | `#fef3c7` | subgraph background for a processing stage (AST parse, etc.) |

See `assets/classdef-palette.md` for the exact classDef block.

## Special node types

### `★` polymorphic entry points

Any node that dispatches to different implementations based on type (polymorphism, switch statements, type assertions) should have `★` as the first character of its label. The label must also include either:

- A list of dispatch targets (for leaf polymorphic nodes)
- A "详见图 X" reference (for nodes that have a dedicated drill-down diagram)

Example:
```
S1C[★ Step 1c · checkToolSpecific · engine.go L194-220<br/>━━━━━━━━━━━<br/>5 路分派:<br/>① Write/Edit → checkWritePermission 图 3.1<br/>② Read → checkReadPermission<br/>③ Glob/Grep → checkPathReadPermission 图 3.2<br/>④ Bash → checkBashPermission 图 4<br/>⑤ mcp__* → Allow (MCP passthrough)]
```

### `⚠` conditional nodes

Nodes that are only executed under certain conditions (e.g., "only runs when parse-unavailable"). Mark with `⚠` prefix and explain the condition in the label.

### `{{ ... }}` hexagon: key decision points

Use for the single most critical decision point in a diagram. Examples:
- `★ Step 2a · Mode bypass?` — the bypass short-circuit in an evaluate chain
- `Final decision` — the point where allow/ask/deny gets returned

Don't overuse. If every decision is a hexagon, none of them stand out.

### `[/ ... /]` parallelogram: virtual / external nodes

Use for things that aren't part of the code being documented but affect the flow:
- User UI interaction ("Bubble Tea 用户键盘交互 · ~非权限代码~")
- External service calls
- OS / kernel calls

Pair with `virtualUI` classDef (white background, dashed border):
```
USER_UI[/"Bubble Tea 用户键盘交互<br/>~非权限代码~"/]
```

### `[( ... )]` database: persistence targets

Use for files / databases the flow writes to:
```
FILE_LOCAL[(project/.platform/settings.local.json)]
```

## Subgraph patterns

### `🛡 Bypass-Immune Zone`

A red-background subgraph wrapping checks that cannot be bypassed even in bypass mode. The title includes 🛡 and an explicit "X 绝不能绕过" phrase.

```
subgraph IMMUNE ["🛡 Bypass-Immune Zone · ModeBypass 绝不能绕过这一层"]
    direction TB
    S1A{1a · 整工具 deny rule?}
    S1B{1b · 整工具 ask rule?}
    S1C[1c · tool.checkPermissions]
    ...
end
```

Use classDef `immune` for the subgraph style.

### `Stage A · XXX`

A yellow-background subgraph wrapping a phase of processing. Useful for multi-phase pipelines (parse stage vs. analysis stage).

```
subgraph STAGE_A [Stage A · AST Parse & Triage · L1663-1807]
    direction TB
    ...
end
```

Use classDef `stageBg` for the subgraph style.

### Layered architecture subgraphs

For overview diagrams, wrap each architectural layer in its own subgraph:

```
subgraph L0 ["Layer 0 · PreToolUse Hook"]
    ...
end

subgraph L1 ["Layer 1 · Tool Facade"]
    ...
end

subgraph L2 ["Layer 2 · Engine"]
    ...
end

subgraph L3 ["Layer 3 · Outer Shell Mode Layer"]
    ...
end

subgraph L4 ["Layer 4 · PostToolUse Hook"]
    ...
end
```

Each subgraph can have its own classDef color. See `references/diagram-patterns.md` for full layered examples.

## Edge conventions

### Solid vs dashed

- **Solid edges** = main flow path (happy path, the "most common" trajectory)
- **Dashed edges** (`-.->`) = short-circuit / exit / condition-triggered branch
- **Dotted edges** (`-..->`) with labels = specific branches that need a note

### Edge labels

Short and specific:
- `|yes|` / `|no|` for binary decisions
- `|match|` / `|miss|` for rule checks
- `|hit| / |no match|` for cache-style lookups
- `|too-complex|` / `|simple|` for AST states

Keep edge labels under 15 characters if possible. Put longer explanations in node labels, not edge labels.

### Terminal edges

All paths to a terminal node (DENY / ASK / ALLOW) should be **dashed** to indicate "short-circuit exit":

```
S1A -. hit .-> DENY
S1B -. hit .-> ASK
S1C --> S1D   (main flow, not short-circuit)
```

## Layout direction

- **`flowchart TD`** (top-down) — default for most flows. Good for "top-to-bottom sequence"
- **`flowchart LR`** (left-right) — for horizontal processes or where there are many parallel branches
- **`sequenceDiagram`** — for time-ordered function calls, especially nested or recursive invocations
- **`stateDiagram-v2`** — for state machines (not flows with terminals)

Default to `flowchart TD` unless you have a specific reason otherwise. Mixing directions in a single document is OK.

## Common anti-patterns

### Anti-pattern: terminal colors vary between diagrams

**Bad**: Figure 1 uses red for "block", figure 3 uses red for "error", figure 5 uses red for "stop".
**Fix**: Pick one meaning per color and stick with it.

### Anti-pattern: bold node labels everywhere

Overuse of `**bold**` in mermaid labels flattens the hierarchy. Bold should mark the 1-2 most important tokens in a label, not everything.

### Anti-pattern: multi-line labels without separators

**Bad**: `[1c · tool.checkPermissions · L1208 · Bash → 17 Pass]`
**Good**: `[★ 1c · tool.checkPermissions · L1208<br/>━━━━━━━━━━━<br/>Bash → 17 Pass 详见图 7]`

Use `<br/>` for line breaks and `━━━━━━` as a visual separator between the title and the details.

### Anti-pattern: `\n` instead of `<br/>` for line breaks (never do this)

**Bad**: `A[(平台本地表\n早已空置)]`
**Good**: `A[(平台本地表<br/>早已空置)]`

Whether `\n` gets auto-converted to a line break is **inconsistent across node shapes and renderers** — flowchart node labels in some mermaid-cli versions silently convert it, but `stateDiagram-v2` `note` blocks do not (confirmed: `\n` stays a literal two-character string in the rendered output), and the live renderer the user saw this in did not either. Don't rely on version-dependent auto-conversion. **Never write `\n` inside any mermaid code block, in any node shape, edge label, or note. Always use `<br/>` explicitly.** Before showing a diagram to the user, `grep -n '\\n' <file>` inside the mermaid code fences should return nothing — if it does, that line has this bug.

### Anti-pattern: mixing inline dotted-label syntax with a pipe label on the same edge

**Bad**: `A -.放弃.->|投入大改造| B` — this combines two different edge-label syntaxes (`-.text.->` inline dotted label, and `|"text"|` pipe label) on one edge. Mermaid's parser rejects this with a `Parse error ... got 'PIPE'`.

**Good**: pick one style per edge and don't mix them:
- Dashed edge with a pipe label: `A -.->|"放弃：投入大改造"| B`
- Or an inline dotted label with no pipe: `A -- 放弃：投入大改造 --> B` (solid) — not combined with a trailing `|label|`

Standardize on `-->|"label"|` for solid edges and `-.->|"label"|` for dashed/short-circuit edges throughout a document. Never write `-.text.->|...|` (dotted-with-inline-text followed by a pipe).

### Anti-pattern: inconsistent node shape usage

**Bad**: Rectangles, rounded rectangles, and stadiums used randomly.
**Good**: Pick a convention. E.g.:
- `([ ])` stadium for entry / terminal
- `[ ]` rectangle for process step
- `{ }` rhombus for decision
- `{{ }}` hexagon for KEY decision only
- `[/  /]` parallelogram for external

And stick to it across the entire document.

### Anti-pattern: too many edges from one node

If a node has > 5 outgoing edges, it's usually too abstract. Either split the node into multiple nodes or use a subgraph to group related outputs.

### Anti-pattern: crossing edges

Mermaid's auto-layout sometimes creates edges that visually cross. If you see a lot of crossings:
- Try `flowchart LR` instead of `flowchart TD`
- Reorder node declarations (mermaid respects source order for layout hints)
- Split the diagram into multiple smaller ones

## Dimension limits

Keep diagrams manageable:
- **Main figures**: 10-25 nodes is ideal, 30+ starts to feel cramped
- **Detail figures**: 5-15 nodes
- **Sequence diagrams**: 5-8 participants, 10-15 messages
- **State machines**: 4-8 states

If a diagram has 40+ nodes, it's usually trying to show too much. Split it.
