from __future__ import annotations

from PySide6.QtCore import QRect, Qt
from PySide6.QtGui import QMouseEvent, QWheelEvent


class CanvasEventsMixin:
    def resizeEvent(self, event) -> None:  # noqa: N802
        super().resizeEvent(event)
        if self.view.zoom <= 24:
            self.fit_to_view()

    def mousePressEvent(self, event: QMouseEvent) -> None:  # noqa: N802
        if event.button() == Qt.MouseButton.MiddleButton:
            self._panning = True
            self._last_pan_pos = event.pos()
            self.setCursor(Qt.CursorShape.ClosedHandCursor)
            return
        if event.button() in (Qt.MouseButton.LeftButton, Qt.MouseButton.RightButton):
            logic = self._logic_from_pos(event.position())
            if event.button() == Qt.MouseButton.LeftButton and self.view.tool == "picker":
                if logic is not None:
                    self._hover_logic = logic
                    color = self.pixel_color_at_logic(*logic)
                    if color:
                        self.currentColorPicked.emit(color)
                self.update()
                return
            self._mouse_down = True
            self._begin_stroke()
            if event.button() == Qt.MouseButton.RightButton:
                self.view.tool = "eraser"
            if logic is not None:
                self._hover_logic = logic
                self._stroke_changed |= self._apply_cells(self._stroke_cells_between(self._stroke_last_logic, logic))
                self._stroke_last_logic = logic
            self.update()
            return
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event: QMouseEvent) -> None:  # noqa: N802
        if self._panning:
            delta = event.pos() - self._last_pan_pos
            dx = int(delta.x())
            dy = int(delta.y())
            if dx or dy:
                self.view.offset_x += dx
                self.view.offset_y += dy
                self._last_pan_pos = event.pos()
                self.scroll(dx, dy)
                dirty = QRect()
                if dx > 0:
                    dirty = dirty.united(QRect(0, 0, dx, self.height()))
                elif dx < 0:
                    dirty = dirty.united(QRect(self.width() + dx, 0, -dx, self.height()))
                if dy > 0:
                    dirty = dirty.united(QRect(0, 0, self.width(), dy))
                elif dy < 0:
                    dirty = dirty.united(QRect(0, self.height() + dy, self.width(), -dy))
                if dirty.isNull():
                    self.update()
                else:
                    self.update(dirty)
            return
        old_hover = self._hover_logic
        logic = self._logic_from_pos(event.position())
        self._hover_logic = logic
        if self._mouse_down and logic is not None and self.view.tool != "picker":
            self._stroke_changed |= self._apply_cells(self._stroke_cells_between(self._stroke_last_logic, logic))
            self._stroke_last_logic = logic
        if old_hover != logic:
            dirty = QRect()
            for cell in (old_hover, logic):
                if cell is not None:
                    rect = self._cells_to_update_rect(self._brush_cells(*cell))
                    if rect is not None:
                        dirty = dirty.united(rect)
            if dirty.isNull():
                self.update()
            else:
                self.update(dirty)
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event: QMouseEvent) -> None:  # noqa: N802
        if event.button() == Qt.MouseButton.MiddleButton:
            self._panning = False
            self.setCursor(Qt.CursorShape.ArrowCursor)
            self.update()
            return
        if event.button() in (Qt.MouseButton.LeftButton, Qt.MouseButton.RightButton):
            self._mouse_down = False
            self._end_stroke()
            self.update()
            return
        super().mouseReleaseEvent(event)

    def leaveEvent(self, event) -> None:  # noqa: N802
        if self._hover_logic is not None:
            rect = self._cells_to_update_rect(self._brush_cells(*self._hover_logic))
            self._hover_logic = None
            if rect is not None:
                self.update(rect)
            else:
                self.update()
        super().leaveEvent(event)

    def wheelEvent(self, event: QWheelEvent) -> None:  # noqa: N802
        angle = event.angleDelta().y()
        if angle == 0:
            return
        before = self._logic_from_pos(event.position())
        factor = 1.1 if angle > 0 else 1 / 1.1
        self.view.zoom = max(self.MIN_ZOOM, min(self.MAX_ZOOM, self.view.zoom * factor))
        if before:
            now = self._cell_rect(*before)
            self.view.offset_x += event.position().x() - now.center().x()
            self.view.offset_y += event.position().y() - now.center().y()
        self.update()
