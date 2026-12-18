# Self-iteration hook

## 何时记录

用户接受修改后再评估。满足以下条件之一时记录候选：

- 用户明确指出某个词“不知所谓”“掉书袋”或难以理解，并接受了替换；
- 同一语言问题在两个以上位置出现；
- 现有规则导致错误替换，用户要求保留原词；
- 新例子可以脱离当前文档复用。

一次性偏好、完整文档、秘密、个人数据和未确认的替换不记录。

## 记录候选

在 `trim-cn-tech-doc` 技能目录下运行。

```bash
python3 scripts/record_iteration.py \
  --source "<document or conversation>" \
  --category "<translated-term|metaphor|abstract-noun|abstraction-level|false-positive>" \
  --before "<minimal original phrase>" \
  --after "<accepted replacement>" \
  --evidence "<why this is reusable>"
```

默认写入：

```text
~/.platform/state/trim-cn-tech-doc/self-iteration.jsonl
```

脚本只追加新记录，初始状态为 `candidate`。它将 `[category, before, after]` 编码为紧凑的 UTF-8 JSON 数组，计算 SHA-256 指纹。相同改写只记录一次。

## 晋升为规则或 eval

只有用户明确要求更新、补充或维护 skill 时才能晋升候选。逐条检查：

1. 替换是否保留原事实；
2. 原词是否为必须保留的协议名或源码标识符；
3. 例子是否适用于其他中文技术文档；
4. 是否已有等价规则，避免重复；
5. 是否需要上下文判断，避免写成全局替换规则。

通过后执行：

1. 将最小 before/after 例子加入 `references/plain-language-patterns.md`；
2. 将覆盖该模式的输入加入 `evals/`，并更新 `evals/evals.json`；
3. 只有工作流发生变化时才修改 `SKILL.md`；
4. 按 `evals/evals.json` 的 `id` 找到 `evals/material-<id>-*.md`，把对应路径填入 `prompt` 的“本地路径”，逐项核对受影响用例的实际结果与 `expected_output`。
5. 在技能目录下运行 skill-creator 的格式校验器。

```bash
uv run --with pyyaml python "${CODEX_HOME:-$HOME/.codex}/skills/.system/skill-creator/scripts/quick_validate.py" .
```

候选不通过时保留记录，并将 `status` 更新为 `rejected` 需要另行设计；当前记录脚本只负责安全追加 `candidate`，不会改写历史。
