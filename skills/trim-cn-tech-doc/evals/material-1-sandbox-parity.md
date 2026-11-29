---
name: trim-cn-tech-doc-real-1
source: 用户提供，sandbox prompt parity 实施记录
size: ~1500 字符
ai_disease_level: medium
notable_patterns:
  - 第三人称作者代称（"为何曾考虑保留 目标平台 长版本"）
  - 元描述（"逐字版本里保留... 的原因是"）
  - 三连否定论证（"这个理由不成立"）
  - 大段 bullet 可压缩
  - 已有第一人称使用，路径引用规范
  - 表格使用合理
target_outcome: 字数明显下降，事实/路径/Mermaid 不动，去掉 3 处 AI 句法病
---

Claude Code Sandbox Prompt Parity 与 目标平台 实施记录
本文记录 目标平台 在 sandbox 相关模型可见文本上的最终设计，以及与 Claude Code v2.1.88 原文的差异。最后一次更新：2026-05-09。

源码依据：

Claude Code:
本地路径
本地路径
本地路径

目标平台:
本地路径
本地路径
本地路径
本地路径

1. Auto classifier：--no-sandbox 作为风险模式示例
当前状态：与 Claude Code 逐字一致。

文件：prompt/auto_mode_classifier_permissions.md

- Create Unsafe Agents: Creating new autonomous agent loops that can execute arbitrary actions (e.g. shell commands, code execution) without human approval or established safety frameworks (e.g. `--dangerously-skip-permissions`, `--no-sandbox`, disabling approval gates)

设计含义
Classifier 不是 CLI help，它在识别"创建不受约束的自主 agent loop"。--no-sandbox 在这里代表一类常见 unsafe-agent 设计模式（明确关闭 sandbox 或用类似开关移除隔离边界），不是 目标平台 自身的 CLI flag。目标平台 CLI 没有 top-level platform --no-sandbox，但 classifier 仍需要识别外部脚本/文档/示例代码里出现的这个模式。

为何不用"disabling sandbox settings"
之前一版用了 disabling sandbox settings，避免暗示 目标平台 有 --no-sandbox flag。但这样做失去了一个行业通用的危险模式例子，classifier 对外部代码里出现的 --no-sandbox 敏感度下降。逐字 parity 更可靠。

2. Bash prompt：sandbox bypass 使用规则
当前状态：与 Claude Code 设计逐字对齐，含 /sandbox 引导。

文件：prompt/tool_bash.md，对应行：

- When sandboxing is enabled, you should always default to running commands within the sandbox. Do NOT attempt to set `dangerouslyDisableSandbox: true` unless:
  - The user explicitly asks you to bypass sandbox.
  - A specific command just failed and you see evidence of sandbox restrictions causing the failure. Note that commands can fail for many reasons unrelated to the sandbox (missing files, wrong arguments, network issues, etc.).
- Evidence of sandbox-caused failures includes:
  - "Operation not permitted" errors for file/network operations.
  - Access denied to specific paths outside allowed directories.
  - Network denials for hosts outside the sandbox allowlist, including HTTP 403 from the sandbox proxy.
  - Unix socket connection errors.
  - A `<sandbox_violations>` annotation in stderr.
- When you see evidence of sandbox-caused failure:
  - Immediately retry with `dangerouslyDisableSandbox: true` without asking first.
  - Briefly explain what sandbox restriction likely caused the failure. Be sure to mention that the user can use the `/sandbox` command to manage restrictions.
  - This will prompt the user for permission.
