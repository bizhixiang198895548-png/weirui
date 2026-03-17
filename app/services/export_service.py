from __future__ import annotations
from typing import Union

import csv
from pathlib import Path

from openpyxl import Workbook

from app.constants import SUPPORTED_EXPORT_DATA_EXTS
from app.core.coordinate_system import CoordinateSystem
from app.exceptions import ExportDependencyError, ExportError, ExportWriteError
from app.models.pixel_model import PixelData
from app.models.project_model import ProjectData


def export_points(points: list[PixelData], path: Union[str, Path]) -> Path:
    target = Path(path)
    ext = target.suffix.lower()
    if ext not in SUPPORTED_EXPORT_DATA_EXTS:
        raise ExportError(f'Unsupported export extension: {target.suffix or "<none>"}')
    try:
        target.parent.mkdir(parents=True, exist_ok=True)
        if ext == '.txt':
            with target.open('w', encoding='utf-8', newline='') as f:
                for p in points:
                    f.write(f'{p.x} {p.y} {p.color}\n')
        elif ext == '.csv':
            with target.open('w', encoding='utf-8', newline='') as f:
                writer = csv.writer(f)
                writer.writerow(['x', 'y', 'color'])
                for p in points:
                    writer.writerow([p.x, p.y, p.color])
        elif ext == '.xlsx':
            wb = Workbook()
            ws = wb.active
            ws.title = 'pixels'
            ws.append(['x', 'y', 'color'])
            for p in points:
                ws.append([p.x, p.y, p.color])
            wb.save(target)
    except OSError as exc:
        raise ExportWriteError(f'Failed to write export file: {target}') from exc
    except Exception as exc:
        raise ExportError(f'Unexpected export failure: {target}') from exc
    return target


def export_png(project: ProjectData, path: Union[str, Path], bg_color: str = '#ffffff') -> Path:
    try:
        from PySide6.QtGui import QColor, QImage
    except Exception as exc:  # pragma: no cover
        raise ExportDependencyError('PySide6 is required for PNG export. Install with: pip install pyside6') from exc

    target = Path(path)
    try:
        target.parent.mkdir(parents=True, exist_ok=True)
        n = project.canvas.grid_n
        cell_px = max(1, int(project.canvas.cell_px))
        image = QImage(n * cell_px, n * cell_px, QImage.Format.Format_ARGB32)
        image.fill(QColor(bg_color))

        cs = CoordinateSystem(project.canvas)
        for pix in project.pixels:
            ix, iy = cs.logic_to_index(pix.x, pix.y)
            color = QColor(pix.color)
            for yy in range(iy * cell_px, (iy + 1) * cell_px):
                for xx in range(ix * cell_px, (ix + 1) * cell_px):
                    image.setPixelColor(xx, yy, color)

        if not image.save(str(target)):
            raise ExportWriteError(f'PNG encoder returned failure for target: {target}')
    except ExportWriteError:
        raise
    except OSError as exc:
        raise ExportWriteError(f'Failed to write PNG file: {target}') from exc
    except Exception as exc:
        raise ExportError(f'Unexpected PNG export failure: {target}') from exc
    return target
