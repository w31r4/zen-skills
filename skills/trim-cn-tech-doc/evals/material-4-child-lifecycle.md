# Child 的保存与继续使用

当 residency 满时，runtime 会挑选一个满足 completed、no active turn、empty mailbox 的 child 做 LRU eviction。卸载前会物化并保存 rollout，随后移除内存 thread。之后 followup_task 会 ensure thread loaded，再把 NEW_TASK 投进 InputQueue。

事实约束：

- 收件箱还有未处理消息的 child 不能被收起；
- `spawn_agent` 和唤醒空闲 child 的 `followup_task` 找不到可收起对象时立即返回 `AgentLimitReached`，不会排队；
- 后续消息继续原来的 child，不创建新的 child；
- `mailbox`、`spawn_agent`、`followup_task` 和 `AgentLimitReached` 是需要保留的名称。
