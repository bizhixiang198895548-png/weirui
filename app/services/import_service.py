from __future__ import annotations
from typing import Dict, Union

import csv
from dataclasses import dataclass
from pathlib import Path

from app.constants import SUPPORTED_IMPORT_EXTS
from app.exceptions import ImportDependencyError, ImportFormatError, ImportReadError
from app.models.pixel_model import PixelData

try:  # optional dependency used for xlsx import
    from openpyxl import load_workbook
except Exception:  # pragma: no cover - covered by service error tests
    load_workbook = None


@dataclass
class ImportReport:
    path: str
    count: int
    kind: str
    skipped_invalid: int = 0


@dataclass
class ImportedPixels:
    path: str
    points: list[PixelData]
    report: ImportReport


def _normalize_color(value: str) -> str:
    text = str(value).strip()
    if not text:
        return '#000000'
    if text.startswith('#') and len(text) in {4, 7}:
        return text.lower()
    return text


def _read_text_points(path: Path) -> tuple[list[PixelData], int]:
    points: list[PixelData] = []
    skipped = 0
    try:
        with path.open('r', encoding='utf-8') as f:
            for line in f:
                raw = line.strip()
                if not raw:
                    continue
                parts = raw.replace(',', ' ').split()
                if len(parts) < 3:
                    skipped += 1
                    continue
                try:
                    x = int(parts[0])
                    y = int(parts[1])
                except ValueError:
                    skipped += 1
                    continue
                color = _normalize_color(parts[2])
                points.append(PixelData(x=x, y=y, color=color))
    except OSError as exc:
        raise ImportReadError(f'Unable to read text import file: {path}') from exc
    return points, skipped


def _read_csv_points(path: Path) -> tuple[list[PixelData], int]:
    points: list[PixelData] = []
    skipped = 0
    try:
        with path.open('r', encoding='utf-8', newline='') as f:
            reader = csv.DictReader(f)
            fieldnames = {str(name).strip().lower() for name in (reader.fieldnames or []) if name}
            if not {'x', 'y'}.issubset(fieldnames):
                raise ImportFormatError('CSV import file must include x and y columns.')
            for row in reader:
                try:
                    x = int(row['x'])
                    y = int(row['y'])
                    color = _normalize_color(row.get('color', '#000000'))
                except Exception:
                    skipped += 1
                    continue
                points.append(PixelData(x=x, y=y, color=color))
    except ImportFormatError:
        raise
    except OSError as exc:
        raise ImportReadError(f'Unable to read CSV import file: {path}') from exc
    return points, skipped


def _read_xlsx_points(path: Path) -> tuple[list[PixelData], int]:
    if load_workbook is None:
        raise ImportDependencyError('Excel import requires openpyxl.')
    try:
        wb = load_workbook(path, read_only=True, data_only=True)
    except OSError as exc:
        raise ImportReadError(f'Unable to read Excel import file: {path}') from exc
    except Exception as exc:
        raise ImportFormatError(f'Invalid Excel import file: {path}') from exc

    try:
        ws = wb.active
        rows = ws.iter_rows(values_only=True)
        header = next(rows, None)
        if header is None:
            raise ImportFormatError('Excel import file is empty.')
        header_map = {str(v).strip().lower(): i for i, v in enumerate(header) if v is not None}
        if 'x' not in header_map or 'y' not in header_map:
            raise ImportFormatError('Excel import file must include x and y columns.')
        x_idx = header_map['x']
        y_idx = header_map['y']
        color_idx = header_map.get('color', 2)

        points: list[PixelData] = []
        skipped = 0
        for row in rows:
            if row is None:
                continue
            try:
                x = int(row[x_idx])
                y = int(row[y_idx])
                color = _normalize_color(row[color_idx] if color_idx < len(row) else '#000000')
            except Exception:
                skipped += 1
                continue
            points.append(PixelData(x=x, y=y, color=color))
        return points, skipped
    finally:
        wb.close()


def load_points(path: Union[str, Path], progress_cb=None) -> ImportedPixels:
    p = Path(path)
    if not p.exists():
        raise ImportReadError(f'Import file not found: {p}')
    if not p.is_file():
        raise ImportReadError(f'Import path is not a file: {p}')

    ext = p.suffix.lower()
    if ext not in SUPPORTED_IMPORT_EXTS:
        raise ImportFormatError(f'Unsupported import extension: {ext}')

    if progress_cb:
        progress_cb('reading', 0, 1)

    if ext == '.txt':
        points, skipped = _read_text_points(p)
        kind = 'text'
    elif ext == '.csv':
        points, skipped = _read_csv_points(p)
        kind = 'csv'
    else:
        points, skipped = _read_xlsx_points(p)
        kind = 'excel'

    if progress_cb:
        progress_cb('done', len(points), max(1, len(points)))

    report = ImportReport(path=str(p), count=len(points), kind=kind, skipped_invalid=skipped)
    return ImportedPixels(path=str(p), points=points, report=report)
