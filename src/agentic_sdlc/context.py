"""Portable workspace context resolution."""
from __future__ import annotations

import os
import subprocess
from pathlib import Path


def resolve_workspace(configured: str | None = None, *, cwd: Path | None = None) -> Path:
    """Resolve by environment, Git root, then config-relative fallback."""
    base = (cwd or Path.cwd()).resolve()
    env_value = os.getenv("ASDLC_WORKSPACE")
    if env_value:
        return Path(env_value).expanduser().resolve()
    try:
        result = subprocess.run(["git", "rev-parse", "--show-toplevel"], cwd=base, check=True, capture_output=True, text=True, timeout=5)
        return Path(result.stdout.strip()).resolve()
    except (OSError, subprocess.SubprocessError):
        pass
    candidate = Path(configured or ".")
    return (candidate if candidate.is_absolute() else base / candidate).resolve()


def resolve_path(value: str, *, workspace: Path) -> Path:
    candidate = Path(value).expanduser()
    return candidate.resolve() if candidate.is_absolute() else (workspace / candidate).resolve()
