from __future__ import annotations

from datetime import datetime


def now_str(fmt: str = "%Y%m%d_%H%M%S") -> str:
    return datetime.now().strftime(fmt)
