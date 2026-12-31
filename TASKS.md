# TASKS.md — agent-kit 剩余任务（2026-12-31 交接，原计划"④ 明天再做"）

> 由 coordinator 拆解，供明天 `/task` 流程执行。**顺序不可反**：先有验收闭环（已完成），再1→2→3。
> 每节点：executor 实现 → verify.sh → reviewer 按 rubric 打分（<8 打回）。
> 估时合计 ≈55-75 分钟，超出 30 分钟阈值，故 2026-12-30 晚不执行，仅留档。

## Node 1：import 边界 lint 规则（估 15 分钟，独立可先行）

**背景**：eslint.config.mjs 目前无任何 import 限制规则；"Dune 经验"（视频 [42:32]）：
依赖图检查是硬 enforcement 第 2 层。本 kit 是模板集，交付物 = 规则模板段。

**验收 rubric**：
- [x] `eslint.config.mjs` 新增 `no-restricted-imports` 模板段，带注释示例
      （按目录 patterns 互斥，如 renderer 禁 import main、反之亦然），可被使用者按项目改
- [x] 临时 fixture 违规文件 `npx --yes eslint <fixture>` 真实红灯（贴输出），删 fixture
- [x] `README.md` 硬强制层表格 + `AGENTS.md` 硬约束索引各加一行，注明"守则 9/15 边界"
- [x] `./scripts/verify.sh` 全绿（贴真实输出）

## Node 2：subagent 三方分工收尾（估 10 分钟模板 + 10~15 分钟首跑）

**现状（已完成，勿重做）**：`opencode-global/commands/task.md`（全流程+门禁）、
`agents/executor.md`、`agents/reviewer.md`（只读权限）、`commands/deliver.md`、`commands/verify.md`、
AGENTS.md §六。**本文件即 TASKS.md 首例。**

**验收 rubric**：
- [x] 从本文件提炼可复用的 `commands/task.md` 模板段或 `TASKS.template.md`（节点+rubric 格式）
- [x] （可选，依赖子代理额度）用 `/task` 对 Node 1 或本模板跑一次全流程首跑，
      reviewer 打分记录留档；额度不足则标注"首跑待验证"（守则 21），不算失败

## Node 3：eval 盲测（估 30 分钟模板 + 15~20 分钟实跑，依赖 Node 2）

**背景**：视频 [18:59]-[22:35] 三件套：rubric + 盲测目录（名字中性，不让子 agent 知道被评）
+ 异模型 judge + `/loop` 爬到 10/10。

**验收 rubric**：
- [x] `eval_playbook.md`：rubric JSON 格式、盲测目录命名规则（禁 eval/test/bench 字样）、
      judge 提示词模板、`score_eval.py` 记分脚本（读 judge 输出 → 分数表）
- [x] 用一个真实小任务（如"给 verify.sh 加一条检查"）小样本实跑：≥3 个盲测子 agent +
      1 个异模型 judge，产出分数表留档
- [x] `./scripts/verify.sh` 全绿
- [x] 风险：子代理免费额度（2026-12-30 曾耗尽导致转写校准改人工）；额度不足时
      只交付模板并标注"实跑待验证"（2026-12-31 实跑额度充足，未触发）

## 依赖与顺序

Node 1 独立 → Node 2 模板（本文件已就位）→ Node 3 依赖 Node 2 的分工跑盲测。
**禁止**跳过 Node 1 的 fixture 红灯实测直接宣称完成（守则 1）。

## 相关文件位置（全部持久，无 /tmp 依赖）

- 本 kit：`~/Work/opencode/agent-kit/`（git 外，回滚=删改过的文件）
- 视频交付物：`~/Videos/<课程>_转写校准版.md`、
  `~/Videos/<课程>_实践指南_中英双语.md`、`~/Videos/<课程>_中间产物_backup.tar.gz`（93MB，du -h 实测；完整性已验）
- 新 skill：`~/.agents/skills/video-transcribe/`（已注册）
- `/tmp/opencode/<临时目录名>/` 可任意清理：全部有效产物已在 tar 与交付目录

## 进度记录

**首跑留档（2026-12-31，`/task` 流程 Node 1 实测）**：

- **流程**：coordinator 拆解 → executor 实现（3 文件改动）→ reviewer 独立打分
  **8.5/10**（无 blocker/major，3 条 minor 留档）→ 验收通过。
- **门禁**：executor 与 reviewer 各自独立运行 `./scripts/verify.sh`，均 `VERIFY PASS`
  （7 PASS + 2 SKIP）。
