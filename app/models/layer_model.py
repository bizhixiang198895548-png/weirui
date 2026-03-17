from __future__ import annotations

from dataclasses import dataclass


@dataclass
class LayerData:
    layer_id: str
    name: str
    visible: bool = True
    locked: bool = False
    order: int = 0
