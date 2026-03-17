from __future__ import annotations

import colorsys
from typing import List, Optional

from PySide6.QtCore import QPoint, Qt, Signal, QTimer
from PySide6.QtGui import QColor, QLinearGradient, QMouseEvent, QPainter, QPen
from PySide6.QtWidgets import (
    QDialog,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QScrollArea,
    QSlider,
    QVBoxLayout,
    QWidget,
)


PALETTE_COLORS: List[str] = [
    '#000000', '#FFFFFF', '#FF0000', '#FF7F00', '#FFFF00',
    '#00AA00', '#0066FF', '#4B0082', '#8B00FF',
]


def _clamp01(x: float) -> float:
    return 0.0 if x < 0.0 else (1.0 if x > 1.0 else x)


def _rgb_to_hsv(color: QColor) -> tuple[float, float, float]:
    r, g, b, _ = color.getRgb()
    h, s, v = colorsys.rgb_to_hsv(r / 255.0, g / 255.0, b / 255.0)
    return h, s, v


def _hsv_to_qcolor(h: float, s: float, v: float) -> QColor:
    r, g, b = colorsys.hsv_to_rgb(_clamp01(h), _clamp01(s), _clamp01(v))
    return QColor(int(round(r * 255)), int(round(g * 255)), int(round(b * 255)))


class ColorSwatchButton(QPushButton):
    def __init__(self, color: str, parent=None) -> None:
        super().__init__(parent)
        q = QColor(color)
        self.color = q.name() if q.isValid() else '#000000'
        self.setCheckable(True)
        self.setFixedSize(24, 24)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self._refresh(False)

    def set_selected(self, value: bool) -> None:
        self.setChecked(value)
        self._refresh(value)

    def _refresh(self, selected: bool) -> None:
        border = '3px solid #2563eb' if selected else '1px solid #8a8a8a'
        self.setStyleSheet(f'background:{self.color}; border:{border}; border-radius:4px;')
        self.setToolTip(self.color)


class SavedColorButton(ColorSwatchButton):
    delete_requested = Signal(str)

    def mousePressEvent(self, event: Optional[QMouseEvent]) -> None:  # noqa: N802
        if event is not None and event.button() == Qt.MouseButton.RightButton:
            self.delete_requested.emit(self.color)
            event.accept()
            return
        super().mousePressEvent(event)


class HueStripWidget(QWidget):
    hueChanged = Signal(float)
    dragFinished = Signal()

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setFixedSize(26, 260)
        self._hue = 0.0

    def set_hue(self, hue: float) -> None:
        self._hue = _clamp01(hue)
        self.update()

    def paintEvent(self, event) -> None:  # noqa: N802
        painter = QPainter(self)
        grad = QLinearGradient(0, 0, 0, self.height())
        stops = [
            (0.00, QColor('#FF0000')),
            (1.0 / 6.0, QColor('#FFFF00')),
            (2.0 / 6.0, QColor('#00FF00')),
            (3.0 / 6.0, QColor('#00FFFF')),
            (4.0 / 6.0, QColor('#0000FF')),
            (5.0 / 6.0, QColor('#FF00FF')),
            (1.00, QColor('#FF0000')),
        ]
        for pos, color in stops:
            grad.setColorAt(pos, color)
        painter.fillRect(self.rect(), grad)
        painter.setPen(QPen(QColor('#202020'), 1))
        y = int(round(self._hue * (self.height() - 1)))
        painter.drawRect(0, max(0, y - 2), self.width() - 1, 4)

    def _update_from_pos(self, pos: QPoint) -> None:
        hue = pos.y() / max(1, self.height() - 1)
        self._hue = _clamp01(hue)
        self.hueChanged.emit(self._hue)
        self.update()

    def mousePressEvent(self, event: QMouseEvent) -> None:  # noqa: N802
        if event.button() == Qt.MouseButton.LeftButton:
            self._update_from_pos(event.position().toPoint())

    def mouseMoveEvent(self, event: QMouseEvent) -> None:  # noqa: N802
        if event.buttons() & Qt.MouseButton.LeftButton:
            self._update_from_pos(event.position().toPoint())

    def mouseReleaseEvent(self, event: QMouseEvent) -> None:  # noqa: N802
        if event.button() == Qt.MouseButton.LeftButton:
            self.dragFinished.emit()
        super().mouseReleaseEvent(event)


