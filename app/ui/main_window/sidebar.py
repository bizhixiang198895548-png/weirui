from __future__ import annotations

from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QFormLayout,
    QLabel,
    QPushButton,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

from .menus import create_tools_dock


def build_sidebar(window) -> None:
    panel = QWidget(window)
    form = QFormLayout(panel)

    window.tool_combo = QComboBox(panel)
    window.tool_combo.currentTextChanged.connect(window._on_tool_changed)
    window.tool_label = QLabel(panel)
    form.addRow(window.tool_label, window.tool_combo)

    window.shape_combo = QComboBox(panel)
    window.shape_combo.currentTextChanged.connect(window._on_shape_changed)
    window.shape_label = QLabel(panel)
    form.addRow(window.shape_label, window.shape_combo)

    window.size_spin = QSpinBox(panel)
    window.size_spin.setRange(1, 99)
    window.size_spin.setValue(1)
    window.size_spin.valueChanged.connect(window.canvas.set_brush_size)
    window.size_label = QLabel(panel)
    form.addRow(window.size_label, window.size_spin)

    window.grid_check = QCheckBox(panel)
    window.grid_check.setChecked(True)
    window.grid_check.toggled.connect(window.canvas.set_show_grid)
    window.grid_label = QLabel(panel)
    form.addRow(window.grid_label, window.grid_check)

    window.axes_check = QCheckBox(panel)
    window.axes_check.setChecked(True)
    window.axes_check.toggled.connect(window.canvas.set_show_axes)
    window.axes_label = QLabel(panel)
    form.addRow(window.axes_label, window.axes_check)

    window.quadrant_mode_combo = QComboBox(panel)
    window.quadrant_mode_combo.currentIndexChanged.connect(window._on_quadrant_mode_changed)
    window.quadrant_mode_label = QLabel(panel)
    form.addRow(window.quadrant_mode_label, window.quadrant_mode_combo)

    window.import_auto_resize_check = QCheckBox(panel)
    window.import_auto_resize_check.toggled.connect(window._set_import_auto_resize)
    window.import_auto_resize_label = QLabel(panel)
    form.addRow(window.import_auto_resize_label, window.import_auto_resize_check)

    window.autosave_check = QCheckBox(panel)
    window.autosave_check.toggled.connect(window._set_autosave_enabled)
    window.autosave_label = QLabel(panel)
    form.addRow(window.autosave_label, window.autosave_check)

    window.autosave_interval_spin = QSpinBox(panel)
    window.autosave_interval_spin.setRange(5, 3600)
    window.autosave_interval_spin.valueChanged.connect(window._set_autosave_interval)
    window.interval_label = QLabel(panel)
    form.addRow(window.interval_label, window.autosave_interval_spin)

    window.color_btn = QPushButton(panel)
    window.color_btn.clicked.connect(window.choose_color)
    window.paint_label = QLabel(panel)
    form.addRow(window.paint_label, window.color_btn)

    window.clear_btn = QPushButton(panel)
    window.clear_btn.clicked.connect(window.clear_canvas)
    window.clear_label = QLabel(panel)
    form.addRow(window.clear_label, window.clear_btn)

    window.resize_btn = QPushButton(panel)
    window.resize_btn.clicked.connect(window.resize_canvas_dialog)
    window.resize_label = QLabel(panel)
    form.addRow(window.resize_label, window.resize_btn)

    window.language_combo = QComboBox(panel)
    window.language_combo.currentIndexChanged.connect(window._on_language_combo_changed)
    window.language_label = QLabel(panel)
    form.addRow(window.language_label, window.language_combo)

    wrap = QWidget(window)
    layout = QVBoxLayout(wrap)
    layout.setContentsMargins(8, 8, 8, 8)
    layout.addWidget(panel)
    layout.addStretch(1)

    window.tools_dock = create_tools_dock(window, wrap)