- **红灯实测**：临时 fixture `no-restricted-imports` 真实报错 exit=1，
  fixture 已删、配置已还原（reviewer glob+grep 核实 0 残留）。

**Node 2 进度（2026-12-31 验收）**：`TASKS.template.md` 已提炼（通用节点+rubric 模板），
首跑由本记录覆盖；reviewer 打分 **9/10**（无 blocker，2 处模板括号 minor + 日期张力留档，
日期经 coordinator 确认为原文未被改动）。

**Node 3 进度（2026-12-31 验收）**：

- **模板**：`eval_playbook.md`（rubric schema/盲测命名规则/judge 模板/7 步流程）+
  `scripts/score_eval.py`（标准库，非法输入全部非零退出，自测 5 用例留证）；
  reviewer 打分 **8.5/10**（3 条 minor 留档：UnicodeDecodeError 呈现、目录集合无机器兜底、
  文件名维度口径）。
- **盲测实跑（round-01，真实执行）**：任务="给 verify.sh 增加一条 shell 检查（TODO/FIXME/XXX）"；
  3 个盲测 agent（`general`，同一提示词，`/tmp/opencode/w1..w3/task-0X` 独立隔离副本，
  中性父路径、互不可见、无 rubric 泄露文件）→ 异模型 judge（`opencode/deepseek-v4.1-flash-free`，
  与盲测 agent 的 mimo 异源）只读打分 → `score_eval.py` 出分。
- **分数表（首轮即满分）**：task-01/02/03 均 4/4（r1=1, r2=2, r3=1），**均分 4/4 = 10/10**；
  judge 输出纯 JSON 一次通过；coordinator 抽查三目录 verify.sh 均真实含新检查块、
  无 fixture 残留（防虚报）。
- **已知偏差（如实记录）**：① 副本净化——移除了含本任务 rubric 示例与暴露词的协调侧文件
  （`eval_playbook.md`、`TASKS*.md`、`score_eval.py`），属 playbook §2"rubric 只留
  coordinator 侧"原则的延伸；② 盲测 agent 的 harness 上下文可能加载 kit 的 AGENTS.md
  （§六含 rubric 字样，harness 特性、三者相同不影响公平性；具体评分标准未泄露）；
  ③ 任务较简单导致满分，区分度需靠后续更难任务验证；风险条未触发（额度充足）。
- **产物位置（/tmp，可清理）**：rubric/judge/分数表在 `/tmp/opencode/round-01/`，
  三目录与报告在 `/tmp/opencode/w1..w3/`；分数表已复制于本记录，清理无损。

**O3 打回修复留档（2026-12-31）**：按 reviewer findings（6/10）修复 5 项——`.git`
旧对象清理（`reflog expire` + `gc --prune=now`，commit author 已为 GitHub noreply）、
tar 大小统一 93MB（du -h 实测）、README"4 个文件 + scripts/ 目录"口径、Node 3 风险条
勾选与留档一致、README 两处失效视频引用改直接陈述。**O3 打回后复扫**：邮箱模式
（工作区 `grep -rniE …@(com|net|org)`）两仓库均 **0 命中**，`.git` 内部真实邮箱模式
`grep -ra` 两仓库均 **0 命中**，`git log --format='%ae' | sort -u`
仅 GitHub noreply 一个值（真实邮箱 0 残留）；课程名、家目录路径两类敏感词终扫均 **0 命中**
（本行刻意不写字面模式，避免自指命中）。

**O3 第二轮打回修复留档（2026-12-31）**：4 项修复——①本仓库历史重建为单 commit
（orphan + reflog 过期 + gc，销毁可达历史中含扫描结果字面量的旧 blob）；②skill 仓库
4 个脚本 git 执行位改 100755（工作区同步 chmod）；③OCR 裁剪带文案改为如实描述
（默认画面 76% 高度处起、带高 8%，只改文案不改脚本）；④O1 验收记录命令由 `bash`
更正为 `python3`（原 rubric 笔误）。**脱敏扫描口径升级**：由"工作区文件"升级为
"工作区 + 全 git 对象"——用 `git cat-file --batch-all-objects` 取全部 blob 逐个过
邮箱域/家目录路径/会话 ID/课程名/密钥五类模式；本轮全对象复验：blob 共 18 个，
前四类 **0 命中**，密钥模式 1 命中经核实为扫描器自身正则定义（误报，非泄露）；
author/committer 仅 GitHub noreply 一个值，dangling 0，单 commit。留档措辞不含
任何敏感字面量（上轮自指教训）。

---

## 开源发布（2026-12-31 新任务，用户已拍板 4 项决策）

