# Software Taste Map

This reference gives named lenses for design dialogue. Use it when the user wants broader software philosophy, tradeoff language, or a principled critique of code taste.

## Core Lineage

### Linus Torvalds / Linux Kernel

Use for local code taste, data structures, and special-case elimination.

- Good taste often means changing representation so special cases disappear.
- Prefer simple control flow and short functions.
- Do not hide complexity behind clever abstraction.
- Make the common path obvious.

Questions:

- Can a better data structure remove this branch?
- Is this special case evidence of the wrong representation?
- Does this function do one thing in a locally obvious way?

### Rob Pike / Unix And Go Taste

Use for clarity, naming, locality, and practical minimalism.

- Style should serve understanding, not compliance theater.
- Clear names beat formal names.
- Local reasoning matters.
- Programs should compose with surrounding tools and text.

Questions:

- Does this name reduce cognitive load?
- Can the reader understand this without remembering global lore?
- Is this code easy to compose, inspect, and replace?

### Parnas / Information Hiding

Use for module boundaries.

- Modules should hide design decisions likely to change.
- Do not decompose only by execution steps.
- A good interface keeps future change local.

Questions:

- What design decision is this module hiding?
- If this changes later, how many files must change?
- Is this interface narrower than the implementation?

### Fred Brooks

Use for complexity and realism.

- Distinguish essential complexity from accidental complexity.
- No single tool, framework, pattern, or abstraction removes hard product complexity.
- Conceptual integrity matters more than feature accumulation.

Questions:

- Which complexity is intrinsic to the domain?
- Which complexity did we introduce ourselves?
- Are we preserving one coherent mental model?

### Rich Hickey

Use for simplicity vs ease.

- Simple means not intertwined.
- Easy means familiar or nearby.
- A familiar abstraction can still be complex if it tangles state, time, and identity.

Questions:

- What concepts are being braided together?
- Is this easy because it is familiar, or simple because it is separable?
- Can state, time, identity, and effects be separated?

### John Ousterhout

Use for deep modules and interface design.

- Complexity is the main enemy.
- Deep modules expose small interfaces and hide meaningful implementation.
- Shallow modules add surface area without buying much.

Questions:

- Is this module deep or shallow?
- Did this abstraction reduce total complexity or move it?
- Is the interface simpler than the implementation?

### John Carmack

Use for state, determinism, static analysis, and operational debugging.

- Prefer code that makes state explicit and easy to reason about.
- Reduce hidden side effects.
- Let tools catch mechanical mistakes.
- Be suspicious of abstraction that obscures execution.

Questions:

- Where is the state, and who owns it?
- Could static checks or tests catch this class of bug?
- Does this abstraction hide the part we need to debug?

## Tradeoff Vocabulary

Use these words precisely:

- **Source of truth**: the authoritative state for a fact.
- **Lifecycle owner**: the component responsible for create/cancel/finish/cleanup.
- **Deep module**: small interface, substantial hidden complexity.
- **Shallow wrapper**: new name, little reduction in complexity.
- **Semantic debt**: a name or API that implies the wrong mental model.
- **Observable behavior**: anything users, models, tests, or integrations can depend on.
- **Accidental complexity**: complexity caused by our implementation choices.
- **Essential complexity**: complexity inherent to the problem.
- **Local reasoning**: understanding behavior without global hidden context.
- **Deletability**: how easily a concept can be removed later.

## Design Review Checklist

Use as prompts, not rigid gates.

1. What is the source of truth?
2. What owns the lifecycle?
3. What states exist, and are terminal states clear?
4. What happens on cancel, timeout, failure, retry, and cleanup?
5. Which behavior is user-visible, API-visible, or automation-visible?
6. Which abstraction is deep, and which wrapper is shallow?
7. Which special cases could disappear with a representation change?
8. Which names carry semantic debt?
9. What can be deleted?
10. What test proves the intended contract?

## Teaching Pattern

When using this reference in conversation:

1. Name the concrete code fact.
2. Name the design tension.
3. Connect it to one principle.
4. Ask the user to judge a real tradeoff.
5. Make the code better.
6. Extract one transferable lesson.

Do not dump the whole philosophy map into the response. Use one or two lenses at a time.
