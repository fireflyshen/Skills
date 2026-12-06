---
description: 每周目标复盘与动态调整
agent: goal-architect
---

加载 `goal-planning` skill，执行 Phase 4「每周复盘」。

先解析 `PIM_ROOT`（优先 `$PIM_ROOT`，否则 `$HOME/Nexus/PIM`），并读计划文件。
PIM 存在时读 `$PIM_ROOT/AGENTS.md` 和 `.pim/AGENT.md`，再运行：

```sh
cd "$PIM_ROOT"
./.pim/scripts/pim sync
./.pim/scripts/pim today --json
./.pim/scripts/pim upcoming --days 7 --json
./.pim/scripts/pim projects --json
./.pim/scripts/pim time --days 7 --json
```

PIM 不存在时跳过这些命令，直接用计划文件复盘，并注明数据不完整。

按 `references/review-rules.md`
输出：事实、卡点、决策（继续/缩范围/改路径/暂停）、下周最多 3 个结果。不要用加任务掩盖落后。

用户补充：$ARGUMENTS
