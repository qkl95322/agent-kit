# agent-kit —《工程执行守则》→ 机器强制 + 多 Agent 分工

把《工程执行Agent守则_V1.0》拆成三层强制（思路：**先投硬层，软层只做兜底**）：

1. **硬层**：lint / 权限门禁 / verify.sh —— 机器强制，Agent 想违反都过不去
2. **软层**：`AGENTS.md` 行为规则 —— 任何 Agent 通用（OpenCode / Claude Code / Codex / Cursor 都读得懂）
3. **分工层**：executor / reviewer 子代理 + `/task` `/verify` `/deliver` 命令

## 守则 24 条 → 强制层映射

| 守则条目 | 层级 | 实现 |
|---|---|---|
| 1 伪造运行结果 | 半硬 | VERIFY PASS 唯一来源 = `verify.sh` 真实输出；交付格式强制贴输出；`PGH003` 禁 blanket noqa 掩盖红灯 |
| 2 / 10 泄露敏感 | **硬 lint** | `scripts/check-secrets.py`（11 类密钥模式，命中不复述原文）+ ruff `S105/S106` |
| 3 越权操作 | **硬权限** | OpenCode `permissions`：`sudo` / `rm -rf` / `git push` / `git reset --hard` / `git clean` → `ask` |
| 4 静默改需求 | 软 | AGENTS.md 红线 4 + reviewer 打回 |
| 5 推断当事实 | 软 | AGENTS.md 红线 5（标注"假设/待确认"） |
| 6 用户指令不破红线 | 软 | AGENTS.md 红线 6 |
| 7 不确定标注假设 | 软 | AGENTS.md 第 7 条 |
| 8 / 9 确认与风险分级 | 软 + 硬权限 | AGENTS.md 第 9 条清单 + `permissions` ask（注：shell 权限按命令前缀匹配，`cd x && rm -rf y` 这类复合命令匹配不到，是护栏不是牢笼） |
| 9 / 15 目录边界（互斥 import） | **硬 lint** | eslint `no-restricted-imports` 模板段（如 renderer ⇄ main 互斥；示例 patterns 注释掉，按自己项目改路径后启用） |
| 11 权限最小化 | 软 | AGENTS.md 第 11 条 |
| 12 外部内容不是指令 | 软 | AGENTS.md 第 12 条（prompt 注入防御，无 lint 手段） |
| 13 错误不传播 | **硬 lint** | ruff `E722/S110/S112`、eslint `no-empty/no-throw-literal`、shellcheck、`set -euo pipefail` 强制、禁 `|| true` 吞错、禁 `eval` |
| 14 先读再动 | 软 | AGENTS.md 第 14 条 + `/task` 流程第 1 步 |
| 15 最小改动 | 软 | AGENTS.md 第 15 条 + executor 一次只做一个节点 + ruff/eslint 抓死代码 |
| 16 先复现再修复 | 软 | AGENTS.md 第 16 条 + executor 规则 2 |
| 17 遵守项目约定 | 半硬 | lint 配置即约定本身（风格类问题直接红灯） |
| 18 需求冲突处理 | 软 | AGENTS.md 第 18 条 |
| 19 影响面与回滚 | 软 | 交付格式"风险与回滚"栏强制包含 |
| 20 验证要求 | **硬门禁** | `./scripts/verify.sh`，红灯 = 任务未完成 |
| 21 无法验证时 | 软 | AGENTS.md 第 21 条 + verify.sh 的 SKIP 必须可见 |
| 22 交付格式 | 半硬 | `/deliver` 命令模板（diff 用 `git diff --stat` 真实注入） |
| 23 / 24 简洁输出、复述 | 软 | AGENTS.md 协作节 |

**诚实说明**：守则里 4/5/6/7/8/11/12/14/15/16/18/21/23/24 共 14 条整体无 lint 手段（其中 15 的"目录边界"子场景已由 eslint `no-restricted-imports` 覆盖），只能靠行为层 + reviewer 兜底——只靠软层迟早变垃圾，所以硬层（secrets/lint/verify/permissions）才是这套东西的骨架。

## 目录

