---
description: 每周目标复盘与动态调整
agent: goal-architect
---

加载 `goal-planning` skill，执行 Phase 4「每周复盘」。

先解析 `PIM_ROOT`（优先 `$PIM_ROOT`，否则 `$HOME/Nexus/PIM`），并读计划文件。
PIM 存在时读 `$PIM_ROOT/AGENTS.md`、`tasks/tasks.org`、`tasks/inbox.org` 与本周 `journal/` 日记。
PIM 不存在时直接用计划文件复盘，并注明数据不完整。

按 `references/review-rules.md`
输出：事实、卡点、决策（继续/缩范围/改路径/暂停）、下周最多 3 个结果。不要用加任务掩盖落后。

用户补充：$ARGUMENTS
