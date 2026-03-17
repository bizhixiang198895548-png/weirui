from __future__ import annotations

import sys

from app.config import AppConfig
from app.utils.logger import get_logger
from app.utils.path_utils import ensure_runtime_dirs
from app.services.settings_service import load_settings
from app.qt_i18n import apply_qt_translations


def run_application() -> int:
    """Start the formal GUI application.

    This follows the architecture baseline:
    - bootstrap startup ownership lives in app/bootstrap.py
    - main.py stays thin
    - the actual desktop UI lives under app/ui
    """
    ensure_runtime_dirs()
    logger = get_logger(__name__)
    cfg = AppConfig()

    try:
        from PySide6.QtWidgets import QApplication
    except Exception as exc:  # pragma: no cover
        logger.exception("PySide6 import failed.")
        print("PySide6 is required. Install with: pip install pyside6")
        print(f"Import error: {exc}")
        return 1

    from app.ui.main_window.window import MainWindow

    app = QApplication.instance() or QApplication(sys.argv)
    app.setApplicationName(cfg.window.title)
    settings = load_settings(cfg.project_root / '.weirui_settings.json')
    apply_qt_translations(app, settings.language, project_root=cfg.project_root)
    logger.info("Starting structured GUI application.")
    window = MainWindow(cfg)
    window.show()
    return app.exec()
