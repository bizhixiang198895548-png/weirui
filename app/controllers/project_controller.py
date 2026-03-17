from __future__ import annotations

from pathlib import Path
from typing import Optional

from app.exceptions import ProjectError, ValidationError
from app.services.project_service import new_project, open_project, save_project, save_project_as


class ProjectController:
    """Coordinates project lifecycle flows for the main window."""

    def __init__(self, window) -> None:
        self.window = window

    def create_new_project(self, quadrant_size: int, *, cell_px: int = 20, origin_mode: str = 'center') -> None:
        self.window.project = new_project(quadrant_size=quadrant_size, cell_px=cell_px, origin_mode=origin_mode)
        self.window.current_project_path = None
        self.window.canvas.set_project(self.window.project, reset_history=True)
        self.window.canvas.fit_to_view()
        self.window._update_title(False)

    def open_project(self, path: str | Path) -> Path:
        project = open_project(path)
        target = Path(path)
        self.window.project = project
        self.window.current_project_path = target
        self.window.settings.last_project_path = str(target)
        self.window.canvas.set_project(project, reset_history=True)
        self.window.canvas.fit_to_view()
        self.window._push_recent_project(target)
        self.window._update_title(False)
        return target

    def save_project(self) -> Optional[Path]:
        target = self.window.current_project_path
        if target is None:
            return None
        save_project(self.window.project, target)
        self.window.current_project_path = target
        self.window.settings.last_project_path = str(target)
        self.window.settings.last_autosave_path = ''
        self.window._push_recent_project(target)
        self.window._update_title(False)
        return target

    def save_project_as(self, path: str | Path) -> Path:
        target = save_project_as(self.window.project, path)
        self.window.current_project_path = target
        self.window.settings.last_project_path = str(target)
        self.window.settings.last_autosave_path = ''
        self.window._push_recent_project(target)
        self.window._update_title(False)
        return target


__all__ = ["ProjectController", "ProjectError", "ValidationError"]
