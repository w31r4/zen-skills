# Standardized mermaid classDef palette

Copy this block verbatim into every diagram. Consistency across diagrams is more valuable than per-diagram customization.

## The block (copy this)

```
classDef baseline fill:#eee,stroke:#333,stroke-width:1px
classDef poly fill:#bfdbfe,stroke:#2563eb,stroke-width:2px,color:#1e3a8a
classDef keyNode fill:#fca5a5,stroke:#7f1d1d,stroke-width:3px,color:#450a0a
classDef immune fill:#fee2e2,stroke:#dc2626,stroke-width:1px
classDef stageBg fill:#fef3c7,stroke:#ca8a04,stroke-width:1px
classDef hook fill:#fde047,stroke:#ca8a04,stroke-width:1px,color:#422006
classDef tuiLayer fill:#fdba74,stroke:#ea580c,stroke-width:1px,color:#7c2d12
classDef autoMode fill:#93c5fd,stroke:#2563eb,stroke-width:2px,color:#1e3a8a
classDef planMode fill:#c4b5fd,stroke:#7c3aed,stroke-width:2px,color:#2e1065
classDef bypass fill:#fca5a5,stroke:#dc2626,stroke-width:2px
classDef sandbox fill:#67e8f9,stroke:#0891b2,stroke-width:2px
classDef acceptEditsNode fill:#a7f3d0,stroke:#059669,stroke-width:2px,color:#064e3b
classDef denyTerm fill:#fca5a5,stroke:#991b1b,stroke-width:2px,color:#7f1d1d
classDef askTerm fill:#fdba74,stroke:#9a3412,stroke-width:2px,color:#7c2d12
classDef allowTerm fill:#a7f3d0,stroke:#065f46,stroke-width:2px,color:#064e3b
classDef passthrough fill:#e0e7ff,stroke:#4338ca,stroke-width:2px,stroke-dasharray:4 2,color:#312e81
classDef virtualUI fill:#fff,stroke:#6b7280,stroke-width:2px,stroke-dasharray:5 5,color:#374151
classDef deadCode fill:#f3f4f6,stroke:#9ca3af,stroke-width:1px,stroke-dasharray:5 5,color:#6b7280
classDef abort fill:#7f1d1d,stroke:#450a0a,stroke-width:3px,color:#fff
classDef decision fill:#9ca3af,stroke:#1f2937,stroke-width:2px,color:#fff

linkStyle default stroke:#6b7280,stroke-width:1.5px
```

## What each class means

| Class | Color | Purpose | Examples |
|---|---|---|---|
| `baseline` | 🔘 灰 | Default / plain nodes | 常规处理步骤、无特殊语义的流程节点 |
| `poly` | 🔵 浅蓝 | Polymorphic entry point | 根据类型分派的函数（`Engine.checkToolSpecific` 等）|
| `keyNode` | 🔴 深红六边形 | Critical decision point | bypass 短路点 · key mode 判断 |
| `immune` | 🔴 淡红背景 | Bypass-immune zone (subgraph) | safetyCheck · deny rule · 不可绕过的检查 |
| `stageBg` | 🟡 淡黄背景 | Stage / phase grouping (subgraph) | AST 分流 · 独立处理阶段 |
| `hook` | 🟡 黄 | Hook layer | PreToolUse / PostToolUse / PermissionRequest hooks |
| `tuiLayer` | 🟠 橙 | UI / interaction layer | TUI 面板、ask 交互节点 |
| `autoMode` | 🔵 蓝 | auto mode / classifier | AI classifier 决策、auto mode 流水线 |
| `planMode` | 🟣 紫 | plan mode / overlay | plan overlay、历史状态保存 |
| `bypass` | 🔴 红 | bypass / dangerous permissive mode | bypassPermissions 短路 |
| `sandbox` | 🟦 青 | Sandbox / isolation layer | sandbox auto-allow · 独立 pass |
| `acceptEditsNode` | 🟢 绿 | acceptEdits / fast-path permissive | 快速放行节点 · project 内读/写 |
| `denyTerm` | 🔴 红 | DENY terminal | 拒绝终态 |
| `askTerm` | 🟠 橙 | ASK terminal | 询问用户终态 |
| `allowTerm` | 🟢 绿 | ALLOW terminal | 放行终态 |
| `passthrough` | 🟣 紫虚线 | Passthrough / "pass to next layer" | 返回 nil / 继续外层判决 |
| `virtualUI` | ⬜ 白虚线 | Virtual boundary (not in your codebase) | 用户 UI 交互 · 外部系统 |
| `deadCode` | 🔘 灰虚线 | Dead code / not currently enabled | 代码已实现但主路径未调用 |
| `abort` | ⬛ 深红白字 | Hard termination | throw Error · 终止 agent |
| `decision` | 🔘 深灰白字 | Generic decision point | final Decision 节点 |

## Terminal color semantics (most important)

Use these three colors **consistently** for decision terminals across all diagrams:

- 🔴 **DENY** = `fill:#fca5a5,stroke:#991b1b` — 硬拒绝
- 🟠 **ASK** = `fill:#fdba74,stroke:#9a3412` — 问用户
- 🟢 **ALLOW** = `fill:#a7f3d0,stroke:#065f46` — 放行

If a document has 10 diagrams, all 10 should use the exact same terminal colors. This is the single most important consistency rule.

## Symbol conventions (used in node labels)

These go into node text, not in classDef:

- `★` prefix → node is a polymorphic entry with hidden depth, label must include "详见图 X" or a list of dispatch targets
- `⚠` prefix → conditional node (not every run reaches it)
- `↻` prefix → "keep original state / degrade" terminal
- `🛑` / `❓` / `✅` → DENY / ASK / ALLOW terminal markers
- `🛡` → bypass-immune zone label
- `{{ ... }}` → hexagon (key decision point)
- `[/ ... /]` → parallelogram (virtual / out-of-scope node)
- `[( ... )]` → database (persisted file / storage target)

## Node shape semantics

| Shape | Syntax | Meaning |
|---|---|---|
| Rectangle | `[text]` | Normal step / process |
| Rounded rectangle | `(text)` | Entry / terminal / state |
| Stadium | `([text])` | Start / end of flow |
| Hexagon | `{{text}}` | Key decision point |
| Rhombus | `{text}` | Conditional / branch |
| Parallelogram | `[/text/]` | Virtual / external |
| Database | `[(text)]` | Storage / persistence |
| Circle | `((text))` | Junction (rare) |

Consistency matters more than exhaustive usage. Pick a subset and stick with it. A typical well-formed diagram uses: `([ ])` for start/end, `{ }` for branches, `{{ }}` for key decisions, `[ ]` for steps, `[/ /]` for external.