class SaturationValueWidget(QWidget):
    colorChanged = Signal(float, float)
    dragFinished = Signal()

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setFixedSize(260, 260)
        self._hue = 0.0
        self._s = 1.0
        self._v = 1.0

    def set_hue(self, hue: float) -> None:
        self._hue = _clamp01(hue)
        self.update()

    def set_sv(self, s: float, v: float) -> None:
        self._s = _clamp01(s)
        self._v = _clamp01(v)
        self.update()

    def paintEvent(self, event) -> None:  # noqa: N802
        painter = QPainter(self)
        base_color = _hsv_to_qcolor(self._hue, 1.0, 1.0)
        painter.fillRect(self.rect(), base_color)

        white_grad = QLinearGradient(0, 0, self.width(), 0)
        white_grad.setColorAt(0.0, QColor(255, 255, 255))
        white_grad.setColorAt(1.0, QColor(255, 255, 255, 0))
        painter.fillRect(self.rect(), white_grad)

        black_grad = QLinearGradient(0, 0, 0, self.height())
        black_grad.setColorAt(0.0, QColor(0, 0, 0, 0))
        black_grad.setColorAt(1.0, QColor(0, 0, 0))
        painter.fillRect(self.rect(), black_grad)

        painter.setPen(QPen(Qt.GlobalColor.black, 2))
        x = int(round(self._s * (self.width() - 1)))
        y = int(round((1.0 - self._v) * (self.height() - 1)))
        painter.drawEllipse(QPoint(x, y), 7, 7)
        painter.setPen(QPen(Qt.GlobalColor.white, 2))
        painter.drawEllipse(QPoint(x, y), 6, 6)

    def _update_from_pos(self, pos: QPoint) -> None:
        s = pos.x() / max(1, self.width() - 1)
        v = 1.0 - (pos.y() / max(1, self.height() - 1))
        self._s = _clamp01(s)
        self._v = _clamp01(v)
        self.colorChanged.emit(self._s, self._v)
        self.update()

    def mousePressEvent(self, event: QMouseEvent) -> None:  # noqa: N802
        if event.button() == Qt.MouseButton.LeftButton:
            self._update_from_pos(event.position().toPoint())

    def mouseMoveEvent(self, event: QMouseEvent) -> None:  # noqa: N802
        if event.buttons() & Qt.MouseButton.LeftButton:
            self._update_from_pos(event.position().toPoint())

    def mouseReleaseEvent(self, event: QMouseEvent) -> None:  # noqa: N802
        if event.button() == Qt.MouseButton.LeftButton:
            self.dragFinished.emit()
        super().mouseReleaseEvent(event)


