# 存储与控制模型

过程状态、权威事实、派生数据、可重启性、存储选型和控制循环。原专题编号 26–27、30。

| Layer | Source | Core Insight |
|-------|--------|--------------|
| Data architecture | Martin Kleppmann | System of record vs. derived data — know which data is authoritative and which is a rebuildable projection of the event log |
| Data architecture | Michael Stonebraker | "One size does not fit all" — a general-purpose engine pays four nameable costs (concurrency control, WAL, latching, buffer pool) to stay general |
| Control loops | Kubernetes / Level-Triggered Design | Separate storage primitives from control-plane logic; choose level-triggered reconciliation (Spec vs. Status) vs. edge-triggered workflows independently of the database engine |

## Pet 与 Cattle

**能重跑一次，就能找回上一次的结果吗？** 假设一个 Worker 正在给一批录音打分，跑到一半进程退出了。换一个 Worker 接手，它需要知道上一轮每道题跑到了哪一步吗？

如果每道题都能独立、安全地重跑，且成功后才提交最终结果，接手的 Worker 只需从题集中找出还没有结果的题。记录哪道题因何中断，恢复时直接重做那道题。为每一步保存进度，再写一套从任意步骤继续执行的逻辑，可能比重跑本身更复杂。

再换一个条件。昨天的月报已经发布，今天有人要追查其中一道题为什么判错。即使录音和提示词都还在，重新调用 Judge 也可能给出不同的答案。要解释当时的结论，得保留那次判决和它依据的记录。如果读者只需要原样查看月报，保留发布时的报告成品就可能够了。

**一次执行可以是 Cattle，但它产生的某些事实可能是 Pet。** 这里借用这组比喻，把两个问题分开看。

- **Cattle** 关注能否替换。换一个执行者，从现有输入重新开始，会不会重复触发外部操作？重做的时间和成本能否接受？
- **Pet** 关注能否找回原件。用户需要的是一份满足要求的新结果，还是当时确实发生过的那一次？丢了以后，靠什么证明或恢复它？

### 用评测平台推演一次

| 丢失了什么 | 丢失后会怎样 | 可以怎么处理 |
|---|---|---|
| 哪个 Worker 正在执行某道题 | 暂时无法判断旧执行是否还在运行 | 用内存或 Redis 管理短期租约。能安全接手后再派发 |
| 平台记录的剩余并发槽位 | 可能把仍在使用的槽位当成空闲 | 核实在途任务后重算，避免重复分配 |
| 可安全重跑的一道题执行到哪一步 | 最多重做这道题 | 重跑成本可接受时，省去逐步保存的检查点 |
| 原始通话录音 | 再打一次电话也找不回当时的交互 | 需要复听或重评时，持久化原始录音，数据库保留关联信息 |
| 正式报告采信的 Judge 判决 | 重新评分可能改变历史结论 | 需要逐题追溯时，持久化当次判决及其依据，让报告指向对应版本 |
| 实验当前的完成率 | 掌握题集和最终结果就能重算 | 查询时推导，需要加速时再缓存 |

### 什么会推翻上面的判断？

假如 Worker 在发出评测报告后、写入发送结果前退出，数据库里仍然没有结果。再执行一次，收件人可能收到两份报告。此时需要凭原请求的业务标识向服务方核对，或确认重试能由服务方去重。单凭“没有结果”已经无法判断下一步。

回到设计上，分别问清楚哪些工作可以丢掉重做，哪些事实必须保留，哪些值可以重新计算，再决定是否需要数据库、Redis、文件或检查点。可以对照本篇第 26 节的权威数据与派生数据，以及[可靠性与容错](reliability.md)第 29 节的故障隔离与重试条件。

---

## 26. Martin Kleppmann — System of Record vs. Derived Data

**Core insight:** explicitly tag every piece of data, per dataset, as either the authoritative fact (system of record) or a rebuildable projection of some other fact (derived data) — and treat losing each of those very differently.

> "A system of record holds the authoritative version of your data. When new data comes in... it is first written here." "Derived data systems are the result of taking some existing data from another system and transforming or processing it in some way... If you lose derived data, you can re-create it from the original source. Denormalized values, indexes and materialized views are examples of derived data."

**On this being a property of usage, not of the tool:**

