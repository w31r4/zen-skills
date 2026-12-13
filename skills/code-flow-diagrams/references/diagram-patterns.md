# Diagram pattern library

Composition templates for common diagram types. These are skeletons you can adapt. Each pattern includes the problem it solves, when to use it, and a working mermaid example.

## Pattern 1: Layered overview (the "main picture")

**Problem**: You need to show a multi-layer system (e.g., hook → tool facade → engine → outer shell → post-hook) in a single diagram without losing the layer boundaries.

**When**: Document figure 1 (the overview) for any complex pipeline.

**Key idea**: Each layer is a subgraph with its own color. Polymorphic entry points get `★` + cross-references to detail figures.

**Template**:

```mermaid
flowchart TD
    START([tool invocation])

    subgraph L0 ["Layer 0 · PreToolUse Hook"]
        direction TB
        L0_RUN[runHooks PreToolUse]
        L0_Q{hook blocks?}
        L0_RUN --> L0_Q
    end
    START --> L0_RUN

    subgraph L1 ["Layer 1 · Tool Facade"]
        L1_REQ["★ tool.PermissionRequest<br/>━━━━━━━━━━<br/>详见附录 D.1.1"]
    end
    L0_Q -->|no| L1_REQ

    subgraph L2 ["Layer 2 · Engine · 详见图 2"]
        L2_CHK["★ Engine.Check<br/>详见图 2 主判决链"]
    end
    L1_REQ --> L2_CHK

    DECISION{{final decision}}
    L2_CHK --> DECISION

    subgraph L3 ["Layer 3 · Outer Shell"]
        L3_POST[后处理: dontAsk / auto / headless]
    end
    DECISION --> L3_POST

    TOOL_EXEC[tool.Execute]
    L3_POST --> TOOL_EXEC

    subgraph L4 ["Layer 4 · PostToolUse Hook"]
        L4_POST[runHooks PostToolUse]
    end
    TOOL_EXEC --> L4_POST

    DONE([tool result])
    L4_POST --> DONE
    L0_Q -->|yes| DONE

    classDef hook fill:#fde047,stroke:#ca8a04,stroke-width:1px
    classDef facade fill:#c4b5fd,stroke:#7c3aed,stroke-width:2px
    classDef engineKey fill:#bfdbfe,stroke:#2563eb,stroke-width:2px
    classDef decision fill:#9ca3af,stroke:#1f2937,stroke-width:3px,color:#fff
    classDef terminal fill:#a7f3d0,stroke:#065f46,stroke-width:2px

    class L0_RUN,L0_Q,L4_POST hook
    class L1_REQ facade
    class L2_CHK engineKey
    class DECISION decision
    class START,DONE,TOOL_EXEC terminal
```

## Pattern 2: Bypass-immune zone

**Problem**: You need to visually convey "these checks cannot be bypassed even in bypass mode". Prose alone doesn't land — readers see the checks and assume they're normal.

**When**: Any permission system with a "bypass" mode that has exceptions. Also applies to any "override" mode with a deny list of overridable things.

**Key idea**: Wrap the immune checks in a red subgraph titled `🛡 Bypass-Immune Zone`. Put the bypass short-circuit node as a red hexagon **after** the immune zone, not before.

**Template**:

```mermaid
flowchart TD
    ENTRY([Engine.evaluate])

    subgraph IMMUNE ["🛡 Bypass-Immune Zone · bypassPermissions 绝不能绕过"]
        direction TB
        I1{1a · DenyRules 命中?}
        I2{1b · AskRules 命中?}
        I3{1c · safetyCheck?}
        I4{1c · tool deny?}

        I1 -->|no| I2
        I2 -->|no| I3
        I3 -->|no| I4
    end

    ENTRY --> I1

    BYPASS{{★ Step 2a · ModeBypass?}}
    I4 -->|no| BYPASS

    BYPASS_ALLOW([✅ ALLOW · bypass])
    BYPASS -->|yes| BYPASS_ALLOW

    S2B{Step 2b · AllowRules}
    S3[Step 3 · default ask]
    BYPASS -->|no| S2B
    S2B -->|miss| S3

    DENY([🛑 DENY])
    ASK([❓ ASK])
    ALLOW([✅ ALLOW])

    I1 -. hit .-> DENY
    I2 -. hit .-> ASK
    I3 -. yes .-> ASK
    I4 -. yes .-> DENY
    S2B -. hit .-> ALLOW
    S3 --> ASK

    classDef immune fill:#fee2e2,stroke:#dc2626
    classDef keyNode fill:#fca5a5,stroke:#7f1d1d,stroke-width:3px
    classDef denyTerm fill:#fca5a5,stroke:#991b1b,stroke-width:2px
    classDef askTerm fill:#fdba74,stroke:#9a3412,stroke-width:2px
    classDef allowTerm fill:#a7f3d0,stroke:#065f46,stroke-width:2px
    classDef bypassAllow fill:#fca5a5,stroke:#7f1d1d,stroke-width:3px

    class I1,I2,I3,I4 immune
    class BYPASS keyNode
    class DENY denyTerm
    class ASK askTerm
    class ALLOW allowTerm
    class BYPASS_ALLOW bypassAllow
```

