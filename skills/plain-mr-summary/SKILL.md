---
name: plain-mr-summary
description: Use when the user asks to explain a merge request, pull request, branch, commit series, diff, or review fix in plain human language, especially with phrases like "说人话", "整体介绍", "不要太长", "这个 MR 修了什么", or "为什么会有这个 bug".
---

# Plain MR Summary

Use this skill to turn a technical change set into a short, human-readable explanation.

## Workflow

1. Ground the answer in current source or git history when a repo is available.
   Check the branch, commits, and diff before summarizing.
2. Lead with the product/user-visible meaning, not implementation details.
3. Explain the root cause in plain language when the user asks "why".
4. Mention tests only briefly unless the user asks for verification detail.
5. Clearly separate what this MR includes from related work that is not included.

## Output Style

- Match the user's language. If the user asks in Chinese, answer in Chinese.
- Keep it concise by default: 3-6 bullets or 2-4 short paragraphs.
- Avoid raw symbol lists unless they clarify the point.
- Prefer concrete phrases like "图片看起来发了但实际没传给子 agent" over vague labels like "state lifecycle mismatch".
- Do not oversell. Say "主要修..." or "这个 MR 解决..." instead of marketing copy.

## Useful Structure

For "介绍这个 MR":

```text
这个 MR 主要修的是 ...

具体来说：
- ...
- ...
- ...

不包含：...
```

For "为什么会出这个 bug":

```text
根因是 ...

以前 ...；重构后 ...。问题出在部分路径还按旧心智写，所以 ...
```

