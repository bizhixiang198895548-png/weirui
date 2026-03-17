from __future__ import annotations

from dataclasses import dataclass


@dataclass
class CanvasViewState:
    zoom: float = 20.0
    offset_x: float = 24.0
    offset_y: float = 24.0
    brush_shape: str = "point"
    brush_size: int = 1
    tool: str = "brush"
    current_color: str = "#000000"
    show_grid: bool = True
    show_axes: bool = True
