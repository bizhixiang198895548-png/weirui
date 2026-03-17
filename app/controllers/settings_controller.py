from __future__ import annotations

from app.i18n import normalize_language
from app.qt_i18n import apply_qt_translations
from app.services.settings_service import load_settings, save_settings


class SettingsController:
    """Coordinates settings persistence and language changes."""

    def __init__(self, window) -> None:
        self.window = window

    def save(self) -> None:
        save_settings(self.window.settings, self.window.settings_path)

    def set_language(self, language: str) -> str:
        normalized = normalize_language(language)
        if normalized == self.window.settings.language:
            return normalized
        self.window.settings.language = normalized
        self.window.i18n.set_language(normalized)
        app = self.window._app_instance()
        if app is not None:
            apply_qt_translations(app, normalized, project_root=self.window.cfg.project_root)
        self.save()
        return normalized


__all__ = ["SettingsController", "load_settings"]
