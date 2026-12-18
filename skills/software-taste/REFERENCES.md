# Software Taste — Reference Corpus

Distilled from primary sources. Agent should draw from these when asking questions or citing traditions during the Socratic workshop.

## 按主题查阅

原专题编号保留，按当前问题选择对应文件。八个审查问题的思想来源和提问示例见下文。

| 主题 | 原专题 | 作者与案例 |
|---|---|---|
| [局部代码品味](references/code.md) | 1–3 | Linus Torvalds、Rob Pike、Go |
| [抽象与复杂度](references/abstraction.md) | 4–6、10、25 | Parnas、Ousterhout、Liskov / Guttag、Brooks、Hickey、Spolsky、Evans、Unix |
| [软件演进](references/evolution.md) | 8–9、11、15 | Hyrum’s Law、Fowler、Worse is Better、Wirth |
| [可靠性与容错](references/reliability.md) | 7、12–14、29 | Google SRE、NASA、SQLite、Carmack、Armstrong、Gray |
| [数据建模](references/data-modeling.md) | 16–17 | PROV、GitHub Audit、CloudEvents、Mux、Rails、S3、OneDrive、GitLab、K3s / Kine、Harbor |
| [存储与控制模型](references/data-systems.md) | 26–27、30 | Pet 与 Cattle、Kleppmann、Stonebraker、控制器与工作流 |
| [前端与交互设计](references/frontend.md) | 18–24、28 | Norman、React、Harris、Wathan、Pickering、Frost、Anthony Fu、Russell |
| [Agent 与 DSL](references/agent-dsl.md) | 31–32 | Steele、SICP、Anthropic ACI、Codex、Sutton |

---

## The 8 审查 Questions (Synthesis)

When examining any piece of code, ask:

1. **Special cases** (Linus): Does this eliminate special cases, or add them?
2. **Hidden decisions** (Parnas/Ousterhout): Does the boundary hide a real design decision, or is it a shallow wrapper?
3. **State inventory** (Hickey/Carmack): What state was introduced? Who owns/mutates/reads/cleans it?
4. **Observable behavior** (Hyrum): What behavior is exposed that callers might accidentally depend on?
5. **Simple vs Easy** (Hickey): Is this simple (few concepts, orthogonal) or merely familiar/convenient?
6. **Unhappy paths & Let it crash** (Armstrong/Gray/Pike): Does transient failure fail fast and expose the fault cleanly, or smear recovery state across layers and tables?
7. **Change locality** (Brooks/Ousterhout): Does this make future changes more local or more global?
8. **Deletability** (SRE/Carmack): Can anything be removed — a parameter, branch, abstraction, layer — without losing correctness?

## 讨论中的提问示例

**Good:** "This function takes 4 parameters that always travel together. What's the relationship between them — are they aspects of one concept, or genuinely independent inputs?"

**Good:** "I notice the error handling here re-checks a condition that the caller already verified. What's the contract between caller and callee — who owns that invariant?"

**Good:** "There are three places that know about this enum's cases. If you added a new case tomorrow, how many files would you touch?"

**Bad:** "This violates the Single Responsibility Principle." (prescription, not question)

**Bad:** "You should extract this into a helper." (solution without understanding)

## 如何引用相互冲突的设计观点

1. Quote or paraphrase specific insights from the reference when they illuminate the code under discussion
2. Use the exact framing from the source authors (e.g., Pike's "Data dominates", Hickey's "complecting", Ousterhout's "deep vs shallow", Linus's "special cases go away")
3. When the user's code exhibits a pattern described in the relevant topic file, connect it explicitly: "This is exactly what Carmack calls 'the dual use of a single value as both a flag and an address' — see his point about NULL pointers"

The references are NOT rules to be enforced — they are lenses to be offered. Different traditions sometimes contradict each other (Worse is Better vs The Right Thing; Pike's "no comments" vs Ousterhout's "comments are part of the abstraction"). Surface these contradictions as discussion material when the code touches them.
