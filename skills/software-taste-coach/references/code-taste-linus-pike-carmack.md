# Code Taste: Linus, Pike, Carmack

Use this reference for local code shape: functions, names, state, comments, special cases, and analyzability.

## Linus / Kernel Taste

Sources:

- Linux kernel coding style: https://www.kernel.org/doc/html/v6.6/process/coding-style.html
- Linked-list good taste example: https://github.com/mkirchner/linked-list-good-taste

Core lesson: good code often comes from choosing a representation that removes exceptional control flow. Taste is not merely formatting; it is making the structure of the data make the algorithm obvious.

Useful principles:

- Avoid tricky expressions.
- Keep functions short enough that the control flow fits in the reader's head.
- Prefer early exits when they flatten nested conditions.
- Do not create a special case if a better representation can make the case ordinary.
- Use style to support maintenance with common tools, not to express personality.

Questions to ask about code:

- What special case is this branch compensating for?
- Can the data structure make the branch disappear?
- Is this indentation exposing complexity we should remove?
- Is the function doing one lifecycle step or several?
- Would a maintainer understand the common path first?

Misuse:

- Do not cargo-cult kernel C style into every language.
- Do not treat "short" as automatically better. A short function that hides state elsewhere can be worse.
- Do not turn taste into aggression. Use it to clarify design.

## Rob Pike

Source:

- "Notes on Programming in C": https://avida.cs.wright.edu/courses/CEG4350/Notes/Rob%20Pike%20Notes%20on%20Programming%20in%20C.html

Core lesson: clarity is a product of local reasoning, direct names, and code that does what it appears to do. Avoid cleverness that forces the reader to simulate too much hidden machinery.

Useful principles:

- Names should be clear enough for context, not ceremonially long.
- Make interfaces regular and unsurprising.
- Let tools do mechanical work.
- Simple text formats and composable tools often beat elaborate custom machinery.
- Comments should explain why, not substitute for clear code.

Questions to ask about code:

- Is the name carrying real information or bureaucratic noise?
- Does this helper make the call site clearer?
- Can I understand this code locally?
- Is the comment explaining intent, or apologizing for confusing code?
- Would text output make this more inspectable by humans and agents?

Misuse:

- Do not use "simple" as an excuse for under-designed lifecycle.
- Do not remove names that encode important domain constraints.

## John Carmack

Sources:

- Static analysis: https://www.gamedeveloper.com/programming/in-depth-static-code-analysis
- Functional programming in C++: https://www.gamedeveloper.com/programming/in-depth-functional-programming-in-c-

Core lesson: many bugs come from programmers not understanding all possible states. Make state explicit, reduce hidden mutation, use tools aggressively, and choose functional style when it makes reasoning easier.

Useful principles:

- Treat static analysis and compiler warnings as design feedback, not bureaucracy.
- Prefer explicit inputs and outputs over hidden ambient state.
- Make state transitions visible.
- Reduce mutable shared state, especially across concurrency boundaries.
- Quality is a tradeoff with cost and value, but reliability work can improve the way you think.

Questions to ask about code:

- What states can this code execute in?
- Are those states explicit in the type, metadata, or protocol?
- Who can mutate this state while another goroutine/task is running?
- Can a tool or test catch this class of bug?
- Is a functional or immutable shape simpler here?

Misuse:

- Do not turn static analysis into blind obedience.
- Do not make everything pure if the problem is inherently effectful; isolate effects instead.

## Combined Lens

When reviewing code, combine the three:

1. Linus: can representation delete branches?
2. Pike: can a reader understand this locally?
3. Carmack: are all states explicit and analyzable?

Portable lesson: tasteful code reduces the number of things the reader must keep in their head.
