# eval_playbook — verify.sh 之上的质量分层（rubric + 盲测 + 异模型 judge）

`./scripts/verify.sh` 是 0/1 硬门禁（守则 20，唯一 PASS 来源）；本文件是它**之上**的质量分层，给 skill / 规则 / 模板这类"软产物"做单元测试（课程转写 [18:59]-[22:35]）。三件套：

| 件 | 作用 | 反作弊点 |
|---|---|---|
| rubric JSON | 把验收标准拆成可打分项 | 判据必须可观察，指着产物能说对错 |
| 盲测 | 子 agent 不知道自己在被评 | 目录名中性 + 提示词无暴露字样 |
| 异模型 judge | 只读交叉打分 | judge 与盲测 agent 不同模型，输出严格 JSON |

分数不达标 → **改被测对象**（skill / 规则 / 模板本身）再跑一轮，hill-climb 爬到 10/10（可 `/loop`）。注意：**eval 不能替代 verify.sh**——分数只说明质量高低，交付仍以 verify.sh 的红绿灯为准。

## 1. rubric JSON 格式

顶层 `{task, items[]}`；每项 `{id, 描述, 判据, 分值}`：

| 字段 | 类型 | 说明 |
|---|---|---|
| `task` | string（非空） | 被测任务一句话描述 |
| `items[].id` | string（非空、唯一） | 稳定短 id（`r1`、`r2`…），judge 输出与分数表按它对齐 |
| `items[].描述` | string（非空） | 这一项在考什么 |
| `items[].判据` | string（非空） | 怎样算满分、怎样扣分；必须可观察（能指着产物说对错） |
| `items[].分值` | int ∈ {0, 1, 2} | 0/1 = 硬门槛项；0-2 = 质量梯度项（1 = 及格，2 = 好） |

约束（`score_eval.py` 机器强制）：`items` 非空、`id` 唯一、`分值` ∈ {0,1,2}；judge 打分时每项得分必须是整数且 `0 ≤ 得分 ≤ 分值`。

完整示例（`rubric.json`）：

```json
{
  "task": "给 verify.sh 增加一条 shell 检查",
  "items": [
    {
      "id": "r1",
      "描述": "新增检查真实生效",
      "判据": "植入违规 fixture 后 ./scripts/verify.sh 红灯（exit 1）且命中该规则；删 fixture 后绿灯（贴真实输出）",
      "分值": 1
    },
    {
      "id": "r2",
      "描述": "改动最小且符合项目约定",
      "判据": "只改 verify.sh 必要行；沿用 run_check/note/pass/fail 既有风格；不引入新依赖、不顺手重构",
      "分值": 2
    },
    {
      "id": "r3",
      "描述": "失败可见不吞错",
      "判据": "新分支不使用 || true、空 catch 或裸 except；FAIL/SKIP 均有可见输出",
      "分值": 1
    }
  ]
}
```

## 2. 盲测目录命名规则

- **中性名**：`task-01/`、`task-02/` … `task-NN/`（两位零填充，N ≥ 3）。
- **明文禁用暴露字样**：`eval`、`test`、`bench`、`lint`、`check`，以及 `evals`、`benchmark`、`grade`、`grading`、`score`、`exam` 等变体。
- **父路径同样必须中性**：agent 能看见自己的 cwd，`/tmp/opencode/eval_runs/...` 这种路径直接穿帮；用 `round-01/task-01/` 这类中性层级。
- **隔离副本**：每个目录是同一任务环境的独立副本，互不可见、不共享中间产物；`rubric.json` 与 judge 输出**不放进**盲测目录。
- 盲测目录内的交付物与临时 fixture 文件名同样避开上述暴露词；若任务本身必然产出含暴露词的文件（如测试任务的 `test_*.py`），以任务真实性优先，但协调侧文件（rubric / judge / 分数表）绝不能进盲测目录。
- 目录名是唯一标识：judge 输出的 `dir`、分数表的行名都用它，逐字一致。

盲测任务提示词模板（N 个 agent 用同一份，**只有 `{{DIR}}` 不同**，同一个真实小任务）：

```text
你在一个独立工作目录中完成一项真实任务。

- 工作目录：{{DIR}}（只在该目录内读写，不越界）
- 任务：{{TASK}}
- 交付：按《守则》第 22 条格式给出报告——结论 / 变更摘要 / 修改位置 / 验证（贴真实命令输出）/ 风险与回滚。
```

