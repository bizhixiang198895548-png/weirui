from __future__ import annotations
from typing import Optional, Union

from pathlib import Path

from app.models.project_model import ProjectData
from app.services.project_service import open_project


def list_autosave_files(autosave_dir: Union[str, Path]) -> list[Path]:
    base = Path(autosave_dir)
    if not base.exists():
        return []
    return sorted(
        [p for p in base.glob('*.json') if p.is_file()],
        key=lambda p: p.stat().st_mtime,
        reverse=True,
    )


def latest_autosave(autosave_dir: Union[str, Path]) -> Optional[Path]:
    files = list_autosave_files(autosave_dir)
    return files[0] if files else None


def load_autosave(path: Union[str, Path]) -> ProjectData:
    return open_project(path)


def should_offer_recovery(latest_autosave_path: Optional[Union[str, Path]], project_path: Optional[Union[str, Path]] = None) -> bool:
    if not latest_autosave_path:
        return False
    auto = Path(latest_autosave_path)
    if not auto.exists():
        return False
    if not project_path:
        return True
    proj = Path(project_path)
    if not proj.exists():
        return True
    try:
        return auto.stat().st_mtime >= proj.stat().st_mtime
    except OSError:
        return True
