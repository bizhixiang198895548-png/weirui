from __future__ import annotations
from typing import List, Optional

from dataclasses import dataclass, field

from app.models.pixel_model import PixelData


@dataclass
class HistoryState:
    name: str
    pixels: list[PixelData]


@dataclass
class HistoryService:
    max_states: int = 50
    undo_stack: list[HistoryState] = field(default_factory=list)
    redo_stack: list[HistoryState] = field(default_factory=list)

    def clear(self) -> None:
        self.undo_stack.clear()
        self.redo_stack.clear()

    @staticmethod
    def snapshot_pixels(pixels: list[PixelData]) -> list[PixelData]:
        return [PixelData(x=p.x, y=p.y, color=p.color, layer_id=p.layer_id) for p in pixels]

    def push_snapshot(self, name: str, pixels: list[PixelData]) -> None:
        self.undo_stack.append(HistoryState(name=name, pixels=self.snapshot_pixels(pixels)))
        if len(self.undo_stack) > self.max_states:
            self.undo_stack = self.undo_stack[-self.max_states:]
        self.redo_stack.clear()

    def can_undo(self) -> bool:
        return bool(self.undo_stack)

    def can_redo(self) -> bool:
        return bool(self.redo_stack)

    def undo(self, current_pixels: list[PixelData]) -> Optional[List[PixelData]]:
        if not self.undo_stack:
            return None
        self.redo_stack.append(HistoryState(name='redo', pixels=self.snapshot_pixels(current_pixels)))
        state = self.undo_stack.pop()
        return self.snapshot_pixels(state.pixels)

    def redo(self, current_pixels: list[PixelData]) -> Optional[List[PixelData]]:
        if not self.redo_stack:
            return None
        self.undo_stack.append(HistoryState(name='undo', pixels=self.snapshot_pixels(current_pixels)))
        state = self.redo_stack.pop()
        return self.snapshot_pixels(state.pixels)
