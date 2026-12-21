# Agent 与 DSL

工具的抽象层次、原语组合、反馈、确定性约束与真实评测。原专题编号 31–32。

| Layer | Source | Core Insight |
|-------|--------|--------------|
| Agent & DSL | Guy Steele / SICP | Grow a small orthogonal core of primitives plus uniform composition; keep domain workflows out of the runtime core |
| Agent & DSL | Anthropic (ACI) vs. Codex-style minimal primitives / Rich Sutton | Balance curated ACI against minimal, capability-domain primitives + OS/sandbox governance; separate workflows from open agents by feedback speed and irreversibility |

## Agent & Tool DSL Lens

An agent runtime gives a probabilistic engine its DSL for observing and editing the world. Keep the kernel small and orthogonal while navigating the real tension between curated, scenario-split interfaces and minimal, model-native primitives:

- **Capability domains vs. GUI buttons (Codex vs. Claude Code tension)**: organize tools by **equal, orthogonal capability domains** (e.g., code/process execution, multi-agent coordination, visual observation) with minimal high-composition primitives lowered by adapters, rather than copying human GUI "one button per business scenario" menus; still invest in model-native formats (zero escaping tax, clear local side effects, actionable errors) where raw plumbing is error-prone.
- **Actuation + observation parity**: a model edits the world through both tool calls and honest state feedback; schemas must declare exact local side effects, bounds, and what acceptance does *not* guarantee.
- **Control vs. freedom boundary**: constrain with deterministic gates, hooks, or staged workflows when actions are **irreversible** or quality feedback is **slow, costly, or subjective**; prefer composable orthogonal primitives and open exploration when feedback is **fast, cheap, and verifiable**.
- **Empirical calibration & bounded compromise**: an elegant primitive that fails real evaluation is either ahead of current model capability or under-expressive; start from a clean foundation, measure real effectiveness, and when a pragmatic coupling or workaround is needed, mark it explicitly as a bounded escape hatch with a deletion condition.

Use these questions to examine the runtime, tool schemas, prompts, or orchestration hooks yourself. Trace a real call and compare what the tool promises with the effect the agent can observe.

1. **Abstraction altitude**: Does this parameter name a business scene or leak raw vendor wire steps, instead of an irreducible physical effect that composes across scenes and adapters?
2. **Composition vs. core bloat**: If a second unrelated scenario needs the same coordination (waiting, gating, pre-checking), can we compose existing primitives through a uniform hook or trigger instead of adding another flag to the core?
3. **ACI vs. minimal-primitive tension**: Are we splitting out this dedicated tool because the capability truly needs a model-native, low-error format or distinct capability domain, or merely because human UI habits prefer one button per task? And does its schema declare exact local side effects, bounds, what acceptance does *not* guarantee (e.g., sent != completed != observed), and actionable failure evidence?
4. **Constraint justification**: Are we hardcoding this multi-step workflow because errors are irreversible or verification feedback is slow and subjective, or merely to babysit today's weaker model?
5. **Patch graduation & empirical calibration**: Is this the second patch around the same friction, or did an over-abstract primitive underperform in real evaluation? Before Hyrum's Law hardens workarounds, should we graduate to a missing physical primitive or document a bounded compromise with an explicit deletion trigger?

---

## 31. Guy Steele & SICP — Growing a Language via Orthogonal Primitives & Composition

**Core insight:** Do not build a bloated kernel crammed with scenario-specific special cases, and do not leave callers with bare assembly-level plumbing either; design a small, orthogonal vocabulary of primitives plus uniform means of combination and lowering so new scenarios grow cleanly out of composition without changing core runtime rules.

> "I should not design a small language, and I should not design a large one. I need to design a language that can grow." — Guy L. Steele Jr.

> "A true library does not change the rules of meaning for the language; it just adds new words... the key point is that the new words defined by a library should look just like primitives of the language." — Guy L. Steele Jr.

**On primitive altitude (three layers to keep separate):**
- **Top (business scenes):** Domain policies and workflows belong in application configuration, prompts, or declarative hooks, never inside core engine enums or boolean flags.
- **Middle (irreducible physical-effect primitives):** Expose what is genuinely distinct in the runtime's physics (e.g., silent fact vs. speakable prompt, preemption flag, quiet synchronization wait), lifted as first-class composable words.
- **Bottom (adapter lowering):** Translate those physical primitives cleanly into each downstream provider's wire idioms at the adapter edge; forcing the model to memorize multi-frame vendor sequences trades one kind of coupling for another.