> "The distinction between system of record and derived data system depends not on the tool, but on how you use it in your application... Most databases, storage engines and query languages are not inherently a system of record or a derived system."

**On the log as the more fundamental structure underneath both:**

> "By separating mutable state from the immutable event log, you can derive several different read-oriented representations from the same log of events."

**On the right emotional posture for distributed systems:** "We will now turn our pessimism to the maximum, and assume that anything that can go wrong will go wrong" — the practical corollary being that suspicion, pessimism, and paranoia about partial failure are the correct default, not an overreaction.

**Design lens:** "if this table, cache, or index disappeared right now, could we rebuild it, and from what?" is a concrete review question distinct from the existing Data Model Lens's "Derivation" question — that one is about one table's relationship to other tables inside a single schema; this one is about system-wide architecture, where the event log (or equivalent authoritative source) is the one true history and every downstream database, cache, and search index is a replaceable, rebuildable view of it.

**Backend implication:** for any table populated by an event bus or message-queue consumer, ask directly — is this table authoritative, or a materialized view of the event stream; if the topic were replayed from the beginning, would this table need to exist in its current form at all?

Source: Martin Kleppmann, *Designing Data-Intensive Applications* (O'Reilly, 2017), Part III "Derived Data" and Chapter 9 "The Trouble with Distributed Systems."

---

## 27. Michael Stonebraker — "One Size Does Not Fit All"

**Core insight:** a general-purpose relational engine is general because it pays specific, nameable overhead on every operation to stay general — and a system willing to give up that generality can shed the overhead and run an order of magnitude faster for its specific workload.

> "I believe that 'one size does not fit all'. I.e. in every vertical market I can think of, there is a way to beat legacy relational DBMSs by 1-2 orders of magnitude. The techniques used vary from market to market."

**On naming exactly what a general-purpose engine pays for:**

> "We identified 4 sources of significant OLTP overhead (concurrency control, write-ahead logging, latching and buffer pool management). Unless you make a big dent in ALL FOUR of these sources, you will not run dramatically faster than current disk-based RDBMSs."

**Design lens:** "why is this in Postgres" is not a complete design question by itself — the sharper version is "what generality is this workload paying for that it doesn't need, and is there a specialized store that would trade away exactly that generality for a specific win." This doesn't argue for defaulting to specialized engines everywhere — that would just be a different dogma — it argues for treating "we already have Postgres, put it there" as a default that needs to be argued for, not assumed for free.

**Backend implication:** a polyglot backend stack — e.g., Postgres for business ledgers, Redis/Valkey for expiring leases, rate-limits, and queues, a message broker for events, and object storage for blobs — is already, in practice, a Stonebraker-style specialization decision. This section gives explicit vocabulary for the next such decision: when a genuinely new kind of data shows up (time-series billing metrics, full-text search, vector embeddings), the question is which specific overhead that data's access pattern doesn't need to pay.

Source: Michael Stonebraker, interview "One Size does not fit all," ODBMS.org / KDnuggets, 2012; Stonebraker et al., "Through the OLTP Looking Glass and What We Found There" (SIGMOD 2008).

---

## 30. Level-Triggered Control Loops vs. Edge-Triggered Workflows

**Core distinction:** Do not conflate the storage engine (`etcd` vs. SQL), the validation/API gate, and the control strategy:

- **Passive store vs. active control plane:** `etcd` does not validate schemas, understand `Spec`/`Status`, or reconcile goals; it is only a replicated KV store with Raft consensus, monotonic revisions, watch streams, and leases. API servers validate static constraints before write; external controllers observe state and drive side effects.
- **Level-triggered vs. edge-triggered is orthogonal to storage:** Level-triggered loops continuously compare desired state (`Spec`) against observed reality (`Status`), naturally surviving missed notifications and process restarts. Edge-triggered workflows persist and advance explicit transition steps when every intermediate step carries audit or business obligations. Both patterns can run on PostgreSQL or on KV/etcd.
- **Compacted store history is not domain rollback:** Engine-level MVCC revisions and WAL segments exist for concurrency control and watch resumption, and are periodically compacted. Rollback in business or orchestration systems requires explicit immutable snapshot records (e.g., Kubernetes `ReplicaSet`, frozen `question_revisions`).