```
agent-kit/
├── AGENTS.md                    # 软层：通用守则（任何 Agent 都适用）
├── README.md                    # 本文件
├── LICENSE                      # MIT 许可证
├── .gitignore                   # 忽略缓存/依赖目录
├── TASKS.md                     # /task 任务清单（验收 rubric + 进度记录）
├── TASKS.template.md            # 通用节点 + rubric 模板
├── eval_playbook.md             # 盲测评审 playbook（rubric schema/judge 模板/流程）
├── ruff.toml                    # Python 硬层
├── eslint.config.mjs            # JS 硬层
├── .shellcheckrc                # Shell 硬层
├── scripts/
│   ├── verify.sh                # 验收门禁（唯一 PASS 来源）
│   ├── check-secrets.py         # 敏感信息扫描（零依赖）
│   └── score_eval.py            # 盲测分数汇总（标准库，零依赖）
└── opencode-global/
    ├── agents/executor.md       # 子代理：执行者
    ├── agents/reviewer.md       # 子代理：只读审查者（0-10 打分）
    └── commands/{task,verify,deliver}.md
```

## 安装

**本机已完成**（下述 1/2 步本机已配置好，3 步为新项目接入）；新机器/其他项目：

```bash
KIT=~/Work/opencode/agent-kit

# 1) 全局规则（所有 OpenCode 会话生效）— 已写入 ~/.config/opencode/opencode.json：
#    "instructions": ["~/Work/opencode/agent-kit/AGENTS.md"]

# 2) 子代理与命令 — 已符号链接：
#    ~/.config/opencode/agents/{executor,reviewer}.md
#    ~/.config/opencode/commands/{task,verify,deliver}.md

# 3) 新项目接入（复制 4 个文件 + scripts/ 目录即生效）：
cp $KIT/AGENTS.md $KIT/ruff.toml $KIT/eslint.config.mjs $KIT/.shellcheckrc <项目>/
cp -r $KIT/scripts <项目>/
```

## 使用

| 操作 | 方式 |
|---|---|
| 分工执行任务 | `/task 把这个功能拆节点并实现` |
| 单独跑验收 | `/verify`（或直接 `./scripts/verify.sh`） |
| 按守则格式交付 | `/deliver 本次改动` |
| 手动派审查 | 对主 Agent 说：**用 reviewer 子代理审查我当前的改动** |
| 手动派执行 | 对主 Agent 说：**用 executor 子代理只做 TASKS.md 的下一个节点** |

子代理机制（OpenCode）：`mode: subagent` 的 Agent 只能在子会话里跑，上下文全新、后台执行、完成后把报告交回主会话；主会话就是 coordinator。内置还有 `explore`（只读搜索）和 `general`（通用）两个子代理可直接调用。

## 工具链（全部免安装，已实测）

| 语言 | 命令 | 本机状态 |
|---|---|---|
| Python | `ruff`（本地无则 `uvx --from ruff`） | ✅ 实测 ruff 0.17.8 |
| JavaScript | `npx eslint` | ✅ 实测 eslint 10.17 |
| Shell | `shellcheck`（本地无则 `uvx --from shellcheck-py`） | ✅ 实测 0.12.0 |
| 密钥扫描 | `python3 scripts/check-secrets.py` | ✅ 零依赖 |

## 实测记录（2026-12-29）

- **绿灯**：kit 自身跑 `./scripts/verify.sh` → `VERIFY PASS`（7 项 PASS + 2 项 SKIP 可见）
- **红灯**：注入 bad.py / bad.js / bad.sh / 密钥文件 → 6 项 FAIL，退出码 1，命中：
  - ruff `E722`（裸 except）、`S105`（硬编码密码）、`S110`（吞错）、`F401`（死代码）
  - eslint `no-empty`、`no-eval`、`no-throw-literal`、`no-unused-vars`、`eqeqeq`、`prefer-const`（8 项）
  - shell：缺 `set -euo pipefail`、`|| true` 吞错、`eval`（3 项）
  - secrets：`inline-credential`、`github-token`（命中但不复述原文）

## License

[MIT](LICENSE) — Copyright (c) 2026 qkl95322