**Design lens & graduation threshold:** Patches teach you where the agent's DSL is missing a dimension, but Hyrum's Law turns temporary patches into permanent contracts surprisingly fast. When you catch yourself writing a **second** scene-specific flag or coordination workaround around the same friction, stop patching and identify the single missing orthogonal primitive + uniform composition hook that deletes both patches at once.

Sources: Guy L. Steele Jr., *"Growing a Language"* (OOPSLA 1998 Keynote; *Higher-Order and Symbolic Computation*, 1999); Harold Abelson & Gerald Jay Sussman, *Structure and Interpretation of Computer Programs* (2nd ed., Chapter 1: primitives, means of combination, means of abstraction).

---

## 32. Anthropic (Building Effective Agents) vs. Codex-Style Minimal Primitives & Rich Sutton — ACI, Capability Domains, and The Control-Freedom Boundary

**Core insight:** Three forces govern an agent runtime's toolset and control flow: **(1) ACI vs. minimal native-primitive tension** (crafting clear schemas and low-error formats without splitting every human workflow step into shallow JSON buttons), **(2) capability-domain parity** (organizing minimal orthogonal tools around equal capability domains rather than one business scene), and **(3) the control-freedom boundary**, governed by **action irreversibility** and **verification feedback speed**, calibrated against empirical model performance.

> "The biggest lesson that can be read from 70 years of AI research is that general methods that leverage computation are ultimately the most effective, and by a large margin." "We have to learn the bitter lesson that building in how we think we think does not work in the long run." — Rich Sutton

**On crafting the ACI vs. respecting model-native idioms (Anthropic vs. Codex & Claude Code):**
- **Granular app-layer buttons (Claude Code style, ~29 tools):** Splitting `Read`, `Grep`, `Glob`, `Edit`, `Write`, `Bash`, and `TodoWrite` makes tool-level permissions, UI presentation, and structured prompting explicit, at the cost of extra schema surface and breaking single-step Unix pipelines into multiple inference turns.
- **Minimal capability-domain primitives + sandbox governance (Codex style, ~7 core tools):** Anchoring work in equal capability domains — process/file exploration via `shell`, atomic editing via text-native `apply_patch` (unified diff blocks with zero JSON-string escaping tax), plus peer-level subagent/plan coordination — preserves single-step composition while shifting safety checks to execution/sandbox policies.
- **What genuine ACI keeps after dropping human-UI habits:** Genuine ACI aligns with how models actually read and mutate state — low escaping tax (like text-native `apply_patch` over shell `cat`/JSON escaping), explicit local side effects, clear statements of what acceptance does *not* prove (sent != spoken != observed), and actionable failure evidence for self-correction. Note also a key prerequisite: coding inherits 50 years of POSIX vocabulary, whereas greenfield domains (realtime voice, domain ops) must invent a tiny, crystal-clear orthogonal core and test empirically whether target models can wield it.

**On where hardcoded workflows beat open agents — and empirical calibration:**
- **Open-ended composition scales** when feedback is **fast, cheap, and objectively verifiable** (tests compile, queries return data, reversible edits) — here Sutton's Bitter Lesson predicts that model-babysitting glue becomes liabilities as models improve.
- **Deterministic workflows, gates, and staged checkpoints stay essential** under two conditions that stronger models alone do not erase: (a) **irreversible external side effects** (charging money, mutating external records, terminating a live session) where deterministic pre-hooks enforce safety invariants, and (b) **slow, expensive, or subjectively judged creative synthesis** (e.g., multi-shot video/drama production or long-horizon creative artifacts) where waiting until the end to judge quality wastes huge compute because no cheap automated verifier scores narrative taste per step. Staged structure provides intermediate verifiability rather than compensating for "commonality."
- **Bounded pragmatic compromises:** When evaluation reveals that an elegant primitive is ahead of current model capability (models miss combinations or drop arguments in production), prioritize real-world effectiveness without abandoning architectural clarity: adopt the minimal pragmatic shortcut (e.g., an explicit convenience flag or adapter default) only as a bounded escape hatch with a named deletion condition once models or hooks catch up.

Sources: Erik Schluntz & Barry Zhang, *"Building Effective Agents"* (Anthropic Engineering, Dec 2024); OpenAI `codex` CLI toolset vs. Claude Code built-in toolset design contrast; Richard S. Sutton, *"The Bitter Lesson"* (March 2019).
