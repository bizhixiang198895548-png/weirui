from __future__ import annotations
from typing import Union

import json
from pathlib import Path

from app.core.compatibility import upgrade_project_version
from app.core.validators import validate_project
from app.exceptions import (
    ProjectCompatibilityError,
    ProjectFormatError,
    ProjectNotFoundError,
    ProjectReadError,
    ProjectWriteError,
    ValidationError,
)
from app.models.project_model import ProjectData
from app.models.canvas_model import CanvasData
from app.utils.json_utils import read_json, write_json


def new_project(quadrant_size: int = 64, cell_px: int = 20, origin_mode: str = 'center') -> ProjectData:
    project = ProjectData()
    project.canvas.quadrant_size = max(1, int(quadrant_size))
    project.canvas.origin_mode = str(origin_mode or 'center')
    project.canvas.grid_n = CanvasData.grid_size_for_mode(project.canvas.quadrant_size, project.canvas.origin_mode)
    project.canvas.cell_px = cell_px
    project.pixels = []
    project.layers = []
    project.metadata = {}
    validate_project(project)
    return project


def open_project(path: Union[str, Path]) -> ProjectData:
    target = Path(path)
    if not target.exists():
        raise ProjectNotFoundError(f'Project file not found: {target}')
    if not target.is_file():
        raise ProjectReadError(f'Project path is not a file: {target}')

    try:
        payload = read_json(target)
    except FileNotFoundError as exc:
        raise ProjectNotFoundError(f'Project file not found: {target}') from exc
    except json.JSONDecodeError as exc:
        raise ProjectReadError(f'Invalid JSON in project file: {target}') from exc
    except OSError as exc:
        raise ProjectReadError(f'Unable to read project file: {target}') from exc

    if not isinstance(payload, dict):
        raise ProjectFormatError('Project payload must be a JSON object at the top level.')

    try:
        upgraded = upgrade_project_version(payload)
    except Exception as exc:
        raise ProjectCompatibilityError(f'Unable to upgrade legacy project payload: {target}') from exc

    try:
        project = ProjectData.from_payload(upgraded)
    except KeyError as exc:
        raise ProjectFormatError(f'Project payload is missing required field: {exc.args[0]}') from exc
    except (TypeError, ValueError) as exc:
        raise ProjectFormatError(f'Project payload contains invalid field types: {target}') from exc

    try:
        validate_project(project)
    except ValidationError:
        raise
    except Exception as exc:
        raise ProjectFormatError(f'Project payload failed validation: {target}') from exc
    return project


def save_project(project: ProjectData, path: Union[str, Path]) -> Path:
    validate_project(project)
    target = Path(path)
    if target.exists() and target.is_dir():
        raise ProjectWriteError(f'Project target is a directory: {target}')
    try:
        write_json(target, project.to_payload())
    except OSError as exc:
        raise ProjectWriteError(f'Unable to save project file: {target}') from exc
    return target


def save_project_as(project: ProjectData, path: Union[str, Path]) -> Path:
    target = Path(path)
    if target.exists() and target.is_dir():
        raise ProjectWriteError(f'Project target is a directory: {target}')
    if target.suffix.lower() != '.json':
        target = target.with_suffix('.json')
    return save_project(project, target)
