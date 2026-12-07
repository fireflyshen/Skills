#!/bin/sh
# Install the Toolkit's OpenCode skills/MCPs into stable runtime locations.
# Toolkit remains the source; ~/.config and ~/.local/share are the runtime.
set -eu

SKILLS_ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
TOOLKIT_ROOT=$(CDPATH= cd -- "$SKILLS_ROOT/.." && pwd)
XDG_CONFIG_HOME="${XDG_CONFIG_HOME:-$HOME/.config}"
XDG_DATA_HOME="${XDG_DATA_HOME:-$HOME/.local/share}"
SKILLS_DST="$XDG_CONFIG_HOME/opencode/skills"
MCP_DST="$XDG_DATA_HOME/opencode/mcps"

mkdir -p "$SKILLS_DST" "$MCP_DST" \
  "$XDG_CONFIG_HOME/opencode/agents" "$XDG_CONFIG_HOME/opencode/commands"

# Mirror skills minus git metadata.
rsync -a --delete --exclude '.git' "$SKILLS_ROOT/" "$SKILLS_DST/"

# OpenCode agent/command adapters are copies, not symlinks, so deleting the
# Toolkit checkout cannot break OpenCode startup.
rm -f "$XDG_CONFIG_HOME/opencode/agents/goal-architect.md" \
      "$XDG_CONFIG_HOME/opencode/agents/pim.md" \
      "$XDG_CONFIG_HOME/opencode/commands/goal.md" \
      "$XDG_CONFIG_HOME/opencode/commands/review-goal.md"
cp "$SKILLS_ROOT/goal-planning/adapters/opencode/agents/goal-architect.md" \
   "$XDG_CONFIG_HOME/opencode/agents/goal-architect.md"
cp "$SKILLS_ROOT/pim/adapters/opencode/agents/pim.md" \
   "$XDG_CONFIG_HOME/opencode/agents/pim.md"
cp "$SKILLS_ROOT/goal-planning/adapters/opencode/commands/goal.md" \
   "$XDG_CONFIG_HOME/opencode/commands/goal.md"
cp "$SKILLS_ROOT/goal-planning/adapters/opencode/commands/review-goal.md" \
   "$XDG_CONFIG_HOME/opencode/commands/review-goal.md"

# MCP source is copied to a runtime directory. Credentials stay in
# ~/.config/mcps/<name>/ and are never copied. New MCPs with a pyproject.toml
# are picked up automatically; add their server entry to opencode.json.
for src in "$TOOLKIT_ROOT"/MCPs/*/; do
  [ -f "$src/pyproject.toml" ] || continue
  name=$(basename "$src")
  mkdir -p "$MCP_DST/$name"
  rsync -a --delete --exclude '.venv' --exclude '__pycache__' --exclude '.git' \
    "$src" "$MCP_DST/$name/"
  if command -v uv >/dev/null 2>&1; then
    uv sync --project "$MCP_DST/$name" --frozen
  fi
done

printf 'OpenCode runtime updated:\n  skills: %s\n  mcps:   %s\n' "$SKILLS_DST" "$MCP_DST"
