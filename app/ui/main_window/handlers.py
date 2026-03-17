from __future__ import annotations

from pathlib import Path
from typing import Optional

from PySide6.QtGui import QColor
from PySide6.QtWidgets import QApplication, QDialog, QFileDialog, QInputDialog, QMessageBox

from app.exceptions import ExportError, ImportErrorBase, ProjectError, ValidationError
from app.services.recovery_service import should_offer_recovery
from app.services.settings_service import export_dir_or_default, import_dir_or_default, push_recent_file
from app.ui.dialogs.color_picker_dialog import ColorPickerDialog
from . import sync


def app_instance(window):
    return QApplication.instance()


def push_recent_project(window, path: Path) -> None:
    push_recent_file(window.settings, path)
    window._save_settings()
    window._rebuild_recent_menu()


def confirm_discard_dirty_changes(window, action_name: str) -> bool:
    if not window.canvas.is_dirty():
        return True
    msg = QMessageBox(window)
    msg.setWindowTitle(window.tr('dialog.unsaved_changes.title'))
    msg.setIcon(QMessageBox.Icon.Warning)
    msg.setText(window.tr('dialog.unsaved_changes.text', action_name=action_name))
    msg.setInformativeText(window.tr('dialog.unsaved_changes.info'))
    msg.setStandardButtons(QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
    msg.setDefaultButton(QMessageBox.StandardButton.No)
    return msg.exec() == int(QMessageBox.StandardButton.Yes)


def ask_quadrant_size(window, current: int, title: str) -> Optional[int]:
    value, ok = QInputDialog.getInt(
        window,
        title,
        window.tr('dialog.quadrant_size.label'),
        int(current),
        1,
        2048,
        1,
    )
    if not ok:
        return None
    return int(value)


def new_project(window) -> None:
    if not confirm_discard_dirty_changes(window, window.tr('dialog.action.create_new_project')):
        return
    quadrant_size = ask_quadrant_size(window, current=64, title=window.tr('dialog.new_project.title'))
    if quadrant_size is None:
        return
    origin_mode = window.project.canvas.origin_mode if getattr(window, 'project', None) else 'center'
    window.project_controller.create_new_project(quadrant_size=quadrant_size, cell_px=20, origin_mode=origin_mode)
    sync.rebuild_quadrant_mode_combo(window)
    window._set_status(window.tr('status.new_project'))


def clear_canvas(window) -> None:
    changed = window.canvas_controller.clear_canvas()
    window._set_status(window.tr('status.canvas_cleared'))
    if not changed:
        return


def resize_canvas_dialog(window) -> None:
    current = int(window.project.canvas.quadrant_size)
    quadrant_size = ask_quadrant_size(window, current=current, title=window.tr('dialog.resize_canvas.title'))
    if quadrant_size is None or quadrant_size == current:
        return
    window.canvas_controller.resize_canvas(quadrant_size)
    window._set_status(window.tr('status.canvas_resized', q=quadrant_size, n=window.project.canvas.grid_n))


def change_quadrant_mode(window, mode: str) -> None:
    mode = str(mode or 'center')
    current = getattr(window.project.canvas, 'origin_mode', 'center')
    if mode == current:
        sync.rebuild_quadrant_mode_combo(window)
        return
    removed_count = sum(1 for p in window.project.pixels if (int(p.x) < 0 or int(p.y) < 0)) if mode == 'first_quadrant' else 0
    if removed_count:
        msg = QMessageBox(window)
        msg.setWindowTitle(window.tr('dialog.switch_quadrant_mode.title'))
        msg.setIcon(QMessageBox.Icon.Warning)
        msg.setText(window.tr('dialog.switch_quadrant_mode.remove_text', count=removed_count))
        msg.setInformativeText(window.tr('dialog.switch_quadrant_mode.info'))
        msg.setStandardButtons(QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        msg.setDefaultButton(QMessageBox.StandardButton.No)
        if msg.exec() != int(QMessageBox.StandardButton.Yes):
            sync.rebuild_quadrant_mode_combo(window)
            return
    removed = window.canvas_controller.set_origin_mode(mode)
    sync.rebuild_quadrant_mode_combo(window)
    if mode == 'first_quadrant':
        if removed:
            window._set_status(window.tr('status.switched_to_first_quadrant_removed', count=removed))
        else:
            window._set_status(window.tr('status.switched_to_first_quadrant'))
    else:
        window._set_status(window.tr('status.switched_to_four_quadrants'))


def open_recent_project(window, path: str) -> None:
    if not confirm_discard_dirty_changes(window, window.tr('dialog.action.open_another_project')):
        return
    try:
        target = window.project_controller.open_project(path)
    except ProjectError as exc:
        window._show_error(window.tr('dialog.open_project_failed'), exc)
        return
    sync.rebuild_quadrant_mode_combo(window)
    window._set_status(window.tr('status.opened_project', name=target.name))


def reopen_last_project(window) -> None:
    candidate = window.settings.last_project_path or (window.settings.recent_files[0] if window.settings.recent_files else '')
    if not candidate:
        QMessageBox.information(window, window.tr('dialog.reopen_last.title'), window.tr('dialog.reopen_last.none'))
        return
    path = Path(candidate)
    if not path.exists():
        QMessageBox.warning(window, window.tr('dialog.reopen_last.title'), window.tr('dialog.reopen_last.missing', path=path))
        return
    open_recent_project(window, str(path))


def open_project_dialog(window) -> None:
    path, _ = QFileDialog.getOpenFileName(window, window.tr('dialog.open_project'), str(window.cfg.project_root), window.tr('dialog.project_filter'))
    if not path:
        return
    open_recent_project(window, path)


def save_project_dialog(window) -> None:
    if window.current_project_path is None:
        save_project_as_dialog(window)
        return
    try:
        target = window.project_controller.save_project()
    except (ProjectError, ValidationError) as exc:
        window._show_error(window.tr('dialog.save_project_failed'), exc)
        return
    if target is not None:
        window._set_status(window.tr('status.saved_project', name=target.name))


def save_project_as_dialog(window) -> None:
    start = window.current_project_path if window.current_project_path else (window.cfg.project_root / window.tr('file.default_project'))
    path, _ = QFileDialog.getSaveFileName(window, window.tr('dialog.save_project_as'), str(start), window.tr('dialog.project_filter'))
    if not path:
        return
    try:
        target = window.project_controller.save_project_as(path)
    except (ProjectError, ValidationError) as exc:
        window._show_error(window.tr('dialog.save_project_as_failed'), exc)
        return
    window._set_status(window.tr('status.saved_project_as', name=target.name))


def import_points_dialog(window) -> None:
    if not confirm_discard_dirty_changes(window, window.tr('dialog.action.import_points_replace')):
        return
    start_dir = import_dir_or_default(window.settings, window.cfg.project_root)
    path, _ = QFileDialog.getOpenFileName(window, window.tr('dialog.import_points'), str(start_dir), window.tr('dialog.data_filter'))
    if not path:
        return
    try:
        result = window.file_controller.import_points(path, snapshot_name='import', auto_resize=bool(window.settings.import_auto_resize))
    except ImportErrorBase as exc:
        window._show_error(window.tr('dialog.import_points_failed'), exc)
        return
    sync.rebuild_quadrant_mode_combo(window)
    if result.resized:
        if result.old_origin_mode != result.new_origin_mode:
            window._set_status(window.tr('status.imported_points_resized_mode', count=result.count, name=Path(path).name, q=result.new_quadrant_size))
        else:
            window._set_status(window.tr('status.imported_points_resized', count=result.count, name=Path(path).name, q=result.new_quadrant_size))
    else:
        window._set_status(window.tr('status.imported_points', count=result.count, name=Path(path).name))


def recover_latest_autosave(window) -> None:
    latest = window.autosave_controller.latest_autosave()
    if latest is None:
        window._set_status(window.tr('status.no_autosave'))
        QMessageBox.information(window, window.tr('dialog.recover_autosave'), window.tr('dialog.no_autosave'))
        return
    try:
        recovered = window.autosave_controller.recover_latest()
    except ProjectError as exc:
        window._show_error(window.tr('dialog.recover_autosave_failed'), exc)
        return
    if recovered is not None:
        sync.rebuild_quadrant_mode_combo(window)
        window._set_status(window.tr('status.recovered_autosave', name=recovered.name))


def maybe_offer_autosave_recovery(window) -> None:
    latest = window.settings.last_autosave_path or window.autosave_controller.latest_autosave()
    if not should_offer_recovery(latest, window.settings.last_project_path or None):
        return
    msg = QMessageBox(window)
    msg.setWindowTitle(window.tr('dialog.autosave_found.title'))
    msg.setIcon(QMessageBox.Icon.Question)
    msg.setText(window.tr('dialog.autosave_found.text'))
    msg.setInformativeText(str(latest))
    msg.setStandardButtons(QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
    if msg.exec() == int(QMessageBox.StandardButton.Yes):
        recover_latest_autosave(window)


def export_points_dialog(window) -> None:
    start_dir = export_dir_or_default(window.settings, window.cfg.project_root)
    start_path = Path(start_dir) / window.tr('file.default_pixels')
    path, _ = QFileDialog.getSaveFileName(window, window.tr('dialog.export_points'), str(start_path), window.tr('dialog.data_filter'))
    if not path:
        return
    try:
        target = window.file_controller.export_points(path)
    except ExportError as exc:
        window._show_error(window.tr('dialog.export_points_failed'), exc)
        return
    window._set_status(window.tr('status.exported_points', name=target.name))


def export_png_dialog(window) -> None:
    start_dir = export_dir_or_default(window.settings, window.cfg.project_root)
    start_path = Path(start_dir) / window.tr('file.default_canvas')
    path, _ = QFileDialog.getSaveFileName(window, window.tr('dialog.export_png'), str(start_path), window.tr('dialog.png_filter'))
    if not path:
        return
    try:
        target = window.file_controller.export_png(path)
    except ExportError as exc:
        window._show_error(window.tr('dialog.export_png_failed'), exc)
        return
    window._set_status(window.tr('status.exported_png', name=target.name))


def choose_color(window) -> None:
    is_zh = window.settings.language == 'zh_CN'
    dialog = ColorPickerDialog(
        current_color=window.canvas.view.current_color,
        saved_colors=list(window.settings.saved_colors),
        title=window.tr('dialog.choose_paint_color'),
        palette_text='预设颜色' if is_zh else 'Preset Colors',
        saved_text='已保存颜色' if is_zh else 'Saved Colors',
        save_text='保存' if is_zh else 'Save',
        apply_text='应用' if is_zh else 'Apply',
        close_text='关闭' if is_zh else 'Close',
        remove_hint_text='右键已保存颜色可删除' if is_zh else 'Right-click a saved color to delete',
        parent=window,
    )
    result = dialog.exec()
    new_saved = dialog.saved_colors()
    if new_saved != list(window.settings.saved_colors):
        window.settings.saved_colors = new_saved
        window._save_settings()
    if result != QDialog.DialogCode.Accepted:
        return
    color = QColor(dialog.selected_color())
    if not color.isValid():
        return
    window.canvas.set_current_color(color.name())
    window._apply_color_button(color.name())

