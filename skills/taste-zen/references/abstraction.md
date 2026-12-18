# 抽象与复杂度

信息隐藏、模块深度、本质复杂度、独立变化的概念与限界上下文。原专题编号 4–6、10、25。

| Layer | Source | Core Insight |
|-------|--------|--------------|
| Abstraction | Parnas | Module boundary = hidden design decision, not process step |
| Abstraction | Ousterhout | Deep modules > shallow modules; simple interface > simple implementation |
| Abstraction | Liskov/Guttag | Abstraction + specification = complexity control |
| Abstraction | Eric Evans | Bounded context — a model's vocabulary is only guaranteed consistent within an explicit boundary, not enterprise-wide |
| Complexity | Fred Brooks | Essential vs accidental complexity; no silver bullets |
| Complexity | Rich Hickey | Simple != easy; complexity = things braided together |
| Evolution | Spolsky | Abstractions leak; high-level doesn't replace low-level understanding |
| Philosophy | Unix | Small tools, composition, text interfaces, replaceable parts |

---

## 4. Ousterhout — A Philosophy of Software Design

**Complexity definition:** Complexity is anything that makes it hard to understand or modify a system. Three manifestations:
1. **Change amplification** — simple change requires modifications in many places
2. **Cognitive load** — developer needs to know too many things to complete a task
3. **Unknown unknowns** — it's unclear what to do or what might break

**Two causes:** Dependencies (between components) and Obscurity (important info not obvious).

**Deep vs shallow modules:**
- A deep module has a simple interface but powerful functionality (hides significant complexity)
- A shallow module has a complex interface relative to its functionality (adds complexity without hiding it)
- Example of deep: Unix file I/O — 5 system calls hiding enormous complexity
- Breaking code into many tiny methods often creates many shallow modules, increasing total system complexity

**Key principles:**
- Tactical vs strategic programming: invest continuously in design, don't just make it work
- Complexity is incremental — each shortcut is small, but they accumulate into an unfixable mess
- **Pull complexity downwards** — better to have a simple interface with complex implementation than vice versa
- General-purpose modules are deeper — "somewhat general-purpose" with fewer methods is often simpler than highly specialized APIs
- **Define errors out of existence** — design operations so errors can't happen (Unix file deletion vs Windows)
- Pass-through methods and pass-through variables are red flags for confused responsibility
- Write code for the reader, not the writer
- "If someone says your code is not obvious, then it isn't"
- Comments describe things that aren't obvious from code. They're part of the abstraction
- Consistency minimizes complexity — learn once, apply everywhere
- Implementation inheritance increases complexity; prefer composition
- Design it twice — consider multiple options before committing

---

## 5. Fred Brooks — No Silver Bullet

**The essential/accidental distinction:**
- **Essential complexity** — inherent in the problem domain; cannot be removed by any tool or technique
- **Accidental complexity** — introduced by our tools, languages, processes; can be reduced by engineering effort
- Most past breakthroughs (high-level languages, time-sharing, unified environments) attacked accidental difficulties
- The essential difficulties explain why no single technique gives 10x improvement

