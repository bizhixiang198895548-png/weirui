from __future__ import annotations

from pathlib import Path
from typing import Optional

from PySide6.QtCore import QTimer
from PySide6.QtGui import QColor, QCloseEvent
from PySide6.QtWidgets import QApplication, QDialog, QMainWindow, QMessageBox, QStatusBar

from app.config import AppConfig
from app.controllers import AutosaveController, CanvasController, FileController, ProjectController, SettingsController
from app.exceptions import AppError
from app.i18n import I18n
from app.services.settings_service import load_settings
from app.ui.canvas.canvas_widget import PixelCanvasWidget
from . import actions, handlers, menus, sidebar, status, sync


class MainWindow(QMainWindow):
    def __init__(self, cfg: AppConfig, parent=None) -> None:
        super().__init__(parent)
        self.cfg = cfg
        self.settings_path = self.cfg.project_root / '.weirui_settings.json'
        self.autosave_dir = self.cfg.project_root / 'autosaves'
        self.settings = load_settings(self.settings_path)
        self.i18n = I18n(self.settings.language)
        self.current_project_path = None  # type: Optional[Path]
        self._recent_empty_action = None
        self._tool_values = ['brush', 'eraser']
        self._shape_values = ['point', 'circle', 'square']
        self._quadrant_mode_values = ['center', 'first_quadrant']
        self._language_labels = {'en': self.tr('lang.english'), 'zh_CN': self.tr('lang.chinese')}

        self.setWindowTitle(cfg.window.title)
        self.resize(cfg.window.width, cfg.window.height)

        from app.services.project_service import new_project
        self.project = new_project(quadrant_size=64, cell_px=20, origin_mode='center')
        self.canvas = PixelCanvasWidget(self.project)
        self.setCentralWidget(self.canvas)
        self.canvas.statusMessage.connect(self._set_status)
        self.canvas.dirtyChanged.connect(self._on_dirty_changed)

        self._status = QStatusBar(self)
        self.setStatusBar(self._status)

        self.settings_controller = SettingsController(self)
        self.project_controller = ProjectController(self)
        self.file_controller = FileController(self)
        self.autosave_controller = AutosaveController(self)
        self.canvas_controller = CanvasController(self)

        self._autosave_timer = QTimer(self)
        self._autosave_timer.timeout.connect(self._autosave_tick)

        actions.build_actions(self)
        menus.build_menus(self)
        menus.build_toolbar(self)
        sidebar.build_sidebar(self)
        self._sync_settings_to_ui()
        self._restart_autosave_timer()
        self.canvas.fit_to_view()
        self._sync_controls()
        self._retranslate_ui(show_status=False)
        QTimer.singleShot(0, self._maybe_offer_autosave_recovery)

    def tr(self, key: str, **kwargs) -> str:
        return self.i18n.text(key, **kwargs)

    def _app_instance(self):
        return handlers.app_instance(self)

    def _retranslate_ui(self, show_status: bool = True) -> None:
        sync.retranslate_ui(self, show_status=show_status)

    def _rebuild_tool_combo(self) -> None:
        sync.rebuild_tool_combo(self)

    def _rebuild_shape_combo(self) -> None:
        sync.rebuild_shape_combo(self)

    def _rebuild_language_combo(self) -> None:
        sync.rebuild_language_combo(self)

    def _on_tool_changed(self, text: str) -> None:
        try:
            idx = self.tool_combo.currentIndex()
            value = self._tool_values[idx]
        except Exception:
            value = 'brush'
        self.canvas.set_tool(value)

    def _on_shape_changed(self, text: str) -> None:
        try:
            idx = self.shape_combo.currentIndex()
            value = self._shape_values[idx]
        except Exception:
            value = 'point'
        self.canvas.set_brush_shape(value)

    def _on_language_combo_changed(self, index: int) -> None:
        language = self.language_combo.currentData()
        if not language:
            language = 'en' if index <= 0 else 'zh_CN'
        self._set_language(str(language))

    def _on_quadrant_mode_changed(self, index: int) -> None:
        mode = self.quadrant_mode_combo.currentData()
        if not mode:
            mode = 'center' if index <= 0 else 'first_quadrant'
        handlers.change_quadrant_mode(self, str(mode))

    def _set_import_auto_resize(self, enabled: bool) -> None:
        self.settings.import_auto_resize = bool(enabled)
        self._save_settings()
        self._set_status(self.tr('status.import_auto_resize_enabled') if self.settings.import_auto_resize else self.tr('status.import_auto_resize_disabled'))

    def _set_language(self, language: str) -> None:
        normalized = self.settings_controller.set_language(language)
        if normalized != self.settings.language:
            return
        self._retranslate_ui(show_status=True)

    def _sync_controls(self) -> None:
        sync.sync_controls(self)

    def _sync_settings_to_ui(self) -> None:
        sync.sync_settings_to_ui(self)

    def _save_settings(self) -> None:
        self.settings_controller.save()

    def _restart_autosave_timer(self) -> None:
        self._autosave_timer.stop()
        if self.settings.autosave:
            self._autosave_timer.start(self.settings.autosave_interval_seconds * 1000)

    def _set_autosave_enabled(self, enabled: bool) -> None:
        self.settings.autosave = bool(enabled)
        self._sync_settings_to_ui()
        self._restart_autosave_timer()
        self._save_settings()
        self._set_status(self.tr('status.autosave_enabled') if self.settings.autosave else self.tr('status.autosave_disabled'))

    def _set_autosave_interval(self, seconds: int) -> None:
        self.settings.autosave_interval_seconds = max(5, int(seconds))
        self._restart_autosave_timer()
        self._save_settings()
        self._set_status(self.tr('status.autosave_interval', seconds=self.settings.autosave_interval_seconds))

    def _autosave_tick(self) -> None:
        path = self.autosave_controller.autosave_tick()
        if path is not None:
            self._set_status(self.tr('status.autosaved', name=path.name))

    def _push_recent_project(self, path: Path) -> None:
        handlers.push_recent_project(self, path)

    def _show_error(self, title: str, exc: AppError) -> None:
        status.show_error(self, title, exc)

    def _rebuild_recent_menu(self) -> None:
        sync.rebuild_recent_menu(self)

    def _confirm_discard_dirty_changes(self, action_name: str) -> bool:
        return handlers.confirm_discard_dirty_changes(self, action_name)

    def new_project(self) -> None:
        handlers.new_project(self)

    def _ask_quadrant_size(self, current: int, title: str) -> Optional[int]:
        return handlers.ask_quadrant_size(self, current, title)

    def clear_canvas(self) -> None:
        handlers.clear_canvas(self)

    def resize_canvas_dialog(self) -> None:
        handlers.resize_canvas_dialog(self)

    def open_recent_project(self, path: str) -> None:
        handlers.open_recent_project(self, path)

    def reopen_last_project(self) -> None:
        handlers.reopen_last_project(self)

    def open_project_dialog(self) -> None:
        handlers.open_project_dialog(self)

    def save_project_dialog(self) -> None:
        handlers.save_project_dialog(self)

    def save_project_as_dialog(self) -> None:
        handlers.save_project_as_dialog(self)

    def import_points_dialog(self) -> None:
        handlers.import_points_dialog(self)

    def recover_latest_autosave(self) -> None:
        handlers.recover_latest_autosave(self)

    def _maybe_offer_autosave_recovery(self) -> None:
        handlers.maybe_offer_autosave_recovery(self)

    def export_points_dialog(self) -> None:
        handlers.export_points_dialog(self)

    def export_png_dialog(self) -> None:
        handlers.export_png_dialog(self)

    def undo(self) -> None:
        if self.canvas.undo():
            self._set_status(self.tr('status.undo_applied'))

    def redo(self) -> None:
        if self.canvas.redo():
            self._set_status(self.tr('status.redo_applied'))

    def choose_color(self) -> None:
        handlers.choose_color(self)

    def toggle_fullscreen(self) -> None:
        if self.isFullScreen():
            self.showNormal()
        else:
            self.showFullScreen()

    def closeEvent(self, event: QCloseEvent) -> None:  # noqa: N802
        if not self._confirm_discard_dirty_changes(self.tr('dialog.action.close_window')):
            event.ignore()
            return
        self._save_settings()
        super().closeEvent(event)

    def _apply_color_button(self, color: str) -> None:
        status.apply_color_button(self, color)

    def _set_status(self, text: str) -> None:
        status.set_status(self, text)

    def _on_dirty_changed(self, dirty: bool) -> None:
        self._update_title(dirty)

    def _update_title(self, dirty: bool) -> None:
        status.update_title(self, dirty)
