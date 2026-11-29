# Agent runtime 设计说明

Codex subagent 的核心不是多一个脑子，而是多一道注意力边界。Root 与 child 共享世界、分开注意力，像一间工作室里的几张独立书桌。

Child 进入独立采样循环。模型完成一次采样后可能发起 tool call，tool result 回到 child 的一等上下文项，然后进入下一轮采样。Root 像总编辑一样消费这些结果。

并发上限限制活跃执行，不限制组织表达。这种消费形状意味着 runtime 必须具备可恢复、可观测、可限流和可治理的基础。

事实约束：

- Root 与 child 共享工作目录，使用独立对话历史；
- 一个 child turn 可以包含多次 `/responses` 请求；
- tool result 返回后，child 在同一个 turn 内继续；
- `turn`、`thread`、`mailbox`、`fork_turns` 和 `AgentMessage` 是协议名；
- child final 发送到直系 parent mailbox。
