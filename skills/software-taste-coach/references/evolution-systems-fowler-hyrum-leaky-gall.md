# Evolution And Systems: Fowler, Hyrum, Leaky Abstractions, Gall, Worse Is Better

Use this reference for APIs, compatibility, observable behavior, evolutionary design, migration, and product survival.

## Fowler: Evolutionary Design

Source:

- Is Design Dead?: https://martinfowler.com/articles/designDead.html

Core lesson: evolutionary design is not "no design". It works only when testing, refactoring, continuous integration, and the will to preserve design quality are present.

Useful principles:

- Avoid speculative flexibility when change is cheap and tests are strong.
- Refactoring is design work.
- Simplicity is maintained through continuous action, not discovered once.
- Some decisions are hard to refactor later; identify them explicitly.
- Design must stay visible through code, diagrams, and conversation.

Questions to ask:

- Is this YAGNI, or are we avoiding a hard-to-change decision?
- Are the enabling practices in place to support evolutionary design?
- What would make this change reversible?
- Did we simplify after learning, or just accumulate?

Misuse:

- Do not use YAGNI to ignore known lifecycle requirements.
- Do not use design as an excuse for speculative frameworks.

## Hyrum's Law

Source:

- https://lawsofsoftwareengineering.com/laws/hyrums-law/

Core lesson: with enough users, every observable behavior becomes somebody's dependency.

Useful principles:

- The real contract includes behavior, timing, formatting, errors, side effects, and undocumented quirks.
- Model-facing prompts and tool results are APIs.
- UI labels and local commands can become workflows.
- Changing output shape requires migration thinking.

Questions to ask:

- What behavior becomes observable after this change?
- Could a model, user, test, or integration depend on it?
- Are we documenting a contract or accidentally creating one?
- What compatibility story exists if this behavior changes?

Misuse:

- Do not freeze every bug forever.
- Do not avoid change; make change explicit and staged.

## Leaky Abstractions

Source:

- Joel Spolsky, The Law of Leaky Abstractions: https://www.joelonsoftware.com/2002/11/11/the-law-of-leaky-abstractions/

Core lesson: abstractions hide complexity, but they do not eliminate it. The underlying details leak at boundaries, failures, performance cliffs, and lifecycle edges.

Useful principles:

- Do not pretend a wrapper erases the underlying system.
- Expose enough escape hatches and diagnostics for real failures.
- Teach users the right mental model, not a false perfect abstraction.
- Operational errors often reveal abstraction leaks.

Questions to ask:

- What underlying detail will leak first?
- Is the abstraction honest about failure?
- What diagnostic does the user/model get when the leak appears?
- Is this hiding complexity or hiding necessary understanding?

Misuse:

- Do not use "all abstractions leak" to avoid abstraction.
- Do not expose every detail preemptively.

## Gall's Law

Sources:

- https://lawsofsoftwareengineering.com/laws/galls-law/
- Wikiquote: https://en.wikiquote.org/wiki/John_Gall

Core lesson: working complex systems usually evolve from working simple systems. Big-bang complex systems tend to fail.

Useful principles:

- Start with a working core.
- Add complexity after observing real pressure.
- Keep intermediate states functional.
- Make growth paths explicit.

Questions to ask:

- What is the smallest working system?
- Are we designing the final city before building a road?
- Can this feature ship as a narrow lifecycle slice?

Misuse:

- Do not ship a toy core that cannot grow.
- Do not ignore architecture; grow from a deliberate seed.

## Worse Is Better

Source:

- https://en.wikipedia.org/wiki/Worse_is_better

Core lesson: implementation simplicity and survivability can beat completeness. This is not a moral claim that worse code is good; it is a warning about adoption, evolution, and cost.

Useful principles:

- Prefer a simple working mechanism over a complete but fragile one.
- Sacrifice completeness when it protects implementation simplicity.
- Build survival characteristics into interfaces.

Questions to ask:

- Is this complete design too expensive to maintain?
- What can be omitted without lying about the contract?
- Does this smaller design have a credible evolution path?

Misuse:

- Do not use "worse is better" to excuse sloppy failure handling.
- Do not mistake incomplete for simple.

## Combined Lens

1. Fowler asks whether design can evolve safely.
2. Hyrum asks what behavior becomes a contract.
3. Leaky abstractions ask where the underlying detail will escape.
4. Gall asks whether the simple core works.
5. Worse-is-better asks what completeness should be deferred.

Portable lesson: durable systems grow from simple working cores with honest contracts and visible evolution paths.
