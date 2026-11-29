# Source Index

Use this index first. Pick 1-3 source digests after reading the target code. Do not load every reference by default.

## Code Taste And Local Structure

- Linux kernel coding style: https://www.kernel.org/doc/html/v6.6/process/coding-style.html
- Linus linked-list "good taste" example: https://github.com/mkirchner/linked-list-good-taste
- Rob Pike, "Notes on Programming in C": https://avida.cs.wright.edu/courses/CEG4350/Notes/Rob%20Pike%20Notes%20on%20Programming%20in%20C.html
- John Carmack, static analysis: https://www.gamedeveloper.com/programming/in-depth-static-code-analysis
- John Carmack, functional programming in C++: https://www.gamedeveloper.com/programming/in-depth-functional-programming-in-c-

Load `code-taste-linus-pike-carmack.md` when the discussion is about function shape, naming, special cases, explicit state, comments, local reasoning, or tool-checkable quality.

## Modularity And Complexity

- Parnas, "On the Criteria to Be Used in Decomposing Systems into Modules": https://cacm.acm.org/research/on-the-criteria-to-be-used-in-decomposing-systems-into-modules/
- Principles Wiki entry for Parnas: https://principles-wiki.net/resources%3Aon_the_criteria_to_be_used_in_decomposing_systems_into_modules
- Fred Brooks, "No Silver Bullet": https://en.wikipedia.org/wiki/No_Silver_Bullet
- Rich Hickey, "Simple Made Easy" notes: https://blog.markshead.com/1069/simple-made-easy-rich-hickey/
- John Ousterhout, "A Philosophy of Software Design" summary: https://www.mattduck.com/2021-04-a-philosophy-of-software-design.html

Load `modularity-complexity-parnas-brooks-hickey-oughterhout.md` when the code has unclear module boundaries, shallow wrappers, over-abstraction, tangled state/time/identity, or accidental complexity.

## Evolution And System Growth

- Martin Fowler, "Is Design Dead?": https://martinfowler.com/articles/designDead.html
- Hyrum's Law: https://lawsofsoftwareengineering.com/laws/hyrums-law/
- Joel Spolsky, "The Law of Leaky Abstractions": https://www.joelonsoftware.com/2002/11/11/the-law-of-leaky-abstractions/
- Gall's Law: https://lawsofsoftwareengineering.com/laws/galls-law/
- Richard Gabriel, "Worse is Better" overview: https://en.wikipedia.org/wiki/Worse_is_better

Load `evolution-systems-fowler-hyrum-leaky-gall.md` when the decision affects public behavior, compatibility, migration, API scope, reversibility, or system growth.

## Reliability, Review, And Verification

- Google Engineering Practices: https://google.github.io/eng-practices/
- What to look for in a code review: https://google.github.io/eng-practices/review/reviewer/looking-for.html
- Go Code Review Comments: https://go.dev/wiki/CodeReviewComments
- Google SRE Book, "Simplicity": https://sre.google/sre-book/simplicity/
- Google SRE Workbook, "Simplicity": https://sre.google/workbook/simplicity/
- SQLite Quality Management Plan: https://www.sqlite.org/qmplan.html
- NASA/JPL Power of Ten overview: https://en.wikipedia.org/wiki/The_Power_of_10%3A_Rules_for_Developing_Safety-Critical_Code

Load `reliability-review-sre-sqlite-google-nasa.md` when code needs stronger verification, resource/lifecycle management, review discipline, operational simplicity, or tool-checkable rules.

## Theory Building And Learning

- Peter Naur, "Programming as Theory Building" summaries and notes:
  - https://embeddedartistry.com/fieldatlas/programming-as-theory-building/
  - https://carpentries.org/blog/2016/10/programming-as-theory-building/
  - https://principles.zknill.io/software/programming-as-theory-building/
- Bret Victor, "Inventing on Principle": https://www.youtube.com/watch?v=EGqwXt90ZqA
- Mozilla notes on Bret Victor: https://hacks.mozilla.org/2012/04/bret-victors-inventing-on-principle-and-a-few-things-it-inspired/
- Dijkstra, "The Humble Programmer": https://cacm.acm.org/research/the-humble-programmer/

Load `theory-learning-naur-victor.md` when the user wants a guided learning session, not just an answer.
