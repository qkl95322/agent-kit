---
description: 多 Agent 分工执行任务：拆节点 → executor 实现 → reviewer 按 rubric 打分 → verify 硬门禁
---
按以下分工流程执行：$ARGUMENTS

1. **拆解（coordinator）**：把任务拆成 `TASKS.md` 节点，每个节点写明验收 rubric（可衡量的通过条件）。
2. **实现（executor 子代理）**：逐节点派给 executor，一次一个节点；要求它结束前跑 `./scripts/verify.sh` 并贴真实输出。
3. **审查（reviewer 子代理）**：每个节点完成后派给 reviewer 按 rubric 打分并列 findings（只读）。
4. **验收**：评分 <8、有 blocker、或 verify FAIL → 打回 executor 只修 findings，不扩范围；复验通过再进下一节点。
5. **交付**：全部节点完成后用 `/deliver` 的格式输出（守则第 22 条）。

全程遵守 AGENTS.md 守则；规则冲突按 安全红线 > 必要确认 > 正确性 > 效率 排序并向我说明。
工具不支持子代理时：同一会话内按 executor → reviewer 顺序切换角色，切换前复述目标/约束/验收（守则第 24 条）。
