---
name: trim-cn-tech-doc-valid-structure-7
source: 合成协议案例
ai_disease_level: low
notable_patterns:
  - 合法字段冒号
  - 合法三项配置
  - 合法三步顺序
  - 合法 Markdown 表格
  - 正文破折号
target_outcome: 只改真正的语言问题，不误删技术结构
---

# 重试策略如何执行？

## 字段

- `retry_count`: 最多重试次数，默认值为 3。
- `backoff_ms`: 首次退避时间，默认值为 500。
- `endpoint`: 请求地址，默认值为 `https://api.example.com/v1/jobs`。

`RetryPolicy` 支持三个模式：

- `safe`: 只重试幂等请求。
- `balanced`: 重试幂等请求和明确可恢复的失败。
- `fast`: 跳过退避，只用于本地压测。

## 执行顺序

1. 读取 `/etc/worker/retry.yaml`。
2. 校验 `retry_count` 和 `backoff_ms`。
3. 使用 `--dry-run` 输出计划，确认后再发请求。

| 状态码 | 行为 |
|---|---|
| 408 | 按当前模式重试 |
| 429 | 按 `Retry-After` 等待 |
| 500 | 记录失败并重试 |

5.5–5.6 使用同一套字段。失败处理有一个例外——收到 429 时，服务必须优先采用响应头里的等待时间。
