from __future__ import annotations

from math import ceil, floor
from typing import Tuple

from PySide6.QtCore import QRect, QRectF, Qt
from PySide6.QtGui import QColor, QPaintEvent, QPainter, QPen

from app.core.coordinate_system import CoordinateSystem


class CanvasRenderMixin:
    def _visible_index_range(self) -> Tuple[int, int, int, int]:
        n = self.project.canvas.grid_n
        size = self.view.zoom
        if n <= 0 or size <= 0:
            return 0, -1, 0, -1
        rect = self.rect()
        min_ix = max(0, int(floor((rect.left() - self.view.offset_x) / size)) - 1)
        max_ix = min(n - 1, int(floor((rect.right() - self.view.offset_x) / size)) + 1)
        min_iy = max(0, int(floor((rect.top() - self.view.offset_y) / size)) - 1)
        max_iy = min(n - 1, int(floor((rect.bottom() - self.view.offset_y) / size)) + 1)
        return min_ix, max_ix, min_iy, max_iy

    def _board_rect(self) -> QRectF:
        n = int(self.project.canvas.grid_n)
        size = float(self.view.zoom)
        return QRectF(self.view.offset_x, self.view.offset_y, n * size, n * size)

    def _grid_step(self, size: float) -> int:
        if size < 4.0:
            return 0
        if size < 8.0:
            return 8
        if size < 12.0:
            return 4
        if size < 18.0:
            return 2
        return 1

    def paintEvent(self, event: QPaintEvent) -> None:  # noqa: N802
        self._ensure_board_image()

        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, False)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, False)
        painter.fillRect(event.rect(), QColor(245, 247, 250))

        size = float(self.view.zoom)
        n = int(self.project.canvas.grid_n)
        board_rect = self._board_rect()
        event_rect = QRectF(event.rect())
        visible_board_rect = board_rect.intersected(event_rect)

        if n > 0 and not visible_board_rect.isEmpty() and not self._board_image.isNull():
            src_left = max(0, int(floor((visible_board_rect.left() - board_rect.left()) / size)))
            src_top = max(0, int(floor((visible_board_rect.top() - board_rect.top()) / size)))
            src_right = min(n, int(ceil((visible_board_rect.right() - board_rect.left()) / size)))
            src_bottom = min(n, int(ceil((visible_board_rect.bottom() - board_rect.top()) / size)))
            src_w = max(1, src_right - src_left)
            src_h = max(1, src_bottom - src_top)
            src_rect = QRect(src_left, src_top, src_w, src_h)
            target_rect = QRectF(
                board_rect.left() + src_left * size,
                board_rect.top() + src_top * size,
                src_w * size,
                src_h * size,
            )
            painter.drawImage(target_rect, self._board_image, src_rect)

        min_ix, max_ix, min_iy, max_iy = self._visible_index_range()
        if self.view.show_grid and max_ix >= min_ix and max_iy >= min_iy:
            step = self._grid_step(size)
            if step > 0:
                pen = QPen(QColor(210, 214, 220))
                pen.setCosmetic(True)
                painter.setPen(pen)
                board_bottom = board_rect.top() + n * size
                board_right = board_rect.left() + n * size
                start_x = (min_ix // step) * step
                start_y = (min_iy // step) * step
                for i in range(start_x, max_ix + 2, step):
                    x = board_rect.left() + i * size
                    painter.drawLine(x, board_rect.top(), x, board_bottom)
                for i in range(start_y, max_iy + 2, step):
                    y = board_rect.top() + i * size
                    painter.drawLine(board_rect.left(), y, board_right, y)

        if self.view.show_axes and n > 0 and not visible_board_rect.isEmpty():
            axis_pen = QPen(QColor(120, 140, 190))
            axis_pen.setCosmetic(True)
            axis_pen.setWidth(2)
            painter.setPen(axis_pen)
            cs = CoordinateSystem(self.project.canvas)
            x_ix, y_iy = cs.logic_to_index(0, 0)
            x_center = board_rect.left() + (x_ix + 0.5) * size
            y_center = board_rect.top() + (y_iy + 0.5) * size
            painter.drawLine(x_center, board_rect.top(), x_center, board_rect.bottom())
            painter.drawLine(board_rect.left(), y_center, board_rect.right(), y_center)

        if self._hover_logic is not None and size >= 5.0:
            preview_cells = self._brush_cells(*self._hover_logic)
            fill = QColor(65, 105, 225, 70) if self.view.tool != "eraser" else QColor(220, 20, 60, 70)
            edge = QColor(65, 105, 225) if self.view.tool != "eraser" else QColor(220, 20, 60)
            pen = QPen(edge)
            pen.setCosmetic(True)
            painter.setPen(pen)
            for x, y in preview_cells:
                rect = self._cell_rect(x, y)
                if rect.intersects(event_rect):
                    painter.fillRect(rect, fill)
                    painter.drawRect(rect)

        painter.end()
        text = self._status_text()
        if text != self._last_status_text:
            self._last_status_text = text
            self.statusMessage.emit(text)
