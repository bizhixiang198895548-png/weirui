from __future__ import annotations

from pathlib import Path

from app.exceptions import ProjectError
from app.services.autosave_service import autosave_now
from app.services.recovery_service import latest_autosave, load_autosave, should_offer_recovery


class AutosaveController:
    """Owns autosave and recovery flows."""

    def __init__(self, window) -> None:
        self.window = window

    def autosave_tick(self) -> Path | None:
        if not self.window.settings.autosave or not self.window.canvas.is_dirty():
            return None
        hint = self.window.current_project_path.stem if self.window.current_project_path else 'untitled'
        path = autosave_now(self.window.project, self.window.autosave_dir, name_hint=hint)
        self.window.settings.last_autosave_path = str(path)
        self.window._save_settings()
        return path

    def latest_autosave(self):
        return latest_autosave(self.window.autosave_dir)

    def recover_latest(self):
        latest = self.latest_autosave()
        if latest is None:
            return None
        recovered = load_autosave(latest)
        self.window.project = recovered
        self.window.current_project_path = None
        self.window.settings.last_autosave_path = str(latest)
        self.window.canvas.set_project(self.window.project, reset_history=True)
        self.window.canvas.fit_to_view()
        self.window._update_title(True)
        return latest

    def should_offer_recovery(self) -> bool:
        latest = self.window.settings.last_autosave_path or self.latest_autosave()
        return should_offer_recovery(latest, self.window.settings.last_project_path or None)


__all__ = ["AutosaveController", "ProjectError"]
