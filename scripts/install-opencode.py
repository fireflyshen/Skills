#!/usr/bin/env python3
"""Cross-platform OpenCode Skills & MCP installer (macOS / Linux / Windows).

Toolkit remains the source checkout; files are copied (never symlinked) into
stable per-OS runtime directories so deleting Toolkit never breaks OpenCode,
Emacs, Neovim, or Vim.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

SKIP_NAMES = {".git", "__pycache__", ".DS_Store"}


def _config_root() -> Path:
    if env := os.environ.get("XDG_CONFIG_HOME"):
        return Path(env).expanduser()
    if sys.platform == "win32":
        base = os.environ.get("APPDATA") or str(Path.home() / "AppData" / "Roaming")
        return Path(base)
    return Path.home() / ".config"


def _data_root() -> Path:
    if env := os.environ.get("XDG_DATA_HOME"):
        return Path(env).expanduser()
    if sys.platform == "win32":
        base = os.environ.get("LOCALAPPDATA") or str(Path.home() / "AppData" / "Local")
        return Path(base)
    return Path.home() / ".local" / "share"


def _sync_tree(src: Path, dst: Path, *, preserve_names: set[str] | None = None) -> None:
    """Mirror src directory into dst with real file copies, preserving selected entries."""
    preserve = set(preserve_names or ())
    dst.mkdir(parents=True, exist_ok=True)

    wanted: set[str] = set()
    for item in src.iterdir():
        if item.name in SKIP_NAMES or item.name in preserve:
            continue
        wanted.add(item.name)
        target = dst / item.name
        if item.is_dir():
            if target.is_file() or target.is_symlink():
                target.unlink()
            _sync_tree(item, target)
        else:
            if target.is_dir() and not target.is_symlink():
                shutil.rmtree(target)
            elif target.is_symlink():
                target.unlink()
            shutil.copy2(item, target)

    for existing in list(dst.iterdir()):
        if existing.name in wanted or existing.name in preserve:
            continue
        if existing.is_dir() and not existing.is_symlink():
            shutil.rmtree(existing)
        else:
            existing.unlink()


def _copy_file(src: Path, dst: Path) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    if dst.exists() or dst.is_symlink():
        dst.unlink()
    shutil.copy2(src, dst)


def _find_mcp_entry(mcp_dir: Path) -> Path | None:
    preferred = [mcp_dir / f"{mcp_dir.name}_mcp.py", mcp_dir / "server.py"]
    for p in preferred:
        if p.is_file():
            return p
    for p in sorted(mcp_dir.glob("*_mcp.py")):
        return p
    return None


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Install Toolkit Skills & MCPs into decoupled runtime directories."
    )
    parser.add_argument(
        "--skip-sync",
        action="store_true",
        help="Copy files without running `uv sync`.",
    )
    parser.add_argument(
        "--print-config",
        action="store_true",
        help="Print a ready-to-use opencode.json mcp.servers snippet for this OS.",
    )
    args = parser.parse_args()

    skills_root = Path(__file__).resolve().parent.parent
    toolkit_root = skills_root.parent

    opencode_cfg = _config_root() / "opencode"
    skills_dst = opencode_cfg / "skills"
    agents_dst = opencode_cfg / "agents"
    commands_dst = opencode_cfg / "commands"
    mcp_dst = _data_root() / "opencode" / "mcps"

    for d in (skills_dst, agents_dst, commands_dst, mcp_dst):
        d.mkdir(parents=True, exist_ok=True)

    # 1. Mirror skills as real copies (zero symlinks).
    _sync_tree(skills_root, skills_dst)

    # 2. Install OpenCode agent & command adapters as real copies.
    adapters = [
        (
            skills_root / "goal-planning" / "adapters" / "opencode" / "agents" / "goal-architect.md",
            agents_dst / "goal-architect.md",
        ),
        (
            skills_root / "pim" / "adapters" / "opencode" / "agents" / "pim.md",
            agents_dst / "pim.md",
        ),
        (
            skills_root / "goal-planning" / "adapters" / "opencode" / "commands" / "goal.md",
            commands_dst / "goal.md",
        ),
        (
            skills_root / "goal-planning" / "adapters" / "opencode" / "commands" / "review-goal.md",
            commands_dst / "review-goal.md",
        ),
    ]
    for src_file, dst_file in adapters:
        if src_file.is_file():
            _copy_file(src_file, dst_file)

    # 3. Copy every MCP with pyproject.toml and sync its isolated runtime .venv.
    uv_bin = shutil.which("uv")
    mcps_src_root = toolkit_root / "MCPs"
    installed_mcps: dict[str, Path] = {}
    if mcps_src_root.is_dir():
        for src in sorted(mcps_src_root.iterdir()):
            if not src.is_dir() or not (src / "pyproject.toml").is_file():
                continue
            target = mcp_dst / src.name
            _sync_tree(src, target, preserve_names={".venv"})
            installed_mcps[src.name] = target
            if not args.skip_sync and uv_bin:
                cmd = [uv_bin, "sync", "--project", str(target)]
                if (target / "uv.lock").is_file():
                    cmd.append("--frozen")
                subprocess.run(cmd, check=True)

    print("OpenCode runtime updated:")
    print(f"  skills: {skills_dst}")
    print(f"  agents: {agents_dst}")
    print(f"  mcps:   {mcp_dst}")

    if args.print_config:
        servers: dict[str, dict[str, object]] = {}
        for name, target in installed_mcps.items():
            entry = _find_mcp_entry(target)
            if not entry:
                continue
            servers[name] = {
                "type": "local",
                "command": ["uv", "run", "--project", str(target), "python", str(entry)],
                "cwd": str(target),
                "timeout": {"startup": 120000, "catalog": 60000, "execution": 600000},
            }
        print("\nopencode.json snippet:")
        print(json.dumps({"mcp": {"servers": servers}}, indent=2, ensure_ascii=False))

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
