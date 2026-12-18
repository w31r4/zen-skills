# 软件演进

隐式契约、演进式设计、实现与接口的取舍、逐步求精。原专题编号 8–9、11、15。

| Layer | Source | Core Insight |
|-------|--------|--------------|
| Evolution | Wirth | Design is stepwise refinement, not big bang |
| Evolution | Fowler | Evolutionary design needs continuous refactoring discipline |
| Evolution | Hyrum's Law | All observable behavior becomes a dependency |
| Philosophy | Worse is Better | Simple implementation + propagation > perfect architecture |

---

## 8. Hyrum's Law

> "With a sufficient number of users of an API, it does not matter what you promise in the contract: all observable behaviors of your system will be depended on by somebody." — Hyrum Wright

**Implications:**
- There is no such thing as a private implementation detail if the interface has enough consumers
- Users depend on every aspect of behavior, intentionally or not — including bugs ("bug-for-bug compatibility")
- This constrains changes: you must conform to both the documented interface AND the implicit interface captured by usage
- Design implication: minimize observable behavior surface. The less behavior you expose, the more freedom you retain to change implementation

---

## 9. Martin Fowler — Is Design Dead?

**Evolutionary design:**
- Planned design assumes you can get it right upfront. Evolutionary design assumes you can't, and relies on continuous refactoring
- XP/Agile didn't kill design — it changed WHEN design happens (continuously, not just upfront)
- Evolutionary design REQUIRES: continuous refactoring, testing safety net, and the skill to recognize when design needs to change
- Without refactoring discipline, evolutionary design degenerates into "code and fix"

**The role of simplicity:**
- YAGNI (You Ain't Gonna Need It): don't add generality until you actually need it
- But: refactoring is NOT violating YAGNI. Keeping code clean is investment, not speculation
- "Doing a good design is something that I can't do at the beginning. I need to let the design emerge as my understanding grows"

**Patterns:**
- Patterns are not things to be applied upfront — they're targets you refactor TOWARD when the code calls for it
- "The key thing about XP's approach is that you don't try to build the flexible thing from scratch — you add flexibility as requirements change"

**Architecture:**
- Some things need upfront thought (things hard to refactor: database schemas, published APIs, deployment topology)
- But even architecture can grow if you have good separation and the courage to refactor
- "The last responsible moment" — defer irreversible decisions as long as possible

---

## 11. Worse is Better (Richard P. Gabriel)

**The two approaches (four dimensions):**

| Dimension | New Jersey ("Worse is Better") | MIT ("The Right Thing") |
|-----------|-------------------------------|------------------------|
| Simplicity | Implementation simplicity > interface simplicity | Interface simplicity > implementation simplicity |
| Correctness | Slightly better to be simple than correct | Incorrectness not allowed |
| Consistency | Can be sacrificed for simplicity | As important as correctness |
| Completeness | Sacrificed whenever implementation simplicity is jeopardized | Simplicity must not overly reduce completeness |

**Why "worse" wins:**
- Simpler implementation → easier to port → spreads faster (virus-like)
- Users conditioned to accept "worse" → pressure to improve incrementally
- By the time "The Right Thing" is built, the "worse" system already has the ecosystem
- Unix and C are the canonical examples — simple implementations that spread everywhere

**The lesson for design:** A working, simple, portable system that's 50% right will beat a perfect system that's 90% right but too complex to ship. Ship, spread, iterate.

---

## 15. Wirth — Program Development by Stepwise Refinement

**Method:** Start with a high-level description of what the program should do. At each step, decompose one aspect into more concrete sub-operations. Defer concrete data representation decisions as long as possible.

**Key principles:**
- Each refinement step should introduce one decision and explain why it was made
- The sequence of decisions matters — some orderings lead to better programs
- Data structure choice and program structure co-evolve — you often can't decide one without the other
- "The art of programming" is knowing which decisions to make first and which to defer
- A program developed this way carries its own documentation — the series of refinements IS the design rationale
