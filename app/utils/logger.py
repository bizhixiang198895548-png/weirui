from __future__ import annotations
from typing import Optional

import logging
from pathlib import Path

_LOG_INITIALIZED = False


def setup_logger(log_dir: Optional[Path] = None) -> None:
    global _LOG_INITIALIZED
    if _LOG_INITIALIZED:
        return

    handlers = [logging.StreamHandler()]
    if log_dir is not None:
        log_dir.mkdir(parents=True, exist_ok=True)
        handlers.append(logging.FileHandler(log_dir / "app.log", encoding="utf-8"))

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        handlers=handlers,
    )
    _LOG_INITIALIZED = True


def get_logger(name: str) -> logging.Logger:
    return logging.getLogger(name)
