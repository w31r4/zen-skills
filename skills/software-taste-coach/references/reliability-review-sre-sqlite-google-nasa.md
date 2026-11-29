# Reliability, Review, And Verification: Google, Go, SRE, SQLite, NASA

Use this reference for production discipline, code review, tests, operational simplicity, and tool-checkable constraints.

## Google Engineering Practices

Sources:

- Main docs: https://google.github.io/eng-practices/
- What to look for in review: https://google.github.io/eng-practices/review/reviewer/looking-for.html

Core lesson: code review should improve code health over time while preserving team velocity. Design, functionality, complexity, tests, naming, comments, and docs all matter.

Useful principles:

- Design is the most important part of review.
- Complexity must be checked at every level: line, function, class/module, system.
- Tests should be correct, useful, and maintainable.
- Comments usually explain why, not what.
- Review every relevant human-written line or say what scope you reviewed.
- Do not block on personal style; separate style-only changes from behavior changes.

Questions to ask:

- Does this change improve or degrade code health?
- Is this the right design for this system now?
- Would a future developer understand and safely modify it?
- Would the tests fail if the behavior broke?
- Did docs or prompts change with behavior?

Misuse:

- Do not turn review into nitpicking.
- Do not prioritize individual speed over team/codebase speed.

## Go Code Review Comments

Source:

- https://go.dev/wiki/CodeReviewComments

Core lesson: Go taste emphasizes clear errors, explicit goroutine lifetimes, local names, examples, and simple concurrency.

Useful principles:

- Handle errors; do not discard them.
- Make goroutine lifetime clear.
- Error strings compose with surrounding context.
- Avoid unnecessary import renaming.
- Add examples for new packages or APIs.

Questions to ask:

- When does this goroutine exit?
- What closes this channel or cancels this context?
- Is this error returned, logged, or silently discarded?
- Is the API demonstrated by a small test/example?

Misuse:

- Do not reduce Go review to formatting.
- Do not use "idiomatic Go" as a substitute for lifecycle reasoning.

## SRE Simplicity

Sources:

- SRE Book, "Simplicity": https://sre.google/sre-book/simplicity/
- SRE Workbook, "Simplicity": https://sre.google/workbook/simplicity/

Core lesson: reliability depends on simplicity. Every new line, API, dependency, config, and release step is potential operational liability.

Useful principles:

- Prefer boring, predictable systems.
- Delete dead code rather than hiding it behind flags.
- Minimal APIs focus effort and reduce surface area.
- Release small changes to isolate effects.
- Complexity is an externality; the person adding it often does not pay the full cost.
- Simplification should be celebrated as product work.

Questions to ask:

- What can be removed?
- Is this API minimal?
- Who pays the operational cost of this complexity?
- Can this change be released and rolled back independently?

Misuse:

- Do not use reliability to resist all change.
- Do not confuse "boring" with underpowered.

## SQLite Quality Management

Source:

- https://www.sqlite.org/qmplan.html

Core lesson: quality processes should be concise and useful. SQLite favors low ceremony, strong tests, requirements traceability, portability, and daily practical reliability.

Useful principles:

- Documentation can be requirements.
- Tests should trace to requirements where reliability matters.
- Process exists to help competent developers join and maintain quality.
- Minimize ceremony that nobody reads.
- Keep quality practices close to daily development.

Questions to ask:

- Is this process useful enough that developers will actually follow it?
- What requirement does this test cover?
- Can a competent newcomer understand the quality model quickly?
- Are docs, tests, and code connected?

Misuse:

- Do not copy safety-process paperwork without the quality value.
- Do not use "low ceremony" to avoid verification.

## NASA/JPL Power Of Ten

Sources:

- Overview: https://en.wikipedia.org/wiki/The_Power_of_10%3A_Rules_for_Developing_Safety-Critical_Code
- Article context: https://support.codesecure.com/hc/en-us/articles/4575245897361-Power-of-Ten

Core lesson: a small number of strict, tool-checkable rules can improve analyzability. The deeper point is verifiability, not C-specific literalism.

Portable principles:

- Keep control flow simple.
- Bound loops and resource usage where possible.
- Avoid unbounded dynamic allocation in critical paths.
- Keep functions reviewable.
- Use assertions and parameter validation for impossible states.
- Minimize scope of data.
- Check return values.
- Use static analysis and warnings from day one.

Questions to ask:

- Can tools verify this rule?
- Is resource usage bounded?
- Is the function small enough to review?
- Are impossible states asserted or encoded?

Misuse:

- Do not apply safety-critical C rules literally to all software.
- Do not sacrifice product value for irrelevant ceremony.

## Combined Lens

1. Google review asks if code health improves.
2. Go asks whether lifecycle and errors are explicit.
3. SRE asks what complexity costs in production.
4. SQLite asks whether quality process is useful.
5. NASA asks whether rules are checkable.

Portable lesson: reliability is not a vague virtue; it is explicit lifecycle, useful review, bounded complexity, and verifiable contracts.
