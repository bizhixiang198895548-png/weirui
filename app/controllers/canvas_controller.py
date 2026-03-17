from __future__ import annotations


class CanvasController:
    """Encapsulates canvas-oriented document operations."""

    def __init__(self, window) -> None:
        self.window = window

    def clear_canvas(self) -> bool:
        if not self.window.project.pixels:
            return False
        self.window.canvas.history.push_snapshot('clear-canvas', self.window.canvas.export_pixels())
        self.window.canvas.load_pixels([], mark_dirty=True, reset_history=False)
        return True

    def resize_canvas(self, quadrant_size: int) -> int:
        return self.window.canvas.resize_canvas(quadrant_size)

    def set_origin_mode(self, origin_mode: str) -> int:
        return self.window.canvas.set_origin_mode(origin_mode)


__all__ = ["CanvasController"]
