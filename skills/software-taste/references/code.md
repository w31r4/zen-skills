# 局部代码品味

特殊情况、数据结构、命名、接口、错误处理与并发生命周期。原专题编号 1–3。

| Layer | Source | Core Insight |
|-------|--------|--------------|
| Local structure | Linus Torvalds | Good taste eliminates special cases; data structures > branching logic |
| Local structure | Rob Pike | Clarity is not about rules — naming and structure serve understanding |
| Local structure | Go review culture | Naming, error handling, interface size, concurrency lifecycle |

---

## 1. Linus Torvalds — Good Taste & Linux Kernel Style

**Core insight (linked-list example):** Good taste means rewriting code so that special cases disappear and become the normal case. The "tasteful" linked-list removal uses an indirect pointer (`list_item **p = &head`) to unify the head-removal case with the general case — eliminating the `if (prev) ... else ...` branch entirely.

> "I don't want you to understand why it doesn't have the if statement. I want you to understand that sometimes you can see a problem in a different way and rewrite it so that a special case goes away and becomes the normal case, and that's good code." — Linus Torvalds

**Kernel coding style principles:**
- 8-character indentation forces you to keep nesting shallow; if you need >3 levels, your function is broken
- Functions should be short (one screenful), do one thing, and do it well
- Use `goto` for centralized error cleanup (one exit path with cleanup labels) — this is the *tasteful* error handling pattern in C
- Naming: global functions get descriptive names; local vars can be short (`i`, `tmp`). No Hungarian notation, no CamelCase
- Data structures are more important than algorithms: "Bad programmers worry about the code. Good programmers worry about data structures and their relationships."
- Avoid `inline` keyword abuse — let the compiler decide; premature inlining hides complexity
- Function return values: if the function returns whether it succeeded/failed, use 0 for success (Unix convention). If it computes a result, return the result (NULL on failure)

---

## 2. Rob Pike — Notes on Programming in C

**Variable naming:**
- Length is not a virtue; clarity is. `maxphysaddr` for a global, `np` for a local pointer — context fills in the rest
- Minimum-length, maximum-information names. Let context disambiguate
- Consistency matters more than any single naming rule

**Pointers as notation:**
- A pointer is a name for exactly one object — cleaner than array[index] which requires proving index is valid
- Pointer notation reduces ink and compiler effort vs complex index expressions
- Correct use of pointers simplifies code; they are "sharp tools used well"

**Procedure vs function names:**
- Procedures reflect what they DO; functions reflect what they RETURN
- `validsize(x)` >> `checksize(x)` because the latter doesn't tell you what `true` means

**Comments:**
- Err on the side of eliminating comments
- If your code needs a comment to be understood, rewrite it
- Use comments only as introduction to what follows, or to explain global data
- Never: banner comments, cute typography, restating the code

**Complexity — Pike's 6 Rules:**
1. You can't tell where a program will spend its time. Don't optimize without measuring
2. Measure. Don't tune until you've measured
3. Fancy algorithms are slow when n is small, and n is usually small
4. Fancy algorithms are buggier and harder to implement. Use simple algorithms and simple data structures
5. **Data dominates.** If you've chosen the right data structures and organized things well, the algorithms will almost always be self-evident
6. There is no Rule 6

**Programming with data:**
- Encode complexity in data (tables) rather than code (if-statements)
- Data-driven programs + function pointers = the heart of OO programming without the ceremony
- "I cannot recommend an implementation style more highly. All the programs I have organized this way have survived comfortably after much development"

---

## 3. Go Code Review Comments

**Interface design:**
- Interfaces belong in the package that USES them, not the package that implements them
- Don't define interfaces before they are used — without realistic usage examples, you can't know what methods belong
- Don't define interfaces "for mocking" on the implementor side. Return concrete types
- Implementors return concrete types; consumers define interfaces

**Naming:**
- Variable names should be short. The further from declaration, the more descriptive
- Package names: avoid `util`, `common`, `misc`. The package name is part of every reference
- Receiver names: 1-2 letter abbreviation of type. Never `this`, `self`, `me`
- Initialisms stay consistent case: `URL` not `Url`, `ID` not `Id`

**Error handling:**
- Never discard errors with `_`
- Indent error flow (handle error first, return early). Normal path at minimal indentation
- Error strings: lowercase, no punctuation (they're composed into larger messages)
- Don't panic for normal error handling

**Goroutine lifetimes:**
- Make it clear when goroutines exit. Leaking goroutines is a common source of subtle bugs
- Prefer synchronous functions — callers can easily add concurrency, but can't remove it

**Key philosophy:**
- Line length: break lines by semantics, not arbitrary length. If lines are too long, the problem is long names or complex semantics
- "If someone says your code is not obvious, then it isn't"
- Don't pass pointers just to save bytes. If a function only uses `*x`, pass the value
