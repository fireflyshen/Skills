---
description: 启动或继续一个长周期目标规划
agent: goal-architect
---

加载 `goal-planning` skill。

先解析 `PIM_ROOT`（优先 `$PIM_ROOT`，否则 `$HOME/Nexus/PIM`）。
存在则读 `$PIM_ROOT/AGENTS.md` 和 `$PIM_ROOT/.pim/AGENT.md`；
不存在则进入 standalone 模式，不报错，计划写到
`~/.local/share/goal-planning/plans/`。

如果还没有计划文件，从 Phase
0「迷茫盘点」开始；不要要求用户一次给出完整目标。一次只问一个问题；如果用户说“不知道”，给 2–3 个具体选项或一个 30 分钟内能完成的小实验。

用户输入：$ARGUMENTS
