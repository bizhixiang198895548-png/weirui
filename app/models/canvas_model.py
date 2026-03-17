from __future__ import annotations

from dataclasses import dataclass


@dataclass
class CanvasData:
    quadrant_size: int
    grid_n: int
    origin_mode: str = "center"
    cell_px: int = 20

    @staticmethod
    def grid_size_for_mode(q: int, origin_mode: str = "center") -> int:
        q = max(1, int(q))
        mode = str(origin_mode or "center")
        if mode == "first_quadrant":
            return q + 1
        return q * 2 + 1

    @classmethod
    def from_quadrant_size(cls, q: int, cell_px: int = 20, origin_mode: str = "center") -> "CanvasData":
        return cls(
            quadrant_size=max(1, int(q)),
            grid_n=cls.grid_size_for_mode(q, origin_mode),
            origin_mode=str(origin_mode or "center"),
            cell_px=cell_px,
        )
