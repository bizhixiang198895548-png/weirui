from __future__ import annotations
from typing import Optional

from dataclasses import dataclass


@dataclass
class PixelData:
    x: int
    y: int
    color: str
    layer_id: Optional[str] = None