**Four inherent properties of software:**
1. **Complexity** — no two parts are alike (or we'd make them a subroutine). States grow combinatorially. Non-linear interaction between components
2. **Conformity** — software must conform to arbitrary human institutions and interfaces. This complexity cannot be designed away
3. **Changeability** — all successful software gets changed. Software embodies function, and function is what people want to extend
4. **Invisibility** — software has no natural geometric representation. Multiple overlapping graphs (control flow, data flow, dependency, time sequence) that are not even planar

**Key insight:** "I believe the hard part of building software to be the specification, design, and testing of this conceptual construct, not the labor of representing it." The conceptual work IS the essential difficulty.

**On great designers:** The difference between good designs and great ones is not methodology — it's the designer. "Great designs come from great designers." The gap between best and average is an order of magnitude.

---

## 6. Rich Hickey — Simple Made Easy + Hammock Driven Development

**Simple vs Easy:**
- **Simple** (sim-plex = one braid): one role, one concept, one dimension. Having few things interleaved. Objective
- **Easy** (adjacent = lie near): familiar, at hand, near our capabilities. Subjective and relative
- "We are far too interested in things being easy. This is to our detriment"

**Complecting:**
- Complect = braid together. Compose = place together
- Complexity comes from things being interleaved/braided
- State complects value and time — you can never treat them independently again
- Just partitioning into modules doesn't give simplicity if modules are internally complected

**Key arguments:**
- "We can only hope to make reliable those things we can understand"
- There is a hard cognitive limit. Smart programmer vs average: like 9 balls vs 3 — no one juggles 900
- Easy things make us feel fast, but ignoring complexity slows you down on non-trivial projects
- "What type of runner can run full speed from the very start? Someone who runs very short distances"
- "Simplicity is a choice. It is your fault if you don't have a simple system"
- Tests are not a substitute for simplicity — "Who drives their car around banging into the guard rails?"

**Hammock Driven Development:**
- Most of the biggest problems in software are problems of misconception — not typos or type errors
- Features != solving problems. Features are shiny chrome knobs, not the purpose of the car
- Avoiding problems != solving problems. Getting around something is not solving it
- Look for tradeoffs in everything. "Usually when people talk about tradeoffs in their software, they're talking about the parts that suck"
- Feed your background mind: state the problem clearly, enumerate known constraints, then step away
- Don't be afraid of being wrong — you will always think of something better

---

## 10. Joel Spolsky — The Law of Leaky Abstractions

> "All non-trivial abstractions, to some degree, are leaky."

**What it means:**
- Abstractions are supposed to hide complexity, but they never completely succeed
- When the abstraction leaks, you must understand the layer below to debug or work around it
- TCP abstracts unreliable IP into reliable delivery — but when the network cable is chewed, TCP can't help you
- SQL abstracts away procedural query steps — but some logically equivalent queries are 1000x slower

**Implications:**
- Higher-level tools save working time but not learning time — you still need to know the fundamentals
- "Learn how to do it manually first, then use the wizzy tool to save time"
- As abstraction layers increase, becoming a proficient programmer gets HARDER, not easier
- Code that works around modifications to old code is the most common source of leaky-abstraction bugs: "An incredibly common error pattern is perfectly good code that checks for NULL, but a later modification uses the pointer without checking"

---

## 25. Eric Evans — Domain-Driven Design (Bounded Context & Ubiquitous Language)

**Core insight:** large systems rarely fail for lack of a correct model — they fail because everyone assumes there's exactly one model spanning the whole system. Evans's fix is to draw an explicit boundary (a **Bounded Context** — typically a subsystem or a team's area of ownership) inside which one model and one vocabulary are guaranteed to be consistent. Outside that boundary, the same word ("Order," "Account") can and often should mean something different.

**On the vocabulary itself being the design artifact:**

> "To communicate effectively, the code must be based on the same language used to write the requirements — the same language that the developers speak with each other and with domain experts." "The vital detail about the design is captured in the code. A well-written implementation should be transparent, revealing the model underlying it."

**On the language evolving with the model, not being frozen upfront:**

> "Persistent use of the UBIQUITOUS LANGUAGE will force the model's weaknesses into the open. The team will experiment and find alternatives to awkward terms or combinations. As gaps are found in the language, new words will enter the discussion. These changes to the language will be recognized as changes in the domain model and will lead the team to update class diagrams and rename classes and methods in the code, or even change behavior, when the meaning of a term changes."

**On distinctions as the core discipline:**

> "Software design is a constant battle with complexity. We must make distinctions so that special handling is applied only where necessary." — the same instinct as Linus's "special cases go away," but applied at the level of model boundaries rather than control flow.

**Design lens:** when a review surfaces the same word behaving differently in two parts of one codebase, that's not automatically a bug to unify — it may be evidence of two legitimate contexts that already need separate ownership and an explicit, deliberate translation at the boundary between them, rather than one model stretched to cover both.

**Backend implication:** a modular codebase rule where features never import each other directly and communicate only through an event bus or shared `core`/`repository` is, in Evans's vocabulary, already an informal bounded-context discipline. What Evans adds is the explicit name for that boundary and the practice of letting each context's vocabulary evolve with its code instead of freezing it in an initial design document.

Source: Eric Evans, *Domain-Driven Design: Tackling Complexity in the Heart of Software* (2003).
