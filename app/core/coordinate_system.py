from __future__ import annotations

from dataclasses import dataclass

from app.models.canvas_model import CanvasData


@dataclass
class CoordinateSystem:
    canvas: CanvasData

    @property
    def q(self) -> int:
        return self.canvas.quadrant_size

    @property
    def origin_mode(self) -> str:
        mode = str(getattr(self.canvas, 'origin_mode', 'center') or 'center')
        return mode if mode in {'center', 'first_quadrant'} else 'center'

    def logic_to_index(self, x: int, y: int) -> tuple[int, int]:
        if self.origin_mode == 'first_quadrant':
            ix = x
            iy = self.q - y
            return ix, iy
        ix = x + self.q
        iy = self.q - y
        return ix, iy

    def index_to_logic(self, ix: int, iy: int) -> tuple[int, int]:
        if self.origin_mode == 'first_quadrant':
            x = ix
            y = self.q - iy
            return x, y
        x = ix - self.q
        y = self.q - iy
        return x, y

    def in_logic_bounds(self, x: int, y: int) -> bool:
        if self.origin_mode == 'first_quadrant':
            return 0 <= x <= self.q and 0 <= y <= self.q
        return -self.q <= x <= self.q and -self.q <= y <= self.q
