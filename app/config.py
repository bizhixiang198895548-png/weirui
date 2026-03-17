from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class WindowConfig:
    width: int = 1200
    height: int = 800
    title: str = "WeiRui Painter"


@dataclass
class ExportDefaults:
    scale: int = 32
    bg_color: tuple[int, int, int] = (255, 255, 255)
    out_dir: str = "out"
    basename: str = "pixel_art"


@dataclass
class AppConfig:
    app_version: str = "11.3-dev"
    project_root: Path = field(default_factory=lambda: Path.cwd())
    window: WindowConfig = field(default_factory=WindowConfig)
    export: ExportDefaults = field(default_factory=ExportDefaults)
