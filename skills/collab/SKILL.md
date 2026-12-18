---
name: collab
description: 调用本机其他 CLI Agent（pi / codex / claude）执行独立只读代码审查（review）、冷读找茬辩论（battle）或隔离 Git worktree 原型试写（worktree）。当用户要求“叫 codex/pi/claude 看一下”、“找个异构模型 battle”、“独立 review”时触发。
---

# Collab

通过 `<skill_dir>/scripts/collab.py` 动态探测并调度本机 `pi` / `codex` / `claude`。原始流落 `<output>.log`，干净正文落 `--output <file>`，元数据落 `<output>.meta.json`。**始终直接读取 `--output` 文件获取完整结论**。

## 1. 先选定 Agent 与模型

- 用户已点名 agent/model（如“用 pi 6.3 astra 审一下”）→ 直接执行，不再追问。
- 用户未指定 → 先跑：
  ```bash
  python3 "$SKILL_DIR/scripts/collab.py" list
  ```
  列出现有 CLI 与实时可用模型，用 **1 个问题**让用户确认要用的 `agent + model` 及模式（`review` / `battle` / `worktree`），推荐位优先放与当前主控异构的强模型。

## 2. 三种模式

| 模式 | 权限与默认上限 | 用法 |
| --- | --- | --- |
| `review` | 只读，**默认 1 轮收口**（仅需复核关键修复时再 `resume`，硬上限 2 轮） | `collab.py review --agent <pi\|codex\|claude> [--model <m>] --cd <repo> --prompt-file <p> --output <out.md>` |
| `battle` | 只读冷读（纯设计探讨可加 `--no-repo`） | `collab.py battle --agent <...> [--model <m>] [--no-repo] --cd <repo> --prompt-file <p> --output <out.md>` |
| `worktree` | 自动在 `/tmp/collab-worktree-*` 建隔离 detached worktree 并放开写工具 | `collab.py worktree --agent <...> [--model <m>] --cd <repo> --prompt-file <p> --output <out.md>` |

- `battle --no-repo` 从空的临时目录启动，关闭文件工具。把讨论所需的材料写进提示词，不能同时传 `--add-dir`。此时只向 Codex 传递模型与 provider 名称，依赖用户配置的自定义 provider 不可用。
- 对 Codex，`--add-dir` 只在提示词中列出只读参考目录，保留沙箱原有的读写权限。需要强制全程只读时使用 `review` 或 `battle`。

## 3. Prompt 与审查收口规则

- **`review` 分两条独立轴检查**（不混排、仅限当前变更与验收边界，禁止编造信任边界外的极端科幻假设）：
  1. **需求对齐与真缺陷**：对照变更/验收契约查漏做、越界和真 bug，每条写清 `file:line` 与触发条件。
  2. **减法与品味**：抓重复逻辑、浅层单点包装、冗余状态机/新表；所有修复建议必须保持最小实现，不得引入多余抽象。
- **`battle` 严禁带入预设立场**：喂入中立问题背景、已核实事实与备选方案，不带情绪或引导词，要求对方直接挑最硬反例、隐含代价与前提漏洞。
- **异步等待与结果核验**：启动后等待完成通知，不轮询日志；结束后核对 `<output>.meta.json` 中 `exit_code == 0` 再读 `--output` 正文，只采纳贴合真实边界的最小修复并跑通项目原生验证。