**Note**: The bypass node's position is load-bearing. If you put it before the immune checks, you'll mislead readers into thinking bypass can skip them.

## Pattern 3: Polymorphic dispatch

**Problem**: A single function or interface point dispatches to different implementations based on type. Readers need to see both the dispatch logic AND the set of targets.

**When**: Type-switch statements, interface satisfaction checks, virtual function dispatch, tool name matching.

**Template**:

```mermaid
flowchart TD
    ENTRY([buildPermissionRequest])

    DISPATCH{"★ tool 实现 PermissionedTool?<br/>type assertion"}
    ENTRY --> DISPATCH

    CUSTOM["pt.PermissionRequest(input)<br/>━━━━━━━━━━<br/>tool 自定义权限请求 shape"]
    FALLBACK["tool.NewPassthroughPermissionRequest<br/>━━━━━━━━━━<br/>agent 层自动合成"]

    DISPATCH -->|是| CUSTOM
    DISPATCH -->|否| FALLBACK

    OUT[tool.PermissionRequest 结构]
    CUSTOM --> OUT
    FALLBACK --> OUT

    classDef entry fill:#e5e7eb
    classDef poly fill:#bfdbfe,stroke:#2563eb,stroke-width:2px
    classDef facade fill:#c4b5fd,stroke:#7c3aed,stroke-width:2px

    class ENTRY entry
    class DISPATCH,CUSTOM,FALLBACK,OUT facade
```

**Key elements**:
- The decision diamond uses `★` prefix to signal "this is the interesting node"
- Both target nodes list their purpose in the label, not just the function name
- Both targets flow into a merge node showing the common output type

## Pattern 4: 5-path sequential check (first match wins)

**Problem**: A function runs multiple checks sequentially, returning on first match. You need to show the order and the distinct outcomes of each check.

**When**: Path validation with multiple rules, content scanners, safety checks, rate limiters.

**Template** (adapted from `CheckWriteSafetyPaths`):

```mermaid
flowchart TD
    ENTRY([CheckWriteSafetyPaths · safety.go])

    LOOP_HINT[对每个 path variant 依次执行<br/>first match wins]
    ENTRY --> LOOP_HINT

    C1{1 · isUNCPath?}
    C2{2 · checkClaudeConfigPath?}
    C3{3 · hasSuspiciousPathPattern?}
    C4{4 · checkDangerousDirectory?}
    C5{5 · checkDangerousFile?}

    LOOP_HINT --> C1
    C1 -->|no| C2
    C2 -->|no| C3
    C3 -->|no| C4
    C4 -->|no| C5

    SAFE([✅ return nil · SAFE])
    C5 -->|no / next variant| SAFE

    T_UNC[1 · UNC blocked]
    T_CONFIG[2 · Claude/目标平台 配置]
    T_SUS[3 · 可疑路径]
    T_DIR[4 · 敏感目录]
    T_FILE[5 · 敏感文件]

    C1 -. yes .-> T_UNC
    C2 -. yes .-> T_CONFIG
    C3 -. yes .-> T_SUS
    C4 -. yes .-> T_DIR
    C5 -. yes .-> T_FILE

    UPSTREAM([❓ UNSAFE · return SafetyResult])
    T_UNC --> UPSTREAM
    T_CONFIG --> UPSTREAM
    T_SUS --> UPSTREAM
    T_DIR --> UPSTREAM
    T_FILE --> UPSTREAM

    classDef check fill:#fee2e2,stroke:#dc2626,stroke-width:2px
    classDef hardFail fill:#7f1d1d,stroke:#450a0a,stroke-width:2px,color:#fff
    classDef softFail fill:#fca5a5,stroke:#991b1b,stroke-width:2px
    classDef safeTerm fill:#a7f3d0,stroke:#065f46,stroke-width:2px
    classDef askTerm fill:#fdba74,stroke:#9a3412,stroke-width:2px

    class C1,C2,C3,C4,C5 check
    class T_UNC,T_SUS hardFail
    class T_CONFIG,T_DIR,T_FILE softFail
    class SAFE safeTerm
    class UPSTREAM askTerm
```

