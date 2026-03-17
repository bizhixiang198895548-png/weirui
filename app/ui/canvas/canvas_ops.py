from __future__ import annotations

from typing import Dict, Iterable, List, Optional, Tuple

from PySide6.QtCore import QPointF, QRect, QRectF

from app.core.coordinate_system import CoordinateSystem
from app.models.canvas_model import CanvasData
from app.models.pixel_model import PixelData
from app.services.history_service import HistoryService


class CanvasOpsMixin:
    MIN_ZOOM = 0.05
    MAX_ZOOM = 160.0

    def set_project(self, project, *, reset_history: bool = True) -> None:
        self.project = project
        if reset_history:
            self.history.clear()
        self._set_dirty(False)
        self._stroke_last_logic = None
        self._rebuild_pixel_cache()
        self.fit_to_view()
        self.update()

    def fit_to_view(self) -> None:
        n = self.project.canvas.grid_n
        if n <= 0:
            return
        avail_w = max(1, self.width() - 24)
        avail_h = max(1, self.height() - 24)
        self.view.zoom = max(self.MIN_ZOOM, min(self.MAX_ZOOM, avail_w / n, avail_h / n))
        board_w = n * self.view.zoom
        board_h = n * self.view.zoom
        self.view.offset_x = (self.width() - board_w) / 2.0
        self.view.offset_y = (self.height() - board_h) / 2.0
        self.update()

    def set_tool(self, tool: str) -> None:
        self.view.tool = tool
        self.update()

    def set_brush_shape(self, shape: str) -> None:
        self.view.brush_shape = shape
        self.update()

    def set_brush_size(self, size: int) -> None:
        self.view.brush_size = max(1, int(size))
        self.update()

    def set_current_color(self, color: str) -> None:
        self.view.current_color = color
        self.update()

    def clear_pixels(self) -> bool:
        if not self.project.pixels:
            return False
        self.history.push_snapshot("clear", self.project.pixels)
        self.project.pixels = []
        self._rebuild_pixel_cache()
        self._set_dirty(True)
        self.update()
        return True

    def resize_canvas(self, quadrant_size: int) -> int:
        new_q = max(1, int(quadrant_size))
        old_q = int(self.project.canvas.quadrant_size)
        if new_q == old_q:
            return 0
        before = HistoryService.snapshot_pixels(self.project.pixels)
        kept = []
        removed = 0
        cs_after = CoordinateSystem(CanvasData.from_quadrant_size(new_q, cell_px=self.project.canvas.cell_px, origin_mode=self.project.canvas.origin_mode))
        for pixel in self.project.pixels:
            if cs_after.in_logic_bounds(int(pixel.x), int(pixel.y)):
                kept.append(pixel)
            else:
                removed += 1
        self.history.push_snapshot("resize-canvas", before)
        self.project.canvas.quadrant_size = new_q
        self.project.canvas.grid_n = CanvasData.grid_size_for_mode(new_q, self.project.canvas.origin_mode)
        self.project.pixels = kept
        self._rebuild_pixel_cache()
        self._set_dirty(True)
        self._stroke_last_logic = None
        self.fit_to_view()
        self.update()
        return removed

    def pixel_color_at_logic(self, logic_x: int, logic_y: int) -> Optional[str]:
        pix = self._pixel_map().get((logic_x, logic_y))
        return None if pix is None else pix.color

    def set_show_grid(self, show: bool) -> None:
        self.view.show_grid = bool(show)
        self.update()

    def set_show_axes(self, show: bool) -> None:
        self.view.show_axes = bool(show)
        self.update()

    def set_origin_mode(self, origin_mode: str) -> int:
        target_mode = str(origin_mode or 'center')
        if target_mode not in {'center', 'first_quadrant'}:
            target_mode = 'center'
        if target_mode == self.project.canvas.origin_mode:
            return 0
        before = HistoryService.snapshot_pixels(self.project.pixels)
        canvas_after = CanvasData.from_quadrant_size(self.project.canvas.quadrant_size, cell_px=self.project.canvas.cell_px, origin_mode=target_mode)
        cs_after = CoordinateSystem(canvas_after)
        kept = []
        removed = 0
        for pixel in self.project.pixels:
            if cs_after.in_logic_bounds(int(pixel.x), int(pixel.y)):
                kept.append(pixel)
            else:
                removed += 1
        self.history.push_snapshot('switch-origin-mode', before)
        self.project.canvas.origin_mode = target_mode
        self.project.canvas.grid_n = CanvasData.grid_size_for_mode(self.project.canvas.quadrant_size, target_mode)
        self.project.pixels = kept
        self._rebuild_pixel_cache()
        self._set_dirty(True)
        self._stroke_last_logic = None
        self.fit_to_view()
        self.update()
        return removed

    def export_pixels(self) -> List[PixelData]:
        return list(self.project.pixels)

    def is_dirty(self) -> bool:
        return self._dirty

    def load_pixels(self, pixels: List[PixelData], *, mark_dirty: bool = True, reset_history: bool = False) -> None:
        if reset_history:
            self.history.clear()
        self.project.pixels = HistoryService.snapshot_pixels(pixels)
        self._rebuild_pixel_cache()
        self._set_dirty(mark_dirty)
        self.update()

    def undo(self) -> bool:
        restored = self.history.undo(self.project.pixels)
        if restored is None:
            return False
        self.project.pixels = restored
        self._rebuild_pixel_cache()
        self._set_dirty(True)
        self.update()
        return True

    def redo(self) -> bool:
        restored = self.history.redo(self.project.pixels)
        if restored is None:
            return False
        self.project.pixels = restored
        self._rebuild_pixel_cache()
        self._set_dirty(True)
        self.update()
        return True

    def _set_dirty(self, value: bool) -> None:
        value = bool(value)
        if value != self._dirty:
            self._dirty = value
            self.dirtyChanged.emit(value)

    def _pixel_map(self) -> Dict[Tuple[int, int], PixelData]:
        return self._pixel_lookup

    def _brush_offsets(self) -> List[Tuple[int, int]]:
        size = max(1, int(self.view.brush_size))
        shape = self.view.brush_shape
        if shape == "point" or size <= 1:
            return [(0, 0)]
        half = size // 2
        offsets = []
        if shape == "square":
            for oy in range(-half, size - half):
                for ox in range(-half, size - half):
                    offsets.append((ox, oy))
            return offsets
        radius = size / 2.0
        for oy in range(-size, size + 1):
            for ox in range(-size, size + 1):
                cx = ox + 0.5 if ox >= 0 else ox - 0.5
                cy = oy + 0.5 if oy >= 0 else oy - 0.5
                if cx * cx + cy * cy <= radius * radius:
                    offsets.append((ox, oy))
        return offsets or [(0, 0)]

    def _brush_cells(self, logic_x: int, logic_y: int) -> List[Tuple[int, int]]:
        cs = CoordinateSystem(self.project.canvas)
        out = []
        for ox, oy in self._brush_offsets():
            x = logic_x + ox
            y = logic_y + oy
            if cs.in_logic_bounds(x, y):
                out.append((x, y))
        return out

    def _logic_from_pos(self, pos: QPointF) -> Optional[Tuple[int, int]]:
        n = self.project.canvas.grid_n
        size = self.view.zoom
        if size <= 0:
            return None
        local_x = pos.x() - self.view.offset_x
        local_y = pos.y() - self.view.offset_y
        if local_x < 0 or local_y < 0:
            return None
        ix = int(local_x // size)
        iy = int(local_y // size)
        if ix < 0 or iy < 0 or ix >= n or iy >= n:
            return None
        cs = CoordinateSystem(self.project.canvas)
        return cs.index_to_logic(ix, iy)

    def _cell_rect(self, logic_x: int, logic_y: int) -> QRectF:
        cs = CoordinateSystem(self.project.canvas)
        ix, iy = cs.logic_to_index(logic_x, logic_y)
        size = self.view.zoom
        return QRectF(self.view.offset_x + ix * size, self.view.offset_y + iy * size, size, size)

    def _cells_to_update_rect(self, cells: Iterable[Tuple[int, int]]) -> Optional[QRect]:
        rect = None
        for x, y in cells:
            cell_rect = self._cell_rect(x, y)
            rect = cell_rect if rect is None else rect.united(cell_rect)
        if rect is None:
            return None
        return rect.adjusted(-3.0, -3.0, 3.0, 3.0).toRect()

    def _apply_cells(self, cells: Iterable[Tuple[int, int]]) -> bool:
        cell_list = list(cells)
        pix_map = self._pixel_map()
        changed = False
        touched = []
        cs = CoordinateSystem(self.project.canvas)
        for x, y in cell_list:
            key = (x, y)
            before = pix_map.get(key)
            if self.view.tool == "eraser":
                if before is not None:
                    pix_map.pop(key, None)
                    ix, iy = cs.logic_to_index(x, y)
                    row = self._pixel_index_rows.get(int(iy))
                    if row is not None:
                        row.pop(int(ix), None)
                        if not row:
                            self._pixel_index_rows.pop(int(iy), None)
                    touched.append(key)
                    changed = True
            else:
                if before is None:
                    new_pixel = PixelData(x=x, y=y, color=self.view.current_color)
                    pix_map[key] = new_pixel
                    ix, iy = cs.logic_to_index(x, y)
                    self._pixel_index_rows.setdefault(int(iy), {})[int(ix)] = new_pixel
                    touched.append(key)
                    changed = True
                elif before.color != self.view.current_color:
                    before.color = self.view.current_color
                    ix, iy = cs.logic_to_index(x, y)
                    self._pixel_index_rows.setdefault(int(iy), {})[int(ix)] = before
                    touched.append(key)
                    changed = True
        if changed:
            self.project.pixels = list(pix_map.values())
            self._mark_board_image_dirty()
            self._set_dirty(True)
            dirty_rect = self._cells_to_update_rect(touched)
            if dirty_rect is not None:
                self.update(dirty_rect)
            else:
                self.update()
        return changed

    def _logic_line_cells(self, start: Tuple[int, int], end: Tuple[int, int]) -> List[Tuple[int, int]]:
        x0, y0 = start
        x1, y1 = end
        dx = x1 - x0
        dy = y1 - y0
        steps = max(abs(dx), abs(dy))
        if steps == 0:
            return [start]
        cells = []
        seen = set()
        for i in range(steps + 1):
            t = float(i) / float(steps)
            x = int(round(x0 + dx * t))
            y = int(round(y0 + dy * t))
            key = (x, y)
            if key not in seen:
                seen.add(key)
                cells.append(key)
        return cells

    def _stroke_cells_between(self, previous_logic: Optional[Tuple[int, int]], logic: Tuple[int, int]) -> List[Tuple[int, int]]:
        if previous_logic is None:
            return self._brush_cells(*logic)
        out = []
        seen = set()
        for base_logic in self._logic_line_cells(previous_logic, logic):
            for cell in self._brush_cells(*base_logic):
                if cell not in seen:
                    seen.add(cell)
                    out.append(cell)
        return out

    def _status_text(self) -> str:
        mode_text = 'Q1' if self.project.canvas.origin_mode == 'first_quadrant' else '4Q'
        if self._hover_logic is None:
            return "Pixels: {0} | Zoom: {1:.1f} | Mode: {2}".format(len(self.project.pixels), self.view.zoom, mode_text)
        x, y = self._hover_logic
        return "({0}, {1})  Pixels: {2}  Zoom: {3:.1f}  Mode: {4}".format(x, y, len(self.project.pixels), self.view.zoom, mode_text)

    def _begin_stroke(self) -> None:
        self._stroke_start_pixels = HistoryService.snapshot_pixels(self.project.pixels)
        self._stroke_changed = False
        self._stroke_last_logic = None

    def _end_stroke(self) -> None:
        if self._stroke_start_pixels is not None and self._stroke_changed:
            self.history.push_snapshot("stroke", self._stroke_start_pixels)
        self._stroke_start_pixels = None
        self._stroke_changed = False
        self._stroke_last_logic = None
