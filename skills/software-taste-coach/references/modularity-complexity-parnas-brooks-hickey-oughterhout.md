# Modularity And Complexity: Parnas, Brooks, Hickey, Ousterhout

Use this reference for module boundaries, abstraction depth, accidental complexity, simplicity, and tangled concepts.

## Parnas: Information Hiding

Sources:

- CACM entry: https://cacm.acm.org/research/on-the-criteria-to-be-used-in-decomposing-systems-into-modules/
- Principles Wiki: https://principles-wiki.net/resources%3Aon_the_criteria_to_be_used_in_decomposing_systems_into_modules

Core lesson: modules should be divided by hidden design decisions, not merely by execution steps. The secret of a module is the decision likely to change.

Useful principles:

- A good module hides volatility.
- Interfaces should expose stable assumptions, not implementation accidents.
- Work decomposition and runtime decomposition are not necessarily the same.
- Efficiency can suffer if information hiding is implemented naively; design must balance flexibility and cost.

Questions to ask:

- What design decision is hidden here?
- What change would force this interface to change?
- Is this module boundary based on a secret or just a process step?
- Are we exposing a runtime detail that should be private?

Misuse:

- Do not make a module for every noun.
- Do not hide so much that operational behavior becomes impossible to debug.

## Brooks: Essential vs Accidental Complexity

Source:

- No Silver Bullet overview: https://en.wikipedia.org/wiki/No_Silver_Bullet

Core lesson: some complexity belongs to the problem; some is introduced by our tools, architecture, and choices. Design work should identify which is which.

Useful principles:

- Do not expect a tool or pattern to remove essential complexity.
- Remove accidental complexity aggressively.
- Conceptual integrity matters more than feature accumulation.
- The hard part is often the model, not the code.

Questions to ask:

- Which complexity is inherent to user needs?
- Which complexity did our abstraction add?
- Are we solving the real problem or managing accidental machinery?

Misuse:

- Do not call every hard thing "essential" to avoid simplification.
- Do not chase silver bullets in frameworks or agent patterns.

## Hickey: Simple vs Easy

Source:

- Simple Made Easy notes: https://blog.markshead.com/1069/simple-made-easy-rich-hickey/

Core lesson: easy means familiar or nearby; simple means not interleaved. A familiar design can be complex if it braids many concerns together.

Useful principles:

- Separate state, time, identity, and effects.
- Prefer values and explicit data flow where possible.
- Do not confuse low immediate effort with long-term simplicity.
- Complexity is often complecting: braiding concepts that should remain separate.

Questions to ask:

- Which concepts are braided together?
- Is this design simple or merely familiar?
- Can we separate lifecycle from storage, UI, or protocol?
- Are we making a thing easy for the author and hard for future maintainers?

Misuse:

- Do not use "simple" to mean "few files".
- Do not split concepts so far that the user must manually reassemble them.

## Ousterhout: Deep Modules

Source:

- Summary of A Philosophy of Software Design: https://www.mattduck.com/2021-04-a-philosophy-of-software-design.html

Core lesson: complexity accumulates when modules are shallow. A deep module offers a small interface and hides substantial complexity.

Useful principles:

- A good abstraction reduces total cognitive load.
- Shallow wrappers add names without reducing complexity.
- Comments and docs should capture design intent, not restate code.
- General-purpose mechanisms are useful only when the problem is understood well enough.

Questions to ask:

- Is this module deep or shallow?
- Did this interface simplify the caller?
- Is the implementation complexity hidden behind a stable contract?
- Does this abstraction earn its name?

Misuse:

- Do not demand one perfect abstraction too early.
- Do not use depth to justify an opaque black box.

## Combined Lens

Use this decision rule:

1. Parnas asks what change should remain local.
2. Brooks asks whether the complexity is essential.
3. Hickey asks which concepts are complected.
4. Ousterhout asks whether the interface is deep enough.

Portable lesson: abstraction is only tasteful when it hides the right volatility and reduces total complexity.
