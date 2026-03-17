from __future__ import annotations

from PySide6.QtGui import QColor
from PySide6.QtWidgets import QMessageBox

from app.exceptions import AppError


def apply_color_button(window, color: str) -> None:
    text_color = 'white' if QColor(color).lightness() < 130 else 'black'
    window.color_btn.setStyleSheet('background:{0}; color:{1};'.format(color, text_color))


def set_status(window, text: str) -> None:
    window._status.showMessage(text)


def update_title(window, dirty: bool) -> None:
    name = window.current_project_path.name if window.current_project_path else window.tr('window.untitled')
    mark = ' *' if dirty else ''
    window.setWindowTitle('{0} - {1}{2}'.format(window.cfg.window.title, name, mark))


def show_error(window, title: str, exc: AppError) -> None:
    text = str(exc)
    set_status(window, '{0}: {1}'.format(title, text))
    QMessageBox.critical(window, title, text)
