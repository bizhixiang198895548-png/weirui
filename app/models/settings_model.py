from __future__ import annotations

from dataclasses import dataclass, field
from typing import List


@dataclass
class SettingsData:
    recent_files: List[str] = field(default_factory=list)
    theme: str = "default"
    language: str = "en"
    autosave: bool = False
    autosave_interval_seconds: int = 60
    last_project_path: str = ""
    last_autosave_path: str = ""
    last_import_dir: str = ""
    last_export_dir: str = ""
    saved_colors: List[str] = field(default_factory=list)
    import_auto_resize: bool = False
    view_rotation_degrees: int = 0
