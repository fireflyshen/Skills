#!/bin/sh
# POSIX wrapper forwarding to cross-platform update-opencode.py.
set -eu
SCRIPT_DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
exec python3 "$SCRIPT_DIR/update-opencode.py" "$@"
