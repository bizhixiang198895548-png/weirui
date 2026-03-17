from __future__ import annotations

from typing import Dict, List, Optional, Tuple

from PySide6.QtCore import QPoint, Qt, Signal
from PySide6.QtGui import QImage
from PySide6.QtWidgets import QWidget

from app.core.coordinate_system import CoordinateSystem
from app.models.pixel_model import PixelData
from app.models.project_model import ProjectData
from app.services.history_service import HistoryService

from .canvas_events import CanvasEventsMixin
from .canvas_ops import CanvasOpsMixin
from .canvas_render import CanvasRenderMixin
from .canvas_state import CanvasViewState


class PixelCanvasWidget(CanvasEventsMixin, CanvasRenderMixin, CanvasOpsMixin, QWidget):
    statusMessage = Signal(str)
    dirtyChanged = Signal(bool)
    currentColorPicked = Signal(str)

    def __init__(self, project: ProjectData, parent=None) -> None:
        super().__init__(parent)
        self.project = project
        self.history = HistoryService()
        self.view = CanvasViewState(zoom=max(0.05, float(project.canvas.cell_px)))
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.setMouseTracking(True)
        self.setAttribute(Qt.WidgetAttribute.WA_OpaquePaintEvent, True)
        self._mouse_down = False
        self._panning = False
        self._last_pan_pos = QPoint()
        self._hover_logic = None  # type: Optional[Tuple[int, int]]
        self._dirty = False
        self._stroke_start_pixels = None  # type: Optional[List[PixelData]]
        self._stroke_changed = False
        self._stroke_last_logic = None  # type: Optional[Tuple[int, int]]
        self._pixel_lookup = {}  # type: Dict[Tuple[int, int], PixelData]
        self._pixel_index_rows = {}  # type: Dict[int, Dict[int, PixelData]]
        self._last_status_text = ''
        self._board_image = QImage()
        self._board_image_dirty = True
        self._rebuild_pixel_cache()

    def _rebuild_pixel_cache(self) -> None:
        lookup: Dict[Tuple[int, int], PixelData] = {}
        index_rows: Dict[int, Dict[int, PixelData]] = {}
        cs = CoordinateSystem(self.project.canvas)
        for pixel in self.project.pixels:
            key = (int(pixel.x), int(pixel.y))
            lookup[key] = pixel
        for key, pixel in lookup.items():
            try:
                ix, iy = cs.logic_to_index(int(pixel.x), int(pixel.y))
            except Exception:
                continue
            row = index_rows.setdefault(int(iy), {})
            row[int(ix)] = pixel
        self._pixel_lookup = lookup
        self._pixel_index_rows = index_rows
        self.project.pixels = list(lookup.values())
        self._mark_board_image_dirty()

    def _mark_board_image_dirty(self) -> None:
        self._board_image_dirty = True

    def _ensure_board_image(self) -> None:
        n = int(self.project.canvas.grid_n)
        if n <= 0:
            self._board_image = QImage()
            self._board_image_dirty = False
            return
        need_new = (
            self._board_image.isNull()
            or self._board_image.width() != n
            or self._board_image.height() != n
        )
        if not self._board_image_dirty and not need_new:
            return
        image = QImage(n, n, QImage.Format.Format_ARGB32)
        image.fill(Qt.GlobalColor.white)
        for iy, row in self._pixel_index_rows.items():
            if iy < 0 or iy >= n:
                continue
            for ix, pixel in row.items():
                if 0 <= ix < n:
                    image.setPixelColor(int(ix), int(iy), pixel.color)
        self._board_image = image
        self._board_image_dirty = False
