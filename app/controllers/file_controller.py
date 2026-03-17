from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from app.models.canvas_model import CanvasData
from app.exceptions import ExportError, ImportErrorBase
from app.services.export_service import export_points, export_png
from app.services.import_service import load_points
from app.services.settings_service import remember_export_dir, remember_import_dir


@dataclass
class ImportApplyResult:
    count: int
    resized: bool = False
    old_quadrant_size: int = 0
    new_quadrant_size: int = 0
    old_origin_mode: str = "center"
    new_origin_mode: str = "center"


class FileController:
    """Handles import/export flows without mixing them into UI layout code."""

    def __init__(self, window) -> None:
        self.window = window

    def import_points(self, path: str | Path, *, snapshot_name: str = 'import', auto_resize: bool = False) -> ImportApplyResult:
        self.window.canvas.history.push_snapshot(snapshot_name, self.window.canvas.export_pixels())
        imported = load_points(path)

        project = self.window.project
        old_q = int(project.canvas.quadrant_size)
        old_mode = str(getattr(project.canvas, 'origin_mode', 'center') or 'center')
        new_q = old_q
        new_mode = old_mode

        if auto_resize and imported.points:
            xs = [int(p.x) for p in imported.points]
            ys = [int(p.y) for p in imported.points]
            if old_mode == 'first_quadrant' and any((x < 0 or y < 0) for x, y in zip(xs, ys)):
                new_mode = 'center'
            if new_mode == 'first_quadrant':
                required_q = max(1, max(xs + ys))
            else:
                required_q = max(1, max(max(abs(x) for x in xs), max(abs(y) for y in ys)))
            new_q = max(old_q, int(required_q))

        if new_mode != old_mode or new_q != old_q:
            project.canvas.origin_mode = new_mode
            project.canvas.quadrant_size = new_q
            project.canvas.grid_n = CanvasData.grid_size_for_mode(new_q, new_mode)
            self.window.canvas.fit_to_view()

        self.window.canvas.load_pixels(imported.points)
        remember_import_dir(self.window.settings, path)
        self.window._save_settings()
        return ImportApplyResult(
            count=imported.report.count,
            resized=(new_q != old_q or new_mode != old_mode),
            old_quadrant_size=old_q,
            new_quadrant_size=new_q,
            old_origin_mode=old_mode,
            new_origin_mode=new_mode,
        )

    def export_points(self, path: str | Path) -> Path:
        export_points(self.window.canvas.export_pixels(), path)
        remember_export_dir(self.window.settings, path)
        self.window._save_settings()
        return Path(path)

    def export_png(self, path: str | Path) -> Path:
        export_png(self.window.project, path)
        remember_export_dir(self.window.settings, path)
        self.window._save_settings()
        return Path(path)


__all__ = ["FileController", "ImportApplyResult", "ExportError", "ImportErrorBase"]
