# zen-skills

个人沉淀的 AI Agent 技能仓库，聚焦软件设计品味、第一性原理学习、边界抽象与中文技术文档精简。

## 收录技能

| 技能 | 用途 | 触发方式 |
|---|---|---|
| `software-taste` | 苏格拉底式软件品味工作坊：围绕表结构、状态所有权、生命周期、抽象深度与 Agent DSL 展开设计推演和取舍审查 | 自动匹配或显式点名 |
| `software-taste-coach` | 基于当前代码库的多轮设计品味教学与重构引导 | 自动匹配或显式点名 |
| `zen-mylearn` | 第一性原理学习技能：通过物理载体锚定、替代质疑、白纸再发明与生产故障压测吃透陌生系统或协议 | 仅显式点名 `$zen-mylearn` |
| `abstract-like-zen` | 从第一性原理收敛系统或模块的最小边界契约、职责所有权与生产不变量 | 自动匹配或显式点名 |
| `trim-cn-tech-doc` | 分段精简中文技术文档，删除 AI 腔与空泛修辞，保留事实、代码块与结构 | 自动匹配或显式点名 |

## 本地安装与多端共享

仓库采用软链接方式将 `skills/` 挂载到本机的 `~/.agents/skills` 与 `~/.codex/skills`，确保 Codex、Antigravity 等工具共用同一份受 Git 跟踪的技能源码：

```bash
chmod +x ./install.sh
./install.sh                  # 同时链接到 ~/.agents/skills 与 ~/.codex/skills
./install.sh --target agents  # 仅链接到 ~/.agents/skills
./install.sh --target codex   # 仅链接到 ~/.codex/skills
```

若目标路径下已存在非软链接的旧目录，`install.sh` 会先备份为 `<name>.bak.<timestamp>` 再创建软链接。

## 日常更新流程

直接修改本仓库 `skills/` 下的文件（或通过本机软链接目录原地修改），验证通过后提交并推送：

```bash
git status
git add -A
git commit -m "feat: refine skill guidance"
git push
```
