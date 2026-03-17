from __future__ import annotations

from pathlib import Path


def project_root() -> Path:
    return Path(__file__).resolve().parents[2]


def ensure_runtime_dirs() -> None:
    root = project_root()
    for rel in ('log', 'out', 'projects', 'palettes'):
        (root / rel).mkdir(parents=True, exist_ok=True)
