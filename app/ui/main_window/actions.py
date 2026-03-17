from __future__ import annotations

from PySide6.QtGui import QAction, QActionGroup, QKeySequence


def build_actions(window) -> None:
    window.act_new = QAction(window)
    window.act_new.setShortcut(QKeySequence.StandardKey.New)
    window.act_new.triggered.connect(window.new_project)

    window.act_open = QAction(window)
    window.act_open.setShortcut(QKeySequence.StandardKey.Open)
    window.act_open.triggered.connect(window.open_project_dialog)

    window.act_reopen_last = QAction(window)
    window.act_reopen_last.triggered.connect(window.reopen_last_project)

    window.act_save = QAction(window)
    window.act_save.setShortcut(QKeySequence.StandardKey.Save)
    window.act_save.triggered.connect(window.save_project_dialog)

    window.act_save_as = QAction(window)
    window.act_save_as.setShortcut(QKeySequence.StandardKey.SaveAs)
    window.act_save_as.triggered.connect(window.save_project_as_dialog)

    window.act_import = QAction(window)
    window.act_import.triggered.connect(window.import_points_dialog)

    window.act_export = QAction(window)
    window.act_export.triggered.connect(window.export_points_dialog)

    window.act_export_png = QAction(window)
    window.act_export_png.triggered.connect(window.export_png_dialog)

    window.act_recover_autosave = QAction(window)
    window.act_recover_autosave.triggered.connect(window.recover_latest_autosave)

    window.act_undo = QAction(window)
    window.act_undo.setShortcut(QKeySequence.StandardKey.Undo)
    window.act_undo.triggered.connect(window.undo)

    window.act_redo = QAction(window)
    window.act_redo.setShortcut(QKeySequence.StandardKey.Redo)
    window.act_redo.triggered.connect(window.redo)

    window.act_clear = QAction(window)
    window.act_clear.triggered.connect(window.clear_canvas)

    window.act_resize = QAction(window)
    window.act_resize.triggered.connect(window.resize_canvas_dialog)

    window.act_fit = QAction(window)
    window.act_fit.setShortcut('0')
    window.act_fit.triggered.connect(window.canvas.fit_to_view)

    window.act_fullscreen = QAction(window)
    window.act_fullscreen.setShortcut('F11')
    window.act_fullscreen.triggered.connect(window.toggle_fullscreen)

    window.act_autosave = QAction(window)
    window.act_autosave.setCheckable(True)
    window.act_autosave.toggled.connect(window._set_autosave_enabled)

    window.language_group = QActionGroup(window)
    window.language_group.setExclusive(True)
    window.act_lang_en = QAction(window)
    window.act_lang_en.setCheckable(True)
    window.act_lang_en.triggered.connect(lambda: window._set_language('en'))
    window.language_group.addAction(window.act_lang_en)

    window.act_lang_zh = QAction(window)
    window.act_lang_zh.setCheckable(True)
    window.act_lang_zh.triggered.connect(lambda: window._set_language('zh_CN'))
    window.language_group.addAction(window.act_lang_zh)
