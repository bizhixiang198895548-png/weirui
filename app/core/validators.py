from __future__ import annotations

from app.core.coordinate_system import CoordinateSystem
from app.exceptions import ValidationError
from app.models.canvas_model import CanvasData
from app.models.project_model import ProjectData


def validate_canvas(canvas: CanvasData) -> None:
    if canvas.quadrant_size <= 0:
        raise ValidationError("quadrant_size must be > 0")
    if canvas.origin_mode not in {"center", "first_quadrant"}:
        raise ValidationError("unsupported origin_mode")
    expected = CanvasData.grid_size_for_mode(canvas.quadrant_size, canvas.origin_mode)
    if canvas.grid_n != expected:
        raise ValidationError(f"grid_n must equal {expected} for origin_mode={canvas.origin_mode}")


def validate_project(project: ProjectData) -> None:
    validate_canvas(project.canvas)
    cs = CoordinateSystem(project.canvas)
    for pixel in project.pixels:
        if not isinstance(pixel.color, str) or not pixel.color:
            raise ValidationError("pixel color must be a non-empty string")
        if not cs.in_logic_bounds(int(pixel.x), int(pixel.y)):
            raise ValidationError(f"pixel ({pixel.x}, {pixel.y}) is outside canvas bounds")