**Key elements**:
- Each check is a diamond
- Each "hit" branch goes to its own labeled terminal (so readers see which check caught it)
- All terminals funnel to a common upstream return
- Different severity levels get different colors (hard fail dark red, soft fail light red)

## Pattern 5: Sequence diagram for nested calls

**Problem**: You need to show that the same function gets called multiple times in one request, with different arguments. Flowcharts can't show time, sequence diagrams can.

**When**: Recursive dispatch, callback patterns, functions that are invoked both directly and indirectly.

**Template**:

```mermaid
sequenceDiagram
    participant Agent as Agent Loop
    participant Outer as 外壳 hasPermissionsToUseTool
    participant Inner as Inner 主判决链
    participant Tool as tool.checkPermissions<br/>(同一个函数)
    participant Classifier as auto mode classifier

    Agent->>Outer: 请求权限(FileEditTool, input)
    Outer->>Inner: Step 1: 调用 Inner
    Inner->>Tool: 第 1 次调用<br/>context.mode = 'auto'
    Note over Tool: 返回 'ask'
    Tool-->>Inner: ask
    Inner-->>Outer: 'ask'

    Outer->>Outer: Step 3: 进入 auto mode 子状态机

    rect rgb(254, 243, 199)
        Note over Outer,Tool: 🔁 嵌套引用 · 克隆 context
        Outer->>Tool: 第 2 次调用<br/>context.mode = 'acceptEdits'
        Note over Tool: 返回 'allow'
        Tool-->>Outer: allow
    end

    Outer-->>Agent: allow
```

**Key elements**:
- `rect rgb(...)` highlights the key step (the re-invocation in a different context)
- `Note over` annotations explain what happens at each step without cluttering the messages
- Use this when the point you're making is "this happens in a specific time order" — flowcharts don't convey time

## Pattern 6: State machine with degradation

**Problem**: You need to show a state machine where the system can get "stuck" in a degraded state and what breaks it out.

**When**: Rate limiters, retry logic, denial counters, circuit breakers.

**Template**:

```mermaid
stateDiagram-v2
    [*] --> Normal: session start

    Normal --> Normal: classifier approves (noop)
    Normal --> Denied: classifier blocks<br/>recordDenial++

    Denied --> Denied: another block<br/>counter++
    Denied --> Normal: approve<br/>recordSuccess (reset)

    Denied --> Degraded: counter >= threshold
    Degraded --> Normal: user manual confirm

    note right of Degraded
        auto mode 暂时失效
        降级到手动确认
        防止卡死 agent
    end note
```

**Key elements**:
- Three states: Normal, Denied, Degraded
- Self-loops on Normal and Denied show repeated behavior
- The degradation transition (`Denied → Degraded`) has a visible condition
- `note right of` explains why the degraded state exists

## Pattern 7: Conditional Pass (the `⚠` pattern)

**Problem**: One step in a linear flow only runs under certain conditions. A pure linear flowchart implies the step always runs.

**When**: Legacy fallback paths, debug-only checks, feature-flag-gated logic.

**Template**:

```mermaid
flowchart TD
    P4[Pass 4 · command operators]
    P5[⚠ Pass 5 · legacy misparsing<br/>L2078-2142<br/>仅 parse-unavailable 路径]
    P6[Pass 6 · split subcommands]

    P4 -->|parse-unavailable| P5
    P4 -->|simple · 跳过 Pass 5| P6
    P5 --> P6
```

**Key elements**:
- The conditional node has `⚠` prefix
- The label explicitly names the condition ("仅 parse-unavailable 路径")
- The entry edges are labeled with the condition (`|parse-unavailable|` vs `|simple · 跳过 Pass 5|`)
- The legend (in another reference file) explains `⚠ = Conditional Pass`

## Pattern 8: Dead code / disabled path

**Problem**: Some code is implemented but not currently reachable in the main path (feature flag off, callers not plugged in yet). You want to show it exists without implying it's active.

**When**: Documenting a codebase with half-finished features, disabled experiments, "soon-to-be-enabled" branches.

**Template**:

