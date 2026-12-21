# zen-skills

个人通用 AI Agent Skill 仓库，单一事实源位于 `~/.config/zen-skills`，通过软链同步到本机多端 Agent（Antigravity / Codex / Claude Code / Pi）。

## 收录技能

名称中带 `zen` 的技能统一以 `-zen` 结尾。输入 `$write`、`$trim` 或 `$mylearn` 就能按用途查找。

### 模型 / 双向触发（Model-invoked）

| 技能 | 用途 |
|---|---|
| [`collab`](./skills/collab/SKILL.md) | 探测本机 `pi` / `codex` / `claude` 可用模型，执行只读审查、冷读辩论或隔离试写。用 `battle --no-repo` 只讨论给定材料 |
| [`grilling`](./skills/grilling/SKILL.md) | 沿设计树前沿分轮拷问高返工结构决策（事实自查、推荐答案、收尾输出决策总结表） |
| [`agents-md`](./skills/agents-md/SKILL.md) | 管理 `AGENTS.md` / `CLAUDE.md` / `GEMINI.md`：改前亮出现状与减法核查、确认落盘、改后输出全文 |
| [`taste-zen`](./skills/taste-zen/SKILL.md) | 读源码、研究成熟开源实现，用反例检验双方的判断，结合[设计原则讲清取舍](./skills/taste-zen/REFERENCES.md#怎样把原则讲到具体代码里)。[八类资料](./skills/taste-zen/REFERENCES.md)收录 32 个专题，含 [Pet 与 Cattle](./skills/taste-zen/references/data-systems.md#pet-与-cattle) |
| [`abstract-like-zen`](./skills/abstract-like-zen/SKILL.md) | 站在当前系统的角度，讲清谁给谁什么、拿到结果后怎么做，再看遗漏了什么、还能删掉什么。[案例](./skills/abstract-like-zen/references/boundary-anti-patterns.md)讲评测平台、取消转码和审批回执中的设计取舍 |
| [`analyze-badcase-for-zen`](./skills/analyze-badcase-for-zen/SKILL.md) | 用五个问题复盘失败，追查当时能知道什么、能做什么、哪些证据能推翻判断。[零售第 94 题](./skills/analyze-badcase-for-zen/references/cases.md)对照两次换货失败，说明归因怎样影响[判分和实验结论](./skills/analyze-badcase-for-zen/references/scoring.md) |
| [`write-zen`](./skills/write-zen/SKILL.md) | 写出读者一遍就能看懂的文章和技术文档。判断主旨、结构和详略，按需参考[共同写作](./skills/write-zen/references/coauthoring.md)和[独立读者检验](./skills/write-zen/references/review.md) |
| [`trim-zen`](./skills/trim-zen/SKILL.md) | 按用户积累的表达偏好精修中文技术文档。[调度器案例](./skills/trim-zen/references/concrete-writing.md)讲怎样决定详略，[误改反例](./skills/trim-zen/references/false-positives.md)讲如何保留原意。用[记录脚本](./skills/trim-zen/scripts/record_iteration.py)积累已认可的改写，更新规则时核对[评测用例](./skills/trim-zen/evals/evals.json) |
| [`plain-mr-summary`](./skills/plain-mr-summary/SKILL.md) | 用大白话总结 MR / PR / 分支改动与问题根因 |
| [`retrospective-doc`](./skills/retrospective-doc/SKILL.md) | 把已完成的多阶段工程或长 PR 整理成保留取舍与演进脉络的复盘综述 |
| [`code-flow-diagrams`](./skills/code-flow-diagrams/SKILL.md) | 基于源码绘制 Mermaid 架构、状态机、权限与多文件调用流程图并附简明说明，用 [validate_mermaid.py](./skills/code-flow-diagrams/scripts/validate_mermaid.py) 逐图渲染并检查换行 |
| [`write-like-me`](./skills/write-like-me/SKILL.md) | 检索用户历史写作样本以对齐表达风格 |
| [`dotfile-alchemist`](./skills/dotfile-alchemist/SKILL.md) | 在 macOS 上恢复、适配并验证 `dotm` 管理的 dotfiles 环境 |

### 仅手动触发（User-invoked）

| 技能 | 用途 |
|---|---|
| [`srh`](./skills/srh/SKILL.md) | 没跟上当前讲解时急停：退一步补前提、结合真实代码或数据用大白话重讲 |
| [`handoff`](./skills/handoff/SKILL.md) | 把当前会话压缩成跨工具交接单写进 OS 临时目录（带时间戳提醒、推荐技能与脱敏） |
| [`mylearn-zen`](./skills/mylearn-zen/SKILL.md) | 仅显式点名 `$mylearn-zen`：通过物理载体锚定、白纸再发明与故障压测吃透陌生系统 |

## 本地安装与漂移校验

仓库推荐直接克隆到 `~/.config/zen-skills`，使用 `./scripts/link-skills.sh` 统一管理四端软链（`~/.agents/skills`、`~/.codex/skills`、`~/.claude/skills`、`~/.pi/agent/skills`）：

```bash
chmod +x ./scripts/link-skills.sh ./install.sh
./scripts/link-skills.sh            # 同步四端软链（原真实目录备份到 /tmp/zen-skills-backups/）
./scripts/link-skills.sh --check    # 只读核查四端漂移，存在缺失或旧副本时返回非零
./scripts/link-skills.sh --target codex  # 仅同步指定端（agents|codex|claude|pi|all）
```

> `./install.sh` 保留为对 `./scripts/link-skills.sh` 的兼容封装。

## 日常更新流程

1. 直接在 `~/.config/zen-skills/skills/` 下增改 Skill（同步更新本 `README.md`）。
2. 新增、删除或重命名 Skill 后运行 `./scripts/link-skills.sh && ./scripts/link-skills.sh --check`。
3. 跑完语法与功能校验后本地提交：

```bash
git status
git add -A
git commit -m "feat: refine skills"
git push
```
