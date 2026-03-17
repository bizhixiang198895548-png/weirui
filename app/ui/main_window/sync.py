from __future__ import annotations

from pathlib import Path

from PySide6.QtGui import QAction


def rebuild_tool_combo(window) -> None:
    current = window.canvas.view.tool
    labels = [window.tr('tool.' + value) for value in window._tool_values]
    window.tool_combo.blockSignals(True)
    window.tool_combo.clear()
    window.tool_combo.addItems(labels)
    try:
        index = window._tool_values.index(current)
    except ValueError:
        index = 0
    window.tool_combo.setCurrentIndex(index)
    window.tool_combo.blockSignals(False)


def rebuild_shape_combo(window) -> None:
    current = window.canvas.view.brush_shape
    labels = [window.tr('shape.' + value) for value in window._shape_values]
    window.shape_combo.blockSignals(True)
    window.shape_combo.clear()
    window.shape_combo.addItems(labels)
    try:
        index = window._shape_values.index(current)
    except ValueError:
        index = 0
    window.shape_combo.setCurrentIndex(index)
    window.shape_combo.blockSignals(False)


def rebuild_quadrant_mode_combo(window) -> None:
    current = getattr(window.project.canvas, 'origin_mode', 'center')
    window.quadrant_mode_combo.blockSignals(True)
    window.quadrant_mode_combo.clear()
    window.quadrant_mode_combo.addItem(window.tr('quadrant_mode.center'), 'center')
    window.quadrant_mode_combo.addItem(window.tr('quadrant_mode.first_quadrant'), 'first_quadrant')
    index = 0 if current == 'center' else 1
    window.quadrant_mode_combo.setCurrentIndex(index)
    window.quadrant_mode_combo.blockSignals(False)



def rebuild_language_combo(window) -> None:
    window.language_combo.blockSignals(True)
    window.language_combo.clear()
    window.language_combo.addItem(window._language_labels['en'], 'en')
    window.language_combo.addItem(window._language_labels['zh_CN'], 'zh_CN')
    index = 0 if window.settings.language == 'en' else 1
    window.language_combo.setCurrentIndex(index)
    window.language_combo.blockSignals(False)
    window.act_lang_en.setChecked(window.settings.language == 'en')
    window.act_lang_zh.setChecked(window.settings.language == 'zh_CN')


def sync_controls(window) -> None:
    rebuild_tool_combo(window)
    rebuild_shape_combo(window)
    rebuild_quadrant_mode_combo(window)
    window.size_spin.setValue(window.canvas.view.brush_size)
    window.grid_check.setChecked(window.canvas.view.show_grid)
    window.axes_check.setChecked(window.canvas.view.show_axes)
    window.import_auto_resize_check.setChecked(bool(window.settings.import_auto_resize))
    window._apply_color_button(window.canvas.view.current_color)
    window._set_status(window.tr('status.ready'))


def sync_settings_to_ui(window) -> None:
    window.act_autosave.blockSignals(True)
    window.autosave_check.blockSignals(True)
    window.autosave_interval_spin.blockSignals(True)
    window.import_auto_resize_check.blockSignals(True)
    window.act_autosave.setChecked(window.settings.autosave)
    window.autosave_check.setChecked(window.settings.autosave)
    window.autosave_interval_spin.setValue(window.settings.autosave_interval_seconds)
    window.import_auto_resize_check.setChecked(bool(window.settings.import_auto_resize))
    window.act_autosave.blockSignals(False)
    window.autosave_check.blockSignals(False)
    window.autosave_interval_spin.blockSignals(False)
    window.import_auto_resize_check.blockSignals(False)
    rebuild_language_combo(window)
    rebuild_recent_menu(window)


def rebuild_recent_menu(window) -> None:
    if not hasattr(window, 'recent_menu'):
        return
    window.recent_menu.clear()
    recent = list(window.settings.recent_files)
    window.act_reopen_last.setEnabled(bool(recent or window.settings.last_project_path))
    if recent:
        for raw in recent:
            path = Path(raw)
            act = QAction(path.name, window)
            act.setToolTip(str(path))
            act.triggered.connect(lambda checked=False, value=str(path): window.open_recent_project(value))
            window.recent_menu.addAction(act)
    else:
        act = QAction(window.tr('examples.empty'), window)
        act.setEnabled(False)
        window.recent_menu.addAction(act)
        window._recent_empty_action = act


