from __future__ import annotations

from pathlib import Path
from typing import List, Optional, Set, Union

from app.i18n import normalize_language
from app.models.settings_model import SettingsData
from app.utils.json_utils import read_json, write_json

DEFAULT_RECENT_LIMIT = 8

PathLike = Union[str, Path]


def normalize_saved_colors(colors: List[str], *, limit: int = 48) -> List[str]:
    seen = set()  # type: Set[str]
    out = []  # type: List[str]
    for raw in colors:
        value = str(raw).strip()
        if not value:
            continue
        if not value.startswith('#'):
            value = '#' + value
        value = value[:7]
        if len(value) != 7:
            continue
        try:
            int(value[1:], 16)
        except ValueError:
            continue
        key = value.lower()
        if key in seen:
            continue
        seen.add(key)
        out.append(value.upper())
        if len(out) >= limit:
            break
    return out


def normalize_recent_files(paths: List[str], *, limit: int = DEFAULT_RECENT_LIMIT) -> List[str]:
    seen = set()  # type: Set[str]
    out = []  # type: List[str]
    for raw in paths:
        text = str(raw).strip()
        if not text:
            continue
        norm = str(Path(text))
        key = norm.lower()
        if key in seen:
            continue
        seen.add(key)
        out.append(norm)
        if len(out) >= limit:
            break
    return out


def push_recent_file(settings: SettingsData, path: PathLike, *, limit: int = DEFAULT_RECENT_LIMIT) -> SettingsData:
    norm = str(Path(path))
    settings.recent_files = normalize_recent_files([norm] + list(settings.recent_files), limit=limit)
    settings.last_project_path = norm
    return settings


def remember_import_dir(settings: SettingsData, path: PathLike) -> SettingsData:
    p = Path(path)
    settings.last_import_dir = str((p if p.is_dir() else p.parent))
    return settings


def import_dir_or_default(settings: SettingsData, fallback: PathLike) -> str:
    candidate = str(settings.last_import_dir).strip()
    return candidate or str(Path(fallback))


def remember_export_dir(settings: SettingsData, path: PathLike) -> SettingsData:
    p = Path(path)
    settings.last_export_dir = str((p if p.is_dir() else p.parent))
    return settings


def export_dir_or_default(settings: SettingsData, fallback: PathLike) -> str:
    candidate = str(settings.last_export_dir).strip()
    return candidate or str(Path(fallback))


def load_settings(path: PathLike) -> SettingsData:
    p = Path(path)
    if not p.exists():
        return SettingsData()
    data = read_json(p)
    return SettingsData(
        recent_files=normalize_recent_files(list(data.get("recent_files", []))),
        theme=str(data.get("theme", "default")),
        language=normalize_language(str(data.get("language", "en"))),
        autosave=bool(data.get("autosave", False)),
        autosave_interval_seconds=max(5, int(data.get("autosave_interval_seconds", 60))),
        last_project_path=str(data.get("last_project_path", "")),
        last_autosave_path=str(data.get("last_autosave_path", "")),
        last_import_dir=str(data.get("last_import_dir", "")),
        last_export_dir=str(data.get("last_export_dir", "")),
        saved_colors=normalize_saved_colors(list(data.get("saved_colors", []))),
        import_auto_resize=bool(data.get("import_auto_resize", False)),
        view_rotation_degrees=int(data.get("view_rotation_degrees", 0)) % 360,
    )


def save_settings(settings: SettingsData, path: PathLike) -> Path:
    target = Path(path)
    write_json(
        target,
        {
            "recent_files": normalize_recent_files(settings.recent_files),
            "theme": settings.theme,
            "language": normalize_language(settings.language),
            "autosave": settings.autosave,
            "autosave_interval_seconds": max(5, int(settings.autosave_interval_seconds)),
            "last_project_path": settings.last_project_path,
            "last_autosave_path": settings.last_autosave_path,
            "last_import_dir": settings.last_import_dir,
            "last_export_dir": settings.last_export_dir,
            "saved_colors": normalize_saved_colors(list(settings.saved_colors)),
            "import_auto_resize": bool(settings.import_auto_resize),
            "view_rotation_degrees": int(settings.view_rotation_degrees) % 360,
        },
    )
    return target