class ColorPickerDialog(QDialog):
    def __init__(
        self,
        current_color: str = '#000000',
        saved_colors: Optional[List[str]] = None,
        title: str = 'Choose Color',
        palette_text: str = 'Palette',
        saved_text: str = 'Saved Colors',
        save_text: str = 'Save',
        apply_text: str = 'Apply',
        close_text: str = 'Close',
        remove_hint_text: str = 'Right-click a saved color to delete',
        parent=None,
    ) -> None:
        super().__init__(parent)
        self.setWindowTitle(title)
        self.setModal(True)
        self.resize(920, 600)
        self._selected = QColor(current_color if QColor(current_color).isValid() else '#000000').name().upper()
        self._saved_colors: List[str] = []
        self._buttons: List[ColorSwatchButton] = []
        self._saved_buttons: List[SavedColorButton] = []
        self._updating = False
        self._status_saved = False
        self._pending_slider_style = False
        self._pending_input_sync = False
        self._last_style_color = ''

        for raw in list(saved_colors or []):
            self._append_saved_color(raw)

        q = QColor(self._selected)
        self._h, self._s, self._v = _rgb_to_hsv(q)

        root = QVBoxLayout(self)
        root.setContentsMargins(14, 14, 14, 14)
        root.setSpacing(10)

        body = QHBoxLayout()
        body.setSpacing(16)
        root.addLayout(body, 1)

        left_wrap = QVBoxLayout()
        left_wrap.setSpacing(10)
        body.addLayout(left_wrap)

        left_info = QFrame(self)
        left_info.setObjectName('leftInfoCard')
        left_info_layout = QHBoxLayout(left_info)
        left_info_layout.setContentsMargins(10, 10, 10, 10)
        left_info_layout.setSpacing(10)

        self.left_preview = QFrame(self)
        self.left_preview.setFixedSize(74, 74)
        self.left_preview.setFrameShape(QFrame.Shape.Box)
        self.left_preview.setLineWidth(1)
        left_info_layout.addWidget(self.left_preview, 0, Qt.AlignmentFlag.AlignTop)

        left_text_col = QVBoxLayout()
        left_text_col.setSpacing(3)
        self.left_title = QLabel('当前颜色', self)
        self.left_title.setObjectName('leftCardTitle')
        self.left_hex_label = QLabel('', self)
        self.left_rgb_label = QLabel('', self)
        self.left_hint = QLabel('左侧拖动快速取色', self)
        self.left_hint.setWordWrap(True)
        self.left_hint.setObjectName('leftCardHint')
        left_text_col.addWidget(self.left_title)
        left_text_col.addWidget(self.left_hex_label)
        left_text_col.addWidget(self.left_rgb_label)
        left_text_col.addStretch(1)
        left_text_col.addWidget(self.left_hint)
        left_info_layout.addLayout(left_text_col, 1)
        left_wrap.addWidget(left_info)

        left = QHBoxLayout()
        left.setSpacing(10)
        self.sv_widget = SaturationValueWidget(self)
        self.sv_widget.setFixedSize(320, 320)
        self.sv_widget.set_hue(self._h)
        self.sv_widget.set_sv(self._s, self._v)
        self.sv_widget.colorChanged.connect(self._sv_changed)
        self.sv_widget.dragFinished.connect(self._flush_input_sync)
        self.sv_widget.dragFinished.connect(self._flush_slider_styles)
        self.hue_widget = HueStripWidget(self)
        self.hue_widget.setFixedSize(28, 320)
        self.hue_widget.set_hue(self._h)
        self.hue_widget.hueChanged.connect(self._hue_changed)
        self.hue_widget.dragFinished.connect(self._flush_input_sync)
        self.hue_widget.dragFinished.connect(self._flush_slider_styles)
        left.addWidget(self.sv_widget)
        left.addWidget(self.hue_widget)
        left_wrap.addLayout(left)
        left_wrap.addStretch(1)

        right_wrap = QVBoxLayout()
        right_wrap.setSpacing(10)
        body.addLayout(right_wrap, 1)

        top = QHBoxLayout()
        top.setSpacing(10)
        self.preview = QFrame(self)
        self.preview.setFixedSize(74, 74)
        self.preview.setFrameShape(QFrame.Shape.Box)
        self.preview.setLineWidth(1)
        top.addWidget(self.preview)

        self.hex_edit = QLineEdit(self)
        self.hex_edit.setMinimumHeight(42)
        self.hex_edit.editingFinished.connect(self._hex_changed)
        top.addWidget(self.hex_edit, 1)
        right_wrap.addLayout(top)

        self.r_label = QLabel(self)
        self.r_slider = QSlider(Qt.Orientation.Horizontal, self)
        self.r_slider.setRange(0, 255)
        self.r_slider.valueChanged.connect(self._rgb_changed)
        right_wrap.addWidget(self.r_label)
        right_wrap.addWidget(self.r_slider)

        self.g_label = QLabel(self)
        self.g_slider = QSlider(Qt.Orientation.Horizontal, self)
        self.g_slider.setRange(0, 255)
        self.g_slider.valueChanged.connect(self._rgb_changed)
        right_wrap.addWidget(self.g_label)
        right_wrap.addWidget(self.g_slider)

        self.b_label = QLabel(self)
        self.b_slider = QSlider(Qt.Orientation.Horizontal, self)
        self.b_slider.setRange(0, 255)
        self.b_slider.valueChanged.connect(self._rgb_changed)
        right_wrap.addWidget(self.b_label)
        right_wrap.addWidget(self.b_slider)

        preset_card = QFrame(self)
        preset_card.setObjectName('sectionCard')
        preset_layout = QVBoxLayout(preset_card)
        preset_layout.setContentsMargins(12, 10, 12, 12)
        preset_layout.setSpacing(8)
        preset_title = QLabel(palette_text, self)
        preset_title.setObjectName('sectionTitle')
        preset_layout.addWidget(preset_title)

        palette_wrap = QWidget(self)
        palette_grid = QGridLayout(palette_wrap)
        palette_grid.setContentsMargins(0, 0, 0, 0)
        palette_grid.setHorizontalSpacing(8)
        palette_grid.setVerticalSpacing(8)
        cols = 5
        for idx, color in enumerate(PALETTE_COLORS):
            btn = ColorSwatchButton(color, self)
            btn.setFixedSize(34, 34)
            btn.clicked.connect(lambda checked=False, c=color: self._set_selected_color(c, source='palette'))
            self._buttons.append(btn)
            palette_grid.addWidget(btn, idx // cols, idx % cols)
        preset_layout.addWidget(palette_wrap)
        right_wrap.addWidget(preset_card)

        saved_box = QFrame(self)
        saved_box.setObjectName('sectionCard')
        saved_layout = QVBoxLayout(saved_box)
        saved_layout.setContentsMargins(12, 10, 12, 12)
        saved_layout.setSpacing(8)
        saved_title = QLabel(saved_text, self)
        saved_title.setObjectName('sectionTitle')
        saved_layout.addWidget(saved_title)

        self.saved_scroll = QScrollArea(self)
        self.saved_scroll.setWidgetResizable(True)
        self.saved_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.saved_scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.saved_scroll.setFrameShape(QFrame.Shape.NoFrame)
        self.saved_scroll.setMinimumHeight(220)
        self.saved_host = QWidget(self.saved_scroll)
        self.saved_grid = QGridLayout(self.saved_host)
        self.saved_grid.setContentsMargins(0, 0, 0, 0)
        self.saved_grid.setHorizontalSpacing(10)
        self.saved_grid.setVerticalSpacing(10)
        self.saved_scroll.setWidget(self.saved_host)
        saved_layout.addWidget(self.saved_scroll)

        self.saved_hint = QLabel(remove_hint_text, self)
        self.saved_hint.setObjectName('subtleText')
        self.saved_hint.setWordWrap(True)
        saved_layout.addWidget(self.saved_hint)

        btn_row = QHBoxLayout()
        btn_row.addStretch(1)
        btn_row.setSpacing(10)
        self.apply_btn = QPushButton(apply_text, self)
        self.apply_btn.clicked.connect(self.accept)
        self.save_btn = QPushButton(save_text, self)
        self.save_btn.clicked.connect(self._save_current_color)
        self.close_btn = QPushButton(close_text, self)
        self.close_btn.clicked.connect(self.reject)
        btn_row.addWidget(self.apply_btn)
        btn_row.addWidget(self.save_btn)
        btn_row.addWidget(self.close_btn)
        saved_layout.addLayout(btn_row)

        right_wrap.addWidget(saved_box, 1)

        self._style_timer = QTimer(self)
        self._style_timer.setSingleShot(True)
        self._style_timer.timeout.connect(self._flush_slider_styles)

        self._input_timer = QTimer(self)
        self._input_timer.setSingleShot(True)
        self._input_timer.timeout.connect(self._flush_input_sync)

        self.setStyleSheet(
            """
            QDialog { background: #11141a; }
            QLabel { color: #edf2f7; font-size: 13px; }
            QFrame#leftInfoCard, QFrame#sectionCard {
                background: #171b22; border: 1px solid #2b3340; border-radius: 14px;
            }
            QLabel#leftCardTitle, QLabel#sectionTitle { font-size: 14px; font-weight: 600; color: #ffffff; }
            QLabel#leftCardHint, QLabel#subtleText { color: #93a0b4; }
            QLineEdit {
                background: #1b2028; color: #ffffff; border: 1px solid #313b49; border-radius: 11px;
                padding: 8px 12px; font-size: 15px; selection-background-color: #355cbb;
            }
            QLineEdit:focus { border: 1px solid #4e6fbf; }
            QScrollArea, QFrame { color: #edf2f7; }
            QScrollBar:vertical { background: #141922; width: 10px; margin: 2px; border-radius: 5px; }
            QScrollBar::handle:vertical { background: #3a4659; min-height: 26px; border-radius: 5px; }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0px; }
            QPushButton {
                background: #1f2631; color: #ffffff; border: 1px solid #344154; border-radius: 10px;
                min-width: 92px; min-height: 38px; padding: 0 12px;
            }
            QPushButton:hover { background: #273242; border-color: #4664a1; }
            QPushButton:pressed { background: #19212c; }
            """
        )

        self._set_selected_color(self._selected, sync_inputs=True, source='init')
        self._rebuild_saved_grid()

    def _append_saved_color(self, color: str) -> None:
        q = QColor(color)
        if not q.isValid():
            return
        name = q.name().upper()
        if name in self._saved_colors:
            self._saved_colors.remove(name)
        self._saved_colors.insert(0, name)
        self._saved_colors = self._saved_colors[:120]

    def _save_current_color(self) -> None:
        self._append_saved_color(self._selected)
        self._rebuild_saved_grid()
        self._status_saved = True

    def _delete_saved_color(self, color: str) -> None:
        self._saved_colors = [c for c in self._saved_colors if c != color.upper()]
        self._rebuild_saved_grid()
        self._status_saved = True

    def _rebuild_saved_grid(self) -> None:
        while self.saved_grid.count():
            item = self.saved_grid.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.deleteLater()
        self._saved_buttons = []
        cols = 6
        for idx, color in enumerate(self._saved_colors):
            btn = SavedColorButton(color, self)
            btn.setFixedSize(42, 42)
            btn.clicked.connect(lambda checked=False, c=color: self._set_selected_color(c, source='saved'))
            btn.delete_requested.connect(self._delete_saved_color)
            self._saved_buttons.append(btn)
            self.saved_grid.addWidget(btn, idx // cols, idx % cols)
        self.saved_host.adjustSize()
        self.saved_scroll.ensureVisible(0, 0)
        self._refresh_selection_marks()

    def _refresh_selection_marks(self) -> None:
        for btn in self._buttons:
            btn.set_selected(btn.color.upper() == self._selected)
        for btn in self._saved_buttons:
            btn.set_selected(btn.color.upper() == self._selected)

    def _slider_style(self, start: str, end: str) -> str:
        return (
            'QSlider::groove:horizontal {height: 12px; border:1px solid #9a9a9a; border-radius: 6px; '
            f'background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 {start}, stop:1 {end}); }}'
            'QSlider::handle:horizontal {background:#f3f4f6; border:2px solid #333; width:18px; margin:-5px 0; border-radius:9px;}'
            'QSlider::sub-page:horizontal, QSlider::add-page:horizontal {background: transparent;}'
        )

    def _update_slider_styles(self, q: QColor) -> None:
        r, g, b, _ = q.getRgb()
        name = q.name().upper()
        if self._last_style_color == name:
            return
        self.r_slider.setStyleSheet(self._slider_style(QColor(0, g, b).name(), QColor(255, g, b).name()))
        self.g_slider.setStyleSheet(self._slider_style(QColor(r, 0, b).name(), QColor(r, 255, b).name()))
        self.b_slider.setStyleSheet(self._slider_style(QColor(r, g, 0).name(), QColor(r, g, 255).name()))
        self._last_style_color = name
        self._pending_slider_style = False

    def _schedule_slider_styles(self) -> None:
        self._pending_slider_style = True
        self._style_timer.start(36)

    def _schedule_input_sync(self) -> None:
        self._pending_input_sync = True
        self._input_timer.start(18)

    def _sync_inputs_from_selected(self) -> None:
        q = QColor(self._selected)
        if not q.isValid():
            return
        self._updating = True
        self.hex_edit.setText(self._selected)
        self.r_slider.setValue(q.red())
        self.g_slider.setValue(q.green())
        self.b_slider.setValue(q.blue())
        self.r_label.setText(f'R: {q.red()}')
        self.g_label.setText(f'G: {q.green()}')
        self.b_label.setText(f'B: {q.blue()}')
        self._updating = False
        self._pending_input_sync = False

    def _flush_input_sync(self) -> None:
        if self._pending_input_sync:
            self._sync_inputs_from_selected()

    def _flush_slider_styles(self) -> None:
        if self._pending_slider_style:
            self._update_slider_styles(QColor(self._selected))

    def _set_selected_color(self, color: str, *, sync_inputs: bool = True, source: str = 'external') -> None:
        q = QColor(color)
        if not q.isValid():
            return
        prev_h = self._h
        self._selected = q.name().upper()
        self._h, self._s, self._v = _rgb_to_hsv(q)
        preview_style = f'background:{self._selected}; border:1px solid #5c6470; border-radius:12px;'
        self.preview.setStyleSheet(preview_style)
        self.left_preview.setStyleSheet(preview_style)
        self.left_hex_label.setText(self._selected)
        self.left_rgb_label.setText(f'RGB: {q.red()}, {q.green()}, {q.blue()}')
        if abs(prev_h - self._h) > 1e-4 or source in ('hue', 'hex', 'rgb', 'palette', 'saved', 'init'):
            self.sv_widget.set_hue(self._h)
            self.hue_widget.set_hue(self._h)
        self.sv_widget.set_sv(self._s, self._v)
        self._refresh_selection_marks()
        if sync_inputs:
            self._sync_inputs_from_selected()
        elif source in ('sv', 'hue'):
            self._schedule_input_sync()
        if source in ('sv', 'hue'):
            self._schedule_slider_styles()
        else:
            self._update_slider_styles(q)

    def _hue_changed(self, hue: float) -> None:
        self._h = hue
        q = _hsv_to_qcolor(self._h, self._s, self._v)
        self._set_selected_color(q.name(), sync_inputs=False, source='hue')

    def _sv_changed(self, s: float, v: float) -> None:
        self._s = s
        self._v = v
        q = _hsv_to_qcolor(self._h, self._s, self._v)
        self._set_selected_color(q.name(), sync_inputs=False, source='sv')

    def _hex_changed(self) -> None:
        text = self.hex_edit.text().strip()
        if not text.startswith('#'):
            text = '#' + text
        self._set_selected_color(text, sync_inputs=True, source='hex')

    def _rgb_changed(self) -> None:
        if self._updating:
            return
        q = QColor(self.r_slider.value(), self.g_slider.value(), self.b_slider.value())
        self._set_selected_color(q.name(), sync_inputs=True, source='rgb')

    def selected_color(self) -> str:
        return self._selected

    def saved_colors(self) -> List[str]:
        return list(self._saved_colors)
