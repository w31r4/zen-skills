# zen-skills

维护个人通用 AI Agent Skill 的单一事实源仓库（克隆于 `~/.config/zen-skills`）。

## 目录规范

- `skills/<name>/SKILL.md`：Skill 主定义，`name` 必须与目录名完全一致；可选 `agents/openai.yaml`、`scripts/`、`references/`。
- **公开仓边界**：严禁在 `SKILL.md` 或脚本中硬编码公司内网地址、私钥 Token、或业务专有仓库路径。业务专属与公司 SOP Skill 留在各自仓库，不收编进本仓。

## 触发一致性

- **仅手动触发（User-invoked）**：`SKILL.md` frontmatter 必须设置 `disable-model-invocation: true`，同时 `agents/openai.yaml` 必须设置 `policy.allow_implicit_invocation: false`。
- **模型可自动触发（Model-invoked）**：省略 `disable-model-invocation`，并在 `description` 写清触发分支；如存在 `agents/openai.yaml`，不得开启 `allow_implicit_invocation: false`。

## 变更与同步检查

增删改或重命名 `skills/` 下任意 Skill 后，必须按顺序执行：

1. 更新 `README.md` 对应 Skill 表格与分组（保持触发方式一致）。
2. 运行 `./scripts/link-skills.sh` 同步四端软链（`~/.agents/skills`、`~/.codex/skills`、`~/.claude/skills`、`~/.pi/agent/skills`）。
3. 运行 `./scripts/link-skills.sh --check` 确认零漂移、退出码为 `0`。
4. 涉及脚本改动时运行语法与基础检查（`bash -n`、`python3 -m py_compile`、`git diff --check`）。
