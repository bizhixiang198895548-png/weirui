from __future__ import annotations

import sys
from pathlib import Path
from typing import Iterable, Optional, Set

from PySide6.QtCore import QLibraryInfo, QTranslator
from PySide6.QtWidgets import QApplication


def _qt_translations_path() -> Optional[Path]:
    try:
        return Path(QLibraryInfo.path(QLibraryInfo.LibraryPath.TranslationsPath))
    except Exception:
        try:
            return Path(QLibraryInfo.location(QLibraryInfo.TranslationsPath))
        except Exception:
            return None


def _candidate_roots(project_root: Optional[Path]) -> Iterable[Path]:
    seen = set()  # type: Set[str]

    def emit(path: Optional[Path]):
        if path is None:
            return
        key = str(path)
        if key in seen:
            return
        seen.add(key)
        yield path

    for item in emit(_qt_translations_path()):
        yield item

    meipass = getattr(sys, '_MEIPASS', None)
    if meipass:
        base = Path(str(meipass))
        for item in emit(base / 'translations'):
            yield item
        for item in emit(base):
            yield item

    exe_dir = Path(sys.executable).resolve().parent
    for item in emit(exe_dir / 'translations'):
        yield item
    for item in emit(exe_dir):
        yield item

    if project_root is not None:
        root = Path(project_root)
        for item in emit(root / 'translations'):
            yield item
        for item in emit(root):
            yield item


def _normalize_qt_language(language: str) -> str:
    text = str(language or '').strip()
    lowered = text.lower()
    if lowered.startswith('zh'):
        return 'zh_CN'
    return 'en'


def apply_qt_translations(app: QApplication, language: str, project_root: Optional[Path] = None) -> bool:
    attr_name = '_weirui_qt_translator'
    current = getattr(app, attr_name, None)
    if current is not None:
        try:
            app.removeTranslator(current)
        except Exception:
            pass
        setattr(app, attr_name, None)

    normalized = _normalize_qt_language(language)
    if normalized == 'en':
        return True

    translator = QTranslator(app)
    filenames = ['qtbase_zh_CN.qm', 'qt_zh_CN.qm']
    loaded = False
    for root in _candidate_roots(project_root):
        for filename in filenames:
            candidate = root / filename
            if candidate.exists() and translator.load(str(candidate)):
                loaded = True
                break
        if loaded:
            break

    if not loaded:
        return False

    app.installTranslator(translator)
    setattr(app, attr_name, translator)
    return True