```mermaid
flowchart TD
    CREATE[CreateChildEngine<br/>isBackground=false]

    subgraph BG_BRANCH ["💤 background · engine 已支持但主路径未打开"]
        BG_NOTE[isBackground=true<br/>若启用: ShouldAvoidPrompts=true<br/>当前 buildChildAgent 只传 false]
    end

    CREATE -. 未启用分支 .-> BG_NOTE

    classDef deadCode fill:#f3f4f6,stroke:#9ca3af,stroke-width:1px,stroke-dasharray:5 5,color:#6b7280

    class BG_NOTE deadCode
```

**Key elements**:
- `💤` emoji marks the dead code region
- Dashed border + grey color signals "not active"
- Dashed edge from the live branch ("未启用分支")
- Label explicitly describes what would happen if enabled

## Pattern 9: Condition-filtered terminals

**Problem**: You have 6+ terminal states and want readers to see both the path to each one AND the "color-coded severity".

**When**: Multi-outcome decision trees where each outcome has different implications (write path with 7 different "why this was allowed" reasons).

**Template**:

```mermaid
flowchart TD
    ENTRY([checkWritePermission])

    D1{path DenyRules}
    D2{internal writable path}
    D3{session rule}
    D4{safetyCheck}
    D5{path AskRules}
    D6{acceptEdits fast path}
    D7{path AllowRules}

    ENTRY --> D1 -->|miss| D2 -->|no| D3 -->|miss| D4 -->|safe| D5 -->|miss| D6 -->|no| D7

    DENY([🛑 DENY · deny rule])
    ALLOW_INT([✅ ALLOW · internal path])
    ALLOW_SESSION([✅ ALLOW · session rule])
    ASK_SAFETY([❓ ASK · safetyCheck])
    ASK_RULE([❓ ASK · ask rule])
    ALLOW_FAST([✅ ALLOW · acceptEdits fast path])
    ALLOW_RULE([✅ ALLOW · allow rule])
    PASSTHROUGH([↓ passthrough])

    D1 -. hit .-> DENY
    D2 -. hit .-> ALLOW_INT
    D3 -. hit .-> ALLOW_SESSION
    D4 -. unsafe .-> ASK_SAFETY
    D5 -. hit .-> ASK_RULE
    D6 -->|yes| ALLOW_FAST
    D7 -->|hit| ALLOW_RULE
    D7 -->|miss| PASSTHROUGH

    classDef denyTerm fill:#fca5a5,stroke:#991b1b,stroke-width:2px
    classDef askTerm fill:#fdba74,stroke:#9a3412,stroke-width:2px
    classDef allowTerm fill:#a7f3d0,stroke:#065f46,stroke-width:2px
    classDef passthrough fill:#e0e7ff,stroke:#4338ca,stroke-dasharray:4 2

    class DENY denyTerm
    class ASK_SAFETY,ASK_RULE askTerm
    class ALLOW_INT,ALLOW_SESSION,ALLOW_FAST,ALLOW_RULE allowTerm
    class PASSTHROUGH passthrough
```

**Key elements**:
- Each terminal has a specific label explaining which branch got there
- Terminal colors match appendix C semantics (red/orange/green/purple)
- Passthrough (if applicable) is visually distinct from the three main terminals

## When to use which pattern

| Your situation | Pattern |
|---|---|
| Documenting the whole system at a glance | Layered overview (1) |
| Explaining "these rules can't be bypassed" | Bypass-immune zone (2) |
| Showing a `switch` or interface dispatch | Polymorphic dispatch (3) |
| Showing "try N checks in order, first hit wins" | 5-path sequential (4) |
| Showing that the same function gets called twice | Sequence diagram (5) |
| Showing retry / degradation / state transitions | State machine (6) |
| One step in a flow only runs sometimes | Conditional Pass (7) |
| Code that exists but isn't active | Dead code (8) |
| Many terminals with distinct reasons | Condition-filtered terminals (9) |

## Combining patterns

These patterns compose. A realistic document has:

- **Figure 1**: Layered overview (pattern 1) with `★` on the key polymorphic nodes pointing to detail figures
- **Figure 2**: Main judgment chain using bypass-immune zone (pattern 2) + polymorphic dispatch (pattern 3)
- **Figure 3+**: Detail figures using 5-path sequential (4), condition-filtered terminals (9), or sequence diagrams (5) as needed
- **Auxiliary figures**: State machines (6), dead code (8), conditional passes (7) as needed

Don't try to cram everything into one diagram. Split by purpose.
