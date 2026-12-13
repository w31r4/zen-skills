# AI-ism Watch

A list of words and phrases to grep for before declaring a section done. These are the tells that make a doc feel auto-generated.

## How to use

After drafting a section, run:

```bash
# Adjust the path to your draft
grep -nE '(吐出|吐字|串味|跳到|砍掉|戳|吃掉|碰到|不碰|塞回|塞进|塞给|兜住|拦不住|抛给|核心|关键事实|值得|本质上是|归根结底|意外|令人惊讶|其实|事实上|不得不说|众所周知|显而易见|令人深思|大概|据说|或许|可能存在|某种程度上|一定程度上|deeply|truly|actually|essentially|fundamentally|surprisingly|delve|leverage|robust|seamless|crucial|paramount|cutting-edge|game-changer|revolutionary|tapestry|nuanced|stark)' your-draft.md
```

Replace each hit with a more direct phrasing. If you can't find one, the sentence usually doesn't need to be there.

## Categories

### Filler-judgment words (Chinese)

Words that signal evaluation without adding information:

- **核心** — almost always removable. "核心问题是" → "问题是".
- **关键** — same. "关键步骤" → "步骤" if context already made it clear.
- **值得** — softener for opinion. "值得停一下" → just say what to look at.
- **本质上是 / 归根结底** — "essentially / at the root" — usually skippable.
- **意外 / 令人惊讶 / 出乎意料** — judgment without facts. Either name the surprise or skip.

### Hedging words (when used to avoid commitment)

- **大概 / 或许 / 可能** — fine when you genuinely don't know. Bad when used to soften a statement you actually believe.
- **某种程度上 / 一定程度上** — almost always weakens the prose with no gain.

### English AI-isms

The dead giveaways of LLM-generated prose:

- **delve / delve into** — replace with "look at" or "examine".
- **leverage** — replace with "use".
- **robust / seamless / crucial / paramount** — usually empty intensifiers. Either name the property concretely or omit.
- **cutting-edge / game-changer / revolutionary** — almost never appropriate in a technical retro.
- **tapestry / nuanced / stark** — feature words; rarely add information.
- **deeply / truly / actually / essentially / fundamentally / surprisingly** — adverb fillers. If a fact is significant, it stands on its own.
- **It's worth noting / It's important to note** — if you're noting it, just say it.

### Casual Chinese verbs that read AI-ish

The skill that wrote this doc had a habit of overusing:

- **塞** (塞回 / 塞进 / 塞给) — too colloquial. Use "返回 / 写入 / 传给".
- **碰 / 不碰** — vague. Use "访问 / 不访问 / 不调用".
- **吐 / 吐出** — vague. Use "返回 / 输出".
- **戳** (as in 戳一下 to mean "trigger") — informal. Use "触发 / 调用".
- **跳到 / 砍掉 / 串味** — same problem.
- **吃掉** — vague. Use the specific verb (consumed / merged / dropped).

### "Looks plain but is empty" English phrases

- "It's worth noting that..."
- "In essence,..."
- "Ultimately,..."
- "At its core,..."
- "By way of comparison,..."
- "It bears repeating that..."

### Numbers you may have invented

After drafting, grep for:

```bash
grep -nE '([0-9]+ ?(分钟|秒|小时|天|周|个月|年|次|条|个|MB|KB|GB|MiB|KiB)|[0-9]+ ?(min|sec|hour|day|week|month|year|MB|KB|GB))' your-draft.md
```

For each hit, ask: do I have a source for this number? If not, either:

- Remove it entirely.
- Replace with a vague but honest phrasing ("an earlier review", "the first version").
- Confirm with the user if the number actually matters.

The two most common fabrications: "we worked on this for X weeks" and "the limit is X bytes". Both are easy for the reader to spot if wrong.

## Section-specific watchouts

### Section 6 (Architecture) and 7 (Boundaries)

- "Critical" / "key" / "core" — overused. The reader can tell what's important from the prose structure.
- "Note that" / "请注意" — instead, just write the thing being noted.

### Section 9 (Rejected)

- Reasons for rejection should be specific and short. "It would have been too complex" is not a reason — what specifically was the complexity?

### Section 10 (Incident retro)

- Avoid making the bug sound dramatic. "A catastrophic race condition" → "a race condition". Let the consequences speak for themselves.

### Section 13 (Limits)

- Don't apologize. "We unfortunately did not have time to..." → "Not done in this round:".
- Don't promise. "Will be fixed in v2" without a real plan → "Pending decision".

## When the AI-ism is intentional

Some informal phrasing belongs in the doc deliberately — quoting the user, capturing the original tone of a discussion. That's fine. The watch list applies to your own writing, not to material you're explicitly quoting (with proper attribution and depersonalization per `preferences.md`).

## Final pass

Before declaring a section done:

1. Read it aloud in your head. If a sentence sounds like a LinkedIn post, rewrite it.
2. Grep with the lists above.
3. Re-read once with the question: "If I were skeptical of this doc, which sentence would I roll my eyes at?"
