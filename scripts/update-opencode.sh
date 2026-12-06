#!/bin/sh
# Pull Toolkit sources, then rebuild the stable OpenCode runtime copies.
# Use this from a clean checkout; local uncommitted changes are not overwritten.
set -eu

SKILLS_ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
TOOLKIT_ROOT=$(CDPATH= cd -- "$SKILLS_ROOT/.." && pwd)

git -C "$SKILLS_ROOT" pull --ff-only
git -C "$TOOLKIT_ROOT/MCPs" pull --ff-only
"$SKILLS_ROOT/scripts/install-opencode.sh"

printf '\nOpenCode runtime updated. Restart OpenCode (or reconnect MCPs) to reload MCP server code.\n'
