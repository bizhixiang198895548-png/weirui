from __future__ import annotations
from typing import Union

from pathlib import Path

from app.models.project_model import ProjectData
from app.services.project_service import save_project
from app.utils.time_utils import now_str


def autosave_now(project: ProjectData, autosave_dir: Union[str, Path], *, name_hint: str = "untitled") -> Path:
    base = Path(autosave_dir)
    base.mkdir(parents=True, exist_ok=True)
    safe_name = "".join(ch if ch.isalnum() or ch in ('-', '_') else '_' for ch in str(name_hint)).strip('_') or 'untitled'
    path = base / f"{safe_name}_autosave_{now_str()}.json"
    return save_project(project, path)
