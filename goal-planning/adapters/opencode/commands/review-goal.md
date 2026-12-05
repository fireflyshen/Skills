---
description: 每周目标复盘与动态调整
agent: goal-architect
---

加载 `goal-planning` skill，执行 Phase 4「每周复盘」。

先读计划文件、`/Users/enmu/Nexus/PIM/AGENTS.md` 和 `.pim/AGENT.md`，再运行：

```sh
./.pim/scripts/pim sync
./.pim/scripts/pim today --json
./.pim/scripts/pim upcoming --days 7 --json
./.pim/scripts/pim projects --json
./.pim/scripts/pim time --days 7 --json
```

按 `references/review-rules.md`
输出：事实、卡点、决策（继续/缩范围/改路径/暂停）、下周最多 3 个结果。不要用加任务掩盖落后。

用户补充：$ARGUMENTS
