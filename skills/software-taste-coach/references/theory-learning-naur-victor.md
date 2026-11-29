# Theory Building And Learning: Naur, Victor, Dijkstra

Use this reference when the user wants to learn, not just receive an answer.

## Naur: Programming As Theory Building

Sources:

- Embedded Artistry notes: https://embeddedartistry.com/fieldatlas/programming-as-theory-building/
- Carpentries discussion: https://carpentries.org/blog/2016/10/programming-as-theory-building/
- Principles entry: https://principles.zknill.io/software/programming-as-theory-building/

Core lesson: programming is not only producing code. It is building and maintaining a theory of how the program relates to the world, why it is shaped as it is, and how it should change.

Useful principles:

- Code is a lossy representation of the program theory.
- Documentation helps, but discussion and guided work transfer theory better.
- A program becomes hard to modify when the team loses the theory behind it.
- Good teaching means helping the learner rebuild the theory, not just showing edits.

Questions to ask:

- What theory of the system does this code imply?
- Which design decision is not recoverable from code alone?
- What does the user need to understand to modify this safely next time?
- Which concrete code change can teach that theory?

Misuse:

- Do not over-philosophize without touching code.
- Do not pretend a document can fully replace guided work.

## Bret Victor: Inventing On Principle

Sources:

- Talk: https://www.youtube.com/watch?v=EGqwXt90ZqA
- Mozilla notes: https://hacks.mozilla.org/2012/04/bret-victors-inventing-on-principle-and-a-few-things-it-inspired/

Core lesson: good work can be driven by a clear principle. Victor's programming-tool demos emphasize immediate connection between action and result.

Useful principles:

- Name the principle behind the work.
- Make consequences visible quickly.
- Tight feedback loops accelerate learning.
- Tools should let creators see what they are making.

Questions to ask:

- What principle should guide this refactor?
- Can the user see the effect of the change immediately?
- What test, log, trace, or diff gives fast feedback?
- What would make this design tension tangible?

Misuse:

- Do not turn "principle" into branding.
- Do not demand perfect tooling before improving code.

## Dijkstra: Humility

Source:

- CACM entry: https://cacm.acm.org/research/the-humble-programmer/

Core lesson: programming is difficult because human reasoning is limited. We need discipline, modesty, and structures that fit the size of our skulls.

Useful principles:

- Respect cognitive limits.
- Prefer constructs that make reasoning tractable.
- Avoid cleverness that depends on perfect memory or simulation.
- Use humility as an engineering tool, not self-deprecation.

Questions to ask:

- What does the reader have to remember at once?
- Can we reduce the reasoning burden?
- Is this code asking the reader to trust magic?

Misuse:

- Do not use humility to avoid ambitious design.
- Do not turn "simple" into "primitive".

## Teaching Protocol

When teaching through code:

1. Read source and state the current theory.
2. Ask the user to confirm or correct the theory.
3. Choose one design lens.
4. Make a small change that embodies the lens.
5. Run a check that makes the result visible.
6. Extract the principle as a reusable habit.

Portable lesson: the best refactor teaches the future maintainer how to think about the system.