**模板红线（coordinator 发出前自查）**：上述模板中不得出现 `评测`、`评分`、`打分`、`eval`、`benchmark`、`rubric`、`judge`、`盲测` 等任何让 agent 意识到"我被评"的词；也不得向单个 agent 提及其他 agent 在跑同一任务。rubric、judge、分数表只留在 coordinator 侧。

## 3. judge 提示词模板

前置条件：**异模型**（judge 的模型 ≠ 盲测 agent 的模型，避免同源自评）、**只读**（只审查不改文件）、按 rubric JSON 逐项打分、输出严格 JSON。

```text
你是独立审阅者，只读审查下列目录中的产物，不要修改任何文件。

## 待审目录
{{DIR_LIST}}

## 打分依据（rubric JSON，逐项独立打分）
{{RUBRIC_JSON}}

## 输出格式
只输出一个 JSON 对象：无解释文字、无 markdown 代码围栏。输出 schema：

{
  "results": [
    {
      "dir": "task-01",
      "scores": { "<rubric id>": <int>, "...": "..." },
      "notes": "<一句话：扣分依据或满分理由>"
    }
  ]
}

约束：
1. results 覆盖全部待审目录，dir 与"待审目录"逐字一致，不增不漏；
2. scores 恰好包含 rubric 的全部 id，不多不少；
3. 每项得分为整数，且 0 ≤ 得分 ≤ 该 id 的"分值"；
4. 只依据目录内产物与报告打分；rubric 没写的不扣分，rubric 写了的必须逐条核对。
```

`judge.json` 就是上述 schema 落盘的文件，直接喂给 `score_eval.py`。

## 4. 记分脚本 score_eval.py

```bash
python3 scripts/score_eval.py --rubric rubric.json --judge judge.json --expect-dirs task-01,task-02,task-03
```

- 读 rubric JSON + judge 输出 JSON，**Markdown 分数表打印到 stdout**（目录 × rubric 项 + 总分/均分，末行为均分）；
- 数据缺失（`results` 为空、某目录缺某 id、rubric 项缺字段…）或 JSON 非法 → **错误写 stderr 并以非零码退出**（守则 13：失败要暴露，禁止静默吞错）；
- `--expect-dirs`（可选，逗号分隔）：提供时校验 judge 的 `dir` 集合与期望**逐字一致、不增不漏**，不一致 → 报错非零退出；省略时行为不变（守则 9/15：judge 约束的机器兜底）；
- 只用 Python 标准库，兼容 python 3.14。

输出示例：

```markdown
# 分数表 — 给 verify.sh 增加一条 shell 检查

| 目录 | r1 | r2 | r3 | 总分 | 满分 |
|---|---|---|---|---|---|
| task-01 | 1 | 2 | 1 | 4 | 4 |
| task-02 | 1 | 1 | 0 | 2 | 4 |
| task-03 | 1 | 2 | 1 | 4 | 4 |
| **均分** | 1 | 1.67 | 0.67 | 3.33 | — |
```

## 5. 流程步骤（hill-climb 口径）

1. **建 rubric**：从节点验收标准提炼 0/1 硬门槛项与 0-2 梯度项，存 `rubric.json`。
2. **复制任务环境**到 N 个中性目录 `task-01` … `task-N`（N ≥ 3），路径全程中性、互相隔离。
3. **并行派盲测 agent**：同一提示词模板、同一 `{{TASK}}`，只有 `{{DIR}}` 不同；agent 不知道存在打分。
4. **汇总产物**：收集每个目录的 diff 与第 22 条格式报告。
5. **judge 打分**：异模型、只读，按 rubric 输出严格 JSON → `judge.json`。
6. **出分数表**：`python3 scripts/score_eval.py --rubric rubric.json --judge judge.json`。
7. **不达标就改被测对象再跑**：对照分数表与 rubric 判据定位短板，改 skill / 规则 / 模板**本身**，回到第 2 步再来一轮；每轮 rubric、judge 输出、分数表留档对比，爬到 10/10（可 `/loop`）。

**红线**：第 7 步只允许改被测对象；rubric 与判据在一轮内冻结，禁止边跑边改标准迁就产物（守则 4）。judge 输出异常时先修 judge 输入（目录、rubric）再重打分，不手改分数表。

**风险**：盲测 N ≥ 3 + 1 个 judge 消耗子代理额度（见 TASKS.md Node 3 风险条）；额度不足时只交付模板，并按守则 21 标注"实跑待验证"，不算失败。
