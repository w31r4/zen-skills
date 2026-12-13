# Writing style for code flow documentation

Plain-language rules for the prose that accompanies diagrams. The goal is technical Chinese that reads like a real engineer wrote it, not AI-generated prose with metaphorical flourishes.

## Core rules

### 1. State facts. Don't editorialize.

**Bad**: "这张图最反直觉的发现是 safetyCheck 不是铁板一块！"
**Good**: "safetyCheck 的 5 类 UNSAFE 结果按 `ClassifierApprovable` 字段分两档。"

**Bad**: "核心卖点：default mode = '外壳透明，Inner 独秀'"
**Good**: "default mode 下外壳层的 step 2-4 都是 no-op，Inner 的结果直接返回。"

**Bad**: "这是一个值得读者留意的点..."
**Good**: （直接讲那个点，不需要 meta-comment）

Strip superlatives (最..., 极其..., 非常..., 十分...), strip editorializing (核心..., 关键事实..., 值得..., 重要地...), strip self-promotion (这张图展示了..., 我们可以看到..., 这说明...).

### 2. Never use AI-ism metaphorical verbs

These words are AI tells. Replace them.

| AI-ism | Plain replacement |
|---|---|
| 接住 | 处理 / 负责 / 接收 |
| 不碰（UI / 某某）| 不负责 / 不处理 |
| 碰到 | 涉及 / 遇到 |
| 拦（作动词）| 拒绝 / 阻止 / 检查 |
| 拦不住 | 无法阻止 / 不生效 |
| 兜住 | 覆盖 / 处理 |
| 兜底 | fallback / 作为默认处理 / 最后兜底（borderline OK, standard Chinese tech term but overused by AI）|
| 塞进 / 塞到 / 塞给 | 发送到 / 添加到 / 传给 / 写入 |
| 打成（作标记）| 标记为 |
| 打断 | 中断 |
| 卡住 | 被阻塞 / 被阻止 |
| 卡死 | 挂起 / 死锁 |
| 吃掉 | 消费 / 丢弃 |
| 吞 | 丢弃 / 忽略 |
| 戳 | 触发 |
| 扔回 | 返回 / 传回 |
| 抛给 | 传递给 |
| 吐出 | 返回 / 产出 |
| 撞 / 撞上 | 遇到 / 触发 |
| 踩坑 | 遇到问题 |
| 跑（ok in "跑代码"）| 执行 / 运行 |
| 先跑 | 先执行 |
| 依次跑 | 依次执行 |
| 能直接过 | 能直接通过 |
| 跳到 | 进入 / 转到 |
| 砍掉 | 删除 / 移除 |

**The rule of thumb**: if the verb describes a physical action (接、碰、拦、撞、塞、踩、跳、砍), and the subject is not actually physical, it's probably AI-ism. Use a technical verb instead.

### 3. No editorializing framing words

Drop these from prose:
- "核心..." / "关键..." / "重要..." (as framing)
- "最..." (as superlative)
- "反直觉" / "意外" / "令人惊讶"
- "值得..." / "必须..." (moralizing)
- "有意思的是" / "值得一提的是"
- "这张图最大的卖点"
- "本质上是" / "归根结底"
- "哲学" / "设计哲学" (unless really discussing philosophy)
- "视觉化" / "信息熵" / "心理模型" / "元原则"
- "跨图呼应" / "跨文档一致" (self-referential process commentary)

If you find yourself writing "这里最重要的是 X" — just write "X"。

### 4. Bold emphasis budget

Keep bold usage rare. Target: **less than one bolded phrase per paragraph**. Bold inflation kills emphasis.

Good bolding:
- Key technical terms on first introduction
- True exceptions ("⚠ `.claude/worktrees/` is the one exception")
- Negation of a common assumption ("`Passthrough=true` does **not** skip the engine")

Bad bolding:
- Every "important" sentence
- Proper nouns (tool names, function names — use `backticks` instead)
- Adverbs of emphasis ("这点**非常**关键")

### 5. Cite `文件:行号` for factual claims

Every non-trivial factual claim in prose should cite a file and line number:

**Bad**: "权限系统会先检查 deny rule。"
**Good**: "权限系统会先检查 deny rule（`permission/engine.go:1169-1181`）。"

This is non-negotiable for code architecture docs. Without line citations, readers can't verify claims and future docs drift from code.

### 6. Use tables for enumerable facts

When listing states, branches, tools, error codes, or any other enumeration, use a markdown table. It's more scannable than prose.

**Bad**:
> `Passthrough=true` 在以下 4 种情况下生效：首先是...，其次是...，然后是...，最后是...

**Good**:
```
| 场景 | 触发条件 | 结果 |
|---|---|---|
| webFetch | tool 非 core | Passthrough allow |
| Summarize | tool 非 core | Passthrough allow |
| mcp__* | 前缀匹配 | MCP allow |
| Write / Bash | core tool | Passthrough 被忽略 |
```

### 7. Technical loanwords are OK. Don't over-translate.

Keep: bypass, passthrough, dispatch, hook, fallback, polymorphic, refactor, compact, hint, trace, log, debug, build, deploy, fork, merge, scope, context, param, struct, interface, snapshot, overlay

Don't translate these to Chinese — the English terms are standard in engineering Chinese. Translating to 绕过 / 透传 / 分派 / 钩子 / 回退 etc. makes the text feel translated-from-English.

Mix freely: "Bypass mode 会绕过普通 ask，但不会绕过 safetyCheck。"

### 8. Section headers: short and informative