def retranslate_ui(window, *, show_status: bool = True) -> None:
    window._language_labels = {'en': window.tr('lang.english'), 'zh_CN': window.tr('lang.chinese')}

    window.act_new.setText(window.tr('action.new'))
    window.act_open.setText(window.tr('action.open_project'))
    window.act_reopen_last.setText(window.tr('action.reopen_last_project'))
    window.act_save.setText(window.tr('action.save_project'))
    window.act_save_as.setText(window.tr('action.save_project_as'))
    window.act_import.setText(window.tr('action.import_points'))
    window.act_export.setText(window.tr('action.export_points'))
    window.act_export_png.setText(window.tr('action.export_png'))
    window.act_recover_autosave.setText(window.tr('action.recover_latest_autosave'))
    window.act_undo.setText(window.tr('action.undo'))
    window.act_redo.setText(window.tr('action.redo'))
    window.act_clear.setText(window.tr('action.clear_canvas'))
    window.act_resize.setText(window.tr('action.resize_canvas'))
    window.act_fit.setText(window.tr('action.fit_to_window'))
    window.act_fullscreen.setText(window.tr('action.toggle_fullscreen'))
    window.act_autosave.setText(window.tr('action.enable_autosave'))
    window.act_lang_en.setText(window.tr('lang.english'))
    window.act_lang_zh.setText(window.tr('lang.chinese'))

    window.file_menu.setTitle(window.tr('menu.file'))
    window.recent_menu.setTitle(window.tr('menu.recent_projects'))
    window.edit_menu.setTitle(window.tr('menu.edit'))
    window.view_menu.setTitle(window.tr('menu.view'))
    window.settings_menu.setTitle(window.tr('menu.settings'))
    window.language_menu.setTitle(window.tr('menu.language'))
    window.toolbar.setWindowTitle(window.tr('toolbar.main'))
    window.tools_dock.setWindowTitle(window.tr('dock.tools'))

    window.tool_label.setText(window.tr('sidebar.tool'))
    window.shape_label.setText(window.tr('sidebar.shape'))
    window.size_label.setText(window.tr('sidebar.size'))
    window.grid_label.setText(window.tr('sidebar.grid'))
    window.axes_label.setText(window.tr('sidebar.axes'))
    window.quadrant_mode_label.setText(window.tr('sidebar.quadrant_mode'))
    window.import_auto_resize_label.setText(window.tr('sidebar.import_auto_resize'))
    window.autosave_label.setText(window.tr('sidebar.autosave'))
    window.interval_label.setText(window.tr('sidebar.interval'))
    window.paint_label.setText(window.tr('sidebar.paint'))
    window.clear_label.setText(window.tr('sidebar.clear'))
    window.resize_label.setText(window.tr('sidebar.resize'))
    window.language_label.setText(window.tr('sidebar.language'))
    window.grid_check.setText(window.tr('grid.show'))
    window.axes_check.setText(window.tr('axes.show'))
    window.import_auto_resize_check.setText(window.tr('import.auto_resize'))
    window.autosave_check.setText(window.tr('action.enable_autosave'))
    window.color_btn.setText(window.tr('button.color'))
    window.clear_btn.setText(window.tr('button.clear'))
    window.resize_btn.setText(window.tr('button.resize'))
    window.autosave_interval_spin.setSuffix(' s' if window.settings.language == 'en' else ' 秒')

    rebuild_tool_combo(window)
    rebuild_shape_combo(window)
    rebuild_quadrant_mode_combo(window)
    rebuild_language_combo(window)
    rebuild_recent_menu(window)
    window._update_title(window.canvas.is_dirty())
    if show_status:
        window._set_status(window.tr('status.language_changed', language=window._language_labels[window.settings.language]))
    elif not window._status.currentMessage():
        window._set_status(window.tr('status.ready'))