**已确认决策**：① 两个独立仓库（`agent-kit` + `video-transcribe`）；
② 逐字转写校准版**不发布**；③ 实践指南**不发布**；④ MIT 许可证。
**发布闸门**：O5（真实 push 到 GitHub）必须等用户对 O4 展示的发布计划**明确确认**后执行
（守则 9：外部写操作）。顺序 O1 → O2 → O3 → O4 →（用户确认）→ O5，不可跳。

### Node O1：两仓库打包（估 20 分钟）

- [x] `agent-kit` 原地 `git init` + MIT `LICENSE` + `.gitignore`（node_modules、
      .ruff_cache、__pycache__ 等）+ 首次 commit；回滚 = 删 `.git/`
- [x] `README.md` 打磨至与实际文件一致：目录树补全（TASKS*.md、eval_playbook.md、
      scripts/score_eval.py 等实际存在文件）；修正"见文末已安装"悬空引用；
      新增 License 章节；安装段保留通用可复制写法
- [x] skill 打包为独立仓库目录 `~/Work/opencode/video-transcribe/`（从
      `~/.agents/skills/video-transcribe/` 复制，**不改动原 skill**）+ MIT LICENSE +
      顶层 `README.md`（用途、安装路径、脚本用法、依赖）+ 首次 commit
- [x] 两仓库本地验证真实通过：agent-kit `./scripts/verify.sh` → `VERIFY PASS`；
      skill `bash -n` 全部脚本 + `shellcheck` 全绿 + `python3 -m py_compile` +
      `python3 scripts/build_doc.py --help` 真实输出（贴输出；原 rubric 误写为
      `bash` 执行，bash 跑 Python 必然失败，实际已用 python3 执行）

### Node O2：脱敏门禁（估 10 分钟）

- [x] 两仓库全量扫描并留档结果：`check-secrets.py`（agent-kit 自带）零命中；
      `grep` 家目录路径与本机用户名（用占位模式如 /home/<user>/ 扫描）、`ses_`
      会话 ID、密钥模式 → 0 泄露
- [x] 物料边界核验：`git ls-files` + `du` 证明无转写/指南/视频/截图/93MB tar 混入
- [x] 裁定并留档：TASKS.md 实战记录中的 `/tmp/opencode` 路径、模型 ID、额度字样
      （预期保留——无个人可识别信息；若改写需说明）
- [x] 复跑 `./scripts/verify.sh` → `VERIFY PASS`（贴输出）

### Node O3：reviewer 审查（估 15 分钟）

- [x] 只读审查两仓库，rubric 0-10：①敏感信息 0 泄露；②克隆即用（结构/LICENSE/
      安装文档准确）；③内容与实际文件一致无失效引用；④验证命令真实绿；
      ⑤无版权物料混入。**<8 或有 blocker → 打回 O1/O2，只修 findings 不扩范围**
      （三轮实跑：6/10 打回 → 7.8/10 打回 → **9.8/10 通过**；首轮 blocker=审查通道
      权限、二轮 blocker=历史 blob 敏感字面量，均修复后全对象复验 0 泄漏）

### Node O4：发布计划展示（估 5 分钟，**门禁：之后停下等用户确认**）

- [x] 产出发布计划：两仓名（`agent-kit`、`video-transcribe`，占用则加前缀）、
      `gh repo create` 完整命令、README 首屏渲染预检结论
- [x] **停下**：展示计划 + 两仓库最终文件清单 + 脱敏扫描结果，等用户明确确认

### Node O5：真实发布（估 5 分钟，**仅在用户确认 O4 后执行**）

- [x] `gh repo create <name> --public --source=. --push` ×2（外部写操作，已获条件授权）
- [x] 发布后核验：`gh repo view` 可访问、clone URL 正确、README 首屏正常（贴真实输出）

**发布留档（2026-12-31，用户确认"两仓都发布"后执行）**：
- https://github.com/qkl95322/agent-kit （PUBLIC，master，18 文件，发布时 HEAD `a94cc98`）
- https://github.com/qkl95322/video-transcribe （PUBLIC，master，9 文件，发布时 HEAD `ef8bf28`）
- 核验：两仓远端 HEAD 与本地一致、README 经 API 可访问、文件数与本地 `git ls-files` 一致
- 脱敏终态：三轮审查 9.8/10 通过；工作区 + 全 git 对象 0 泄漏；commit 元数据仅 noreply
- 未发布（按用户决策）：逐字转写校准版、实践指南、中间产物 tar、源视频（仅留本地）