**Bad headers**:
- "二、Engine 主判决顺序：真正的决策骨架"
- "ask 面板与 remember：谁弹窗，谁写规则，谁放行"
- "子 agent 权限继承：普通子 agent、只读子 agent、背景子 agent"

**Good headers**:
- "二、Engine 主判决顺序"
- "五、ask 面板与 remember"
- "七、子 agent 权限继承"

The副标题 drama is unnecessary and reads as AI-generated. The section content will explain itself.

### 9. First-level bullet lists should have parallel structure

If you're writing a list where each item is a complete sentence, make them all complete sentences. If each item is a phrase, keep them all phrases. Mixed structure looks sloppy.

**Bad**:
- hook 在权限之前跑
- tool 只负责描述
- 最后是 engine 产出 Decision, 不负责 UI, ask 由 TUI 处理

**Good**:
- hook 在权限之前执行
- tool 只负责描述，不做判决
- engine 产出 Decision，UI 由 TUI 层处理

### 10. Avoid process commentary

Don't write meta-commentary about the doc itself.

**Bad**:
- "这张图展示了..."
- "下面我们来看看..."
- "图下方的表格..."
- "接下来讨论..."

**Good**: Just write the content. If the structure is clear, readers don't need narration.

Exception: in a large doc, a brief "本章包含 X / Y / Z 三节" intro is OK because it aids navigation.

## Prose structure patterns

### For each diagram

After the mermaid code block, follow this structure (adapt as needed):

1. **1-2 sentence context** — what the diagram shows, if it's not obvious from the title
2. **Key nodes** — if the diagram has 2-3 nodes that deserve explanation, list them as a short table or bullets
3. **Relevant facts** — tables of terminal states, branch conditions, or whatever is enumerable
4. **One subtle point** — if there's a trap or non-obvious behavior, call it out in a `**注**` or `**⚠**` callout

Don't make every diagram have every section. Adapt.

### For a whole document

Recommended structure:
- **Short top matter**: 1-sentence definition + list of configured linked docs
- **零、入口函数** or **零、命名澄清**: a quick-reference table / disambiguation if the code has confusing naming
- **一、...** through **七、...**: main content, one section per diagram or closely-related diagram group
- **附录 A · 场景速查表**: "if you see X, check function Y in file Z"
- **附录 B · 关键文件索引**: file list with one-line descriptions
- **附录 C · 颜色图例**: classDef palette + color → semantic mapping
- **附录 D · 节点 label 设计规范**: when to expand vs collapse polymorphic entries (if the doc is complex enough to need this)

Not every doc needs all appendices. Add them when:
- Appendix A: when the doc has > 5 diagrams and readers will use it as a reference
- Appendix B: when the code spans > 10 files
- Appendix C: when the doc has > 3 diagrams
- Appendix D: when you've had at least one "label consistency" bug (typically discovered in reader testing)

## Common rewriting recipes

These are actual "before / after" rewrites from real sessions. Use as calibration.

### Recipe 1: Drop the narrative frame

**Before**:
> 这张图的**核心卖点**是展示 "default mode = 什么都不做"。你可以看到外壳层几乎**完全透明**，Inner 的结果直接**穿过**所有 mode 层。这个"透明穿过"的特性是**非常重要**的，因为它是理解其他 mode 的**心理支架**。

**After**:
> default mode 下，外壳的 step 2-4 都是 no-op，Inner 的返回值直接成为最终结果。其他 mode 的行为都可以看作"在 default 基础上往这几个 step 里插入逻辑"。

### Recipe 2: Replace "碰 / 接住"

**Before**:
> Engine 只产出 Decision，**不碰 UI**。ask 的 UI 由 `TUIChecker + Bubble Tea panel` 这一层**接住**。

**After**:
> Engine 只产出 Decision，不负责 UI。ask 的 UI 由 `TUIChecker + Bubble Tea panel` 处理。

### Recipe 3: Remove AI-style emphasis inflation

**Before**:
> **真正的**判决顺序**严格按以下顺序**执行，**绝不**可调换：
> **Step 1a**: DenyRules **最高优先级**
> **Step 1b**: AskRules **紧随其后**
> ...

**After**:
> 判决顺序（顺序不可调整）：
> - Step 1a: DenyRules
> - Step 1b: AskRules
> ...

### Recipe 4: Drop the feel-good summary

**Before**:
> 这一套两层接口是 Go 惯用的 optional capability 模式的**完美体现**——既让低风险工具**不用写样板代码**，又给高风险工具**充分的自定义空间**。这种**优雅的设计**是 Go 社区多年来沉淀的最佳实践。

**After**:
> 两层接口是 Go 惯用的 optional capability 模式。好处：低风险工具不用写权限样板代码，agent 会用默认 passthrough 请求代替；需要自定义 shape 的工具通过实现 `PermissionedTool` 自己控制。

## Self-check before shipping

Before finalizing a doc, run through this:

1. **Grep for the anti-pattern list** — search the file for 接住, 碰, 拦不住, 兜住, 塞进, 打成, 卡住, 核心卖点, 最反直觉, 值得读者留意, 跨图呼应, 哲学, 视觉化. Replace any hits.
2. **Scan bold usage** — do any paragraphs have 3+ bolded phrases? Strip back.
3. **Scan superlatives** — grep for 最, 极其, 非常, 十分. Most hits should be removed.
4. **Check for meta-commentary** — grep for "这张图", "下面", "接下来". These should be rare.
5. **Verify file:line citations** — every factual claim should have one. If not, either add a citation or soften the claim.
6. **Check section headers** — any with长副标题 drama? Cut to the short version.

This takes 5 minutes and catches 80% of the AI-ism problems.
