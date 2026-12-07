#!/usr/bin/env python3
"""Pull Toolkit sources (Skills + MCPs), then rebuild stable OpenCode runtime copies."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path


def main() -> int:
    skills_root = Path(__file__).resolve().parent.parent
    toolkit_root = skills_root.parent

    subprocess.run(["git", "-C", str(skills_root), "pull", "--ff-only"], check=True)
    subprocess.run(["git", "-C", str(toolkit_root / "MCPs"), "pull", "--ff-only"], check=True)
    subprocess.run(
        [sys.executable, str(skills_root / "scripts" / "install-opencode.py"), *sys.argv[1:]],
        check=True,
    )
    print("\nOpenCode runtime updated. Restart OpenCode (or reconnect MCPs) to reload MCP server code.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
