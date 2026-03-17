from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QDockWidget, QToolBar


def build_menus(window) -> None:
    mb = window.menuBar()
    window.file_menu = mb.addMenu('')
    window.file_menu.addAction(window.act_new)
    window.file_menu.addAction(window.act_open)
    window.file_menu.addAction(window.act_reopen_last)
    window.recent_menu = window.file_menu.addMenu('')
    window.file_menu.addAction(window.act_save)
    window.file_menu.addAction(window.act_save_as)
    window.file_menu.addAction(window.act_resize)
    window.file_menu.addSeparator()
    window.file_menu.addAction(window.act_import)
    window.file_menu.addAction(window.act_export)
    window.file_menu.addAction(window.act_export_png)
    window.file_menu.addAction(window.act_recover_autosave)
    window.file_menu.addSeparator()
    window.file_menu.addAction(window.act_autosave)

    window.edit_menu = mb.addMenu('')
    window.edit_menu.addAction(window.act_undo)
    window.edit_menu.addAction(window.act_redo)
    window.edit_menu.addAction(window.act_clear)

    window.view_menu = mb.addMenu('')
    window.view_menu.addAction(window.act_fit)
    window.view_menu.addAction(window.act_fullscreen)

    window.settings_menu = mb.addMenu('')
    window.language_menu = window.settings_menu.addMenu('')
    window.language_menu.addAction(window.act_lang_en)
    window.language_menu.addAction(window.act_lang_zh)

    window._rebuild_recent_menu()


def build_toolbar(window) -> None:
    window.toolbar = QToolBar('', window)
    window.toolbar.hide()


def create_tools_dock(window, wrap) -> QDockWidget:
    dock = QDockWidget('', window)
    dock.setWidget(wrap)
    dock.setAllowedAreas(Qt.DockWidgetArea.RightDockWidgetArea)
    dock.setFeatures(QDockWidget.DockWidgetFeature.NoDockWidgetFeatures)
    dock.setMinimumWidth(250)
    dock.setMaximumWidth(320)
    window.addDockWidget(Qt.DockWidgetArea.RightDockWidgetArea, dock)
    return dock