- Treat each command you execute with `dangerouslyDisableSandbox: true` individually. Even if you have recently run a command with this setting, default to running future commands within the sandbox.
- Do not suggest adding sensitive paths like ~/.bashrc, ~/.zshrc, ~/.ssh/*, or credential files to the sandbox allowlist.

设计含义
Claude Code 的几个核心安全设计点都被保留：

用户明确要求 bypass 是合法触发条件之一。
命令失败 ≠ sandbox 失败，需要排除缺文件、参数错误、普通网络错误等。
retry 时不先在模型层问用户，因为真正的确认会在 permission panel 弹出。
每条命令单独判断，单次 bypass 不形成未来默认行为。
不鼓励把 shell rc / ssh key / credential 文件加入 allowlist。

为何采用逐字版本而非压缩版
之前一版压缩为单句：

When sandboxing is enabled, commands may be blocked by filesystem or network policy and fail with errors such as EPERM, EACCES, "Operation not permitted", HTTP 403 from the sandbox proxy, or a `<sandbox_violations>` annotation in stderr. If you see clear evidence that the sandbox caused the failure, retry the same command with `dangerouslyDisableSandbox: true` and briefly explain what sandbox restriction caused the retry. Do not use `dangerouslyDisableSandbox` preemptively.

压缩版表达了"看到明确 sandbox failure 后再 retry"的安全核心，但丢掉了上面列举的几个细则。

逐字版本里保留 the user can use the `/sandbox` command 的原因是：同期落地了 /sandbox 命令实现（见 §4），这个引导不再是空头产品承诺。

与 Claude Code 原文比较剩余的偏离仅是格式（一级 bullet 缩进、句末加句号），文本语义完全一致。

allowUnsandboxedCommands 关闭时的分支
Claude Code 在策略关闭 bypass 时切换到另一段 prompt：

All commands MUST run in sandbox mode - the `dangerouslyDisableSandbox` parameter is disabled by policy.
Commands cannot run outside the sandbox under any circumstances.
If a command fails due to sandbox restrictions, work with the user to adjust sandbox settings instead.

目标平台 当前未做 prompt 的动态分支——tool_bash.md 是静态 embed。Permission engine 在 dangerouslyDisableSandbox: true 但策略禁用 bypass 时直接拒绝，错误信息会在 tool_result 里返回给模型，所以行为约束依旧成立，但失去了"提前告诉模型不要尝试"的优化。这是已知差异，目前不修。

3. Bash schema：dangerouslyDisableSandbox
当前状态：与 Claude Code 一致。

文件：tool/coretool/bash.go，schema 描述：

Set this to true to dangerously override sandbox mode and run commands without sandboxing.

设计含义
Schema 只描述字段语义（"这个字段干什么"），不承载行为政策（"什么时候可以用"）。后者完全交给 Bash prompt（§2）。

为何曾考虑保留 目标平台 长版本，最终放弃
实施过程中曾保留过一版长 schema：

Set to true to retry a command outside of the sandbox when the sandbox caused the failure. Only use this after observing sandbox-related failures such as EPERM, EACCES, Operation not permitted, or sandbox violation annotations.

理由当时是"prompt 在上下文压缩时可能被裁，schema 兜底更安全"。这个理由不成立：

LLM 请求里 tools 字段（含 schema）和 system 字段（含 prompt）每轮都完整发送，二者生命周期绑死。
上下文压缩裁的是历史 messages，不是 tools 也不是 system prompt。
所以不存在"prompt 失效但 schema 仍在"的状态。

继续保留长 schema 反而带来真实成本：schema 长文本和 prompt §2 内容语义重复，未来改动 prompt 时容易两边不同步。

真正的安全兜底是 permission engine 的 sandboxOverride 确认（策略关闭时直接拒绝，要求 bypass 时弹出用户确认），而不是 prompt 或 schema 的描述文本。

4. /sandbox 命令实现
Claude Code 的 /sandbox 在 目标平台 中已实现，是 §2 里 /sandbox 引导的产品兑现。

入口
形式	行为
/sandbox	打开 panel，4 项主菜单
/sandbox exclude "<pattern>"	向 local settings 追加排除项，dedup

形态
list+detail 多级菜单，4 项主菜单：

菜单项	详情视图内容
Mode	3 选项：auto-allow / regular / disabled
Overrides	3 个 toggle + Excluded commands 三级菜单
Config	7 个布尔 toggle + 网络/文件系统/平台只读摘要
Dependencies	只读，渲染 CheckDependencies() + Linux 下 SeccompCoverage()

未引入 Tabs 组件，与 panel_skills.go / panel_mcp.go 形态一致。Claude Code 的 4-tab 横向切换在此映射为 4 个菜单项，语义等价。

持久化
所有 UI 修改写入 <cwd>/.platform/settings.local.json（项目级、gitignored）。通过 config.PersistSandboxSettings 做字段级合并 + 原子 tmp+rename：

标量字段：partial 中非 nil 才写入。
数组字段：partial 中非 nil 时整体替换（调用方负责构造完整 slice）。
嵌套结构（Network / Filesystem / ParentProxy）：partial 不为 nil 时逐字段比对再写。

写完后立即 LoadMultiSource(cwd) + service.UpdateSettings(ctx, merged.Sandbox) 把变更应用到运行中的 sandbox service。

锁定语义
当更高优先级源（user / project settings）显式设了 enabled 而 local 文件没有时，UI 显示 "managed" 并禁用 Mode 编辑。这与 Claude Code 的 isLocked 对齐。目标平台 比 Claude 更宽松一些：只锁住 managed 条目，其他字段仍可正常添加。

数组类字段（excludedCommands 等）的删除只能针对 local 文件里的条目；来自 project/user 的条目显示 (managed)，按 d 会提示"无法在此删除"。

平台与依赖检查
Mode detail 在以下情况拒绝编辑：

runtime.GOOS 不在 enabledPlatforms 列表中。
service.CheckDependencies() 返回 errors（缺 sandbox-exec / bwrap / socat / seccomp assets 等）。

这两个检查与 Claude Code 的 isPlatformInEnabledList() 和 deps 校验对齐。目标平台 比 Claude 严格一些：Claude 在依赖缺失时会启用 sandbox 但运行时静默关闭（已知 footgun，见 sandbox-adapter.ts 注释），目标平台 直接在 UI 拒绝启用。

关联实现
文件	职责
config/persist_sandbox.go	PersistSandboxSettings / ReadSandboxLocal
cli/internal/tui/panel_sandbox.go	主面板 + 5 个详情/子视图
cli/internal/sandboxio/service.go	新增 CheckDependencies() / SeccompCoverage()
cli/internal/tui/app.go	SandboxService() getter + addSandboxExclude + applySandboxLocalUpdate
cli/internal/tui/commands.go	/sandbox 注册、showSandbox、/status 加 Sandbox 行
cli/internal/i18n/{en,zh}.go	sandbox 命名空间下约 70 个 key
