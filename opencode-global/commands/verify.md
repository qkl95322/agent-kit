---
description: 运行硬验收并把真实输出贴进上下文（守则第 20 条）
---
运行硬验收并解读结果：

!`./scripts/verify.sh`

- 全部 PASS → 只有这份真实输出可以作为"已验证"的证据（守则第 1 条）。
- 有 FAIL → 下一轮只修验证错误，修完重跑，红灯期间禁止声称完成。
- 脚本不存在 → 按守则第 21 条说明，并建议从 `~/Work/opencode/agent-kit` 复制 `scripts/verify.sh`。
