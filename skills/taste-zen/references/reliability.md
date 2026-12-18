# 可靠性与容错

简化、可验证性、静态分析、故障隔离、Let it crash。原专题编号 7、12–14、29。

| Layer | Source | Core Insight |
|-------|--------|--------------|
| Complexity | Google SRE | Reliability comes from simplicity; smaller API surface; fewer surprises |
| Fault tolerance | Joe Armstrong (Erlang) / Jim Gray | Let it crash (Fail-Fast) — expose faults immediately; retry from durable truth instead of persisting half-broken process state |
| Philosophy | Carmack | Less state = easier reasoning; static analysis as quality culture |
| Philosophy | NASA/SQLite | Verifiability is an aesthetic; simple control flow, clear boundaries |

---

## 7. Google SRE — Simplicity Chapter

**Core thesis:** Software simplicity is a prerequisite to reliability. Every line of code is a liability.

**Principles:**
- **Boring is good** — "Unlike a detective story, the lack of excitement, suspense, and puzzles is actually a desirable property of source code"
- **Negative lines of code** — some of the most satisfying coding is deleting thousands of lines. Smaller projects are easier to understand, test, and have fewer defects
- **I won't give up my code** — "What if we need it later?" Source control exists. Dead code, commented code, and flag-gated never-executed code are all time bombs
- **Minimal APIs** — "Perfection is attained not when there is no longer more to add, but when there is no longer anything to take away" (Saint-Exupery). Fewer methods = easier to understand = more effort on making each one great
- **Modularity** — loose coupling between binaries and configuration. A bug in one component can be fixed and pushed independently
- **Release simplicity** — small releases let you understand impact. 100 changes at once makes diagnosis nearly impossible
- **Essential vs accidental complexity** (citing Brooks) — SRE teams should push back on accidental complexity and constantly strive to eliminate it
- "Every time we say 'no' to a feature, we are not restricting innovation; we are keeping the environment uncluttered so that focus remains on real engineering"

---

## 12. NASA JPL — Power of 10 Rules

Ten rules for safety-critical code (Gerard Holzmann, 2006):

1. **Simple control flow only** — no goto, no setjmp/longjmp, no recursion
2. **Fixed loop bounds** — a tool must be able to statically prove the loop terminates
3. **No dynamic allocation after init** — eliminates memory leaks, fragmentation, use-after-free
4. **Short functions** — max ~60 lines. Fits on one printed page
5. **High assertion density** — minimum 2 assertions per function. Check invariants that should never be violated
6. **Minimal scope** — declare data at the smallest possible scope level
7. **Check all returns** — every non-void return value checked by caller; every parameter validated by callee
8. **Limited preprocessor** — only #include and simple #define. No token pasting, no varargs macros, no recursive macros
9. **Restricted pointers** — max one level of dereference. No function pointers. No hiding dereference in macros/typedefs
10. **Zero warnings at max pedantic level** — all compiler warnings enabled, all static analyzers pass with zero warnings

**Philosophy:** Make code amenable to automated verification. If a tool can't prove a property, the code is too complex. Verifiability is a design constraint.

---

## 13. SQLite — Quality Management

**Testing philosophy:**
- 100% MC/DC (Modified Condition/Decision Coverage) in as-delivered configuration
- Testing of both source code AND object code
- Multi-platform, multi-compiler testing
- Fuzz testing (including a private custom fuzzer — dbsqlfuzz — kept secret precisely because it's effective)
- Code change inspection + dynamic and static analysis

**Design principles:**
- "Small. Fast. Reliable. Choose any three." — the tagline IS the design constraint
- Code is written assuming it will be read and maintained by people not yet born (target: year 2050)
- Minimal coding standards (2-space indent, 80-char lines, no tabs) — all other rules are subjective, aimed at long-term readability
- "All problems are fixed expeditiously. There are no lingering problems in the SQLite software"
- Continuous integration with no pre-defined release cycle — releases when there's critical mass of value
- Survivability: code mirrored across 3 machines in different cities with different hosting companies
- Inspired by DO-178B (avionics safety standard) but stripped to only the parts that genuinely improve quality

---

## 14. John Carmack — Static Analysis & Code Quality

**Core conviction:** "It is irresponsible to not use static code analysis."

**Key insights:**
- "The first step is fully admitting that the code you write is riddled with errors. That is a bitter pill to swallow, but without it, most suggestions for change will be viewed with irritation"
- Automation is necessary. "Exhortations to 'write better code', plans for more code reviews, pair programming... just don't cut it" under real time pressure
- In a large enough codebase, any class of error that is syntactically legal probably exists
- Code quality is statistical, like physical material properties — flaws exist everywhere, you can only minimize impact

**On NULL pointers and state:**
- "NULL pointers are the biggest problem in C/C++. The dual use of a single value as both a flag and an address causes an incredible number of fatal issues"
- Favor C++ references over pointers — a reference has the implicit contract of being non-NULL
- Printf format string errors were #2 — solved completely by annotation

**On code modifications:**
- "An incredibly common error pattern is perfectly good code that checks for NULL, but a later modification uses the pointer without checking" — failure to communicate preconditions
- Focus on code that ships to customers. Aggressively isolate internal-only code
- Shrink your important code — code size alone predicts error rate as well as any quality metric

**Cooperation with tools:**
- Favor indexing over pointer arithmetic
- Keep call graphs inside a single source file
- Use explicit annotations
- "Anything that isn't crystal clear to a static analysis tool probably isn't clear to your fellow programmers, either"

---

## 29. Joe Armstrong & Jim Gray — "Let It Crash" / Fail-Fast

**Core insight:** defensive code that tries to anticipate, mask, or checkpoint every intermediate failure state adds more bugs and storage churn than the faults themselves; reliable systems isolate failing units, let them crash loudly on violated invariants, keep durable state strictly to committed facts, and retry clean work from scratch.

> "Don't program defensively. If there is an error, then crash — don't try to fix the error, just crash and let some other process fix the error."

> "In Erlang we don't do defensive programming — instead we say 'let it crash'... Make sure that if a process crashes it does not corrupt the database, and let some other process clean up afterward."

Jim Gray supplied the complementary database and systems mechanism — **fail-fast** modules paired with clean transactions:

> "Wait a minute! Why does retrying an operation work? If the software has a bug, retrying it should fail again! The answer is that most production software bugs are soft — Heisenbugs that go away when you look at them or retry with clean transient state."

**Design lens:** whenever code persists frozen job manifests, step-by-step checkpoints, or per-item progress counters into an OLTP database "so an interrupted batch can resume cleanly," ask two questions: (1) what bug or outage is hidden by silently patching half-finished state instead of exposing who failed, and (2) if only final results were persisted, wouldn't `WHERE final_result IS NULL` already identify every unfinished item with zero transient write amplification?

**Backend & database implication:** in PostgreSQL's MVCC engine, every `UPDATE` writes a new tuple version. Treating Postgres as a live progress bar or process-state checkpoint store multiplies dead tuples, TOAST bloat, and row-lock contention on parent rows while obscuring real failures. Keep transient coordination in memory or an ephemeral cache, fail fast when invariants or upstream dependencies break, record the fault plainly, and rerun only items lacking a committed final result.

Source: Joe Armstrong, *Making reliable distributed systems in the presence of software errors* (PhD dissertation, KTH Stockholm, 2003), Chapters 4–5; Jim Gray, "Why Do Computers Stop and What Can Be Done About It?" (Tandem Technical Report 85.7, 1985).
