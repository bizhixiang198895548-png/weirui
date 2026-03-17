from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from app.models.canvas_model import CanvasData
from app.models.layer_model import LayerData
from app.models.pixel_model import PixelData
from app.constants import CURRENT_PROJECT_VERSION, PROJECT_SCHEMA


@dataclass
class ProjectData:
    version: int = CURRENT_PROJECT_VERSION
    schema: str = PROJECT_SCHEMA
    canvas: CanvasData = field(default_factory=lambda: CanvasData.from_quadrant_size(64))
    pixels: list[PixelData] = field(default_factory=list)
    layers: list[LayerData] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_payload(self) -> dict[str, Any]:
        return {
            "version": self.version,
            "schema": self.schema,
            "canvas": {
                "quadrant_size": self.canvas.quadrant_size,
                "grid_n": self.canvas.grid_n,
                "origin_mode": self.canvas.origin_mode,
                "cell_px": self.canvas.cell_px,
            },
            "pixels": [
                {
                    "x": p.x,
                    "y": p.y,
                    "color": p.color,
                    "layer_id": p.layer_id,
                }
                for p in self.pixels
            ],
            "layers": [
                {
                    "layer_id": l.layer_id,
                    "name": l.name,
                    "visible": l.visible,
                    "locked": l.locked,
                    "order": l.order,
                }
                for l in self.layers
            ],
            "metadata": dict(self.metadata),
        }

    @classmethod
    def from_payload(cls, payload: dict[str, Any]) -> "ProjectData":
        canvas_raw = payload.get("canvas", {})
        origin_mode = str(canvas_raw.get("origin_mode", "center"))
        q = int(canvas_raw.get("quadrant_size", max(0, (int(canvas_raw.get("grid_n", 129)) - 1) // 2)))
        canvas = CanvasData(
            quadrant_size=q,
            grid_n=int(canvas_raw.get("grid_n", CanvasData.grid_size_for_mode(q, origin_mode))),
            origin_mode=origin_mode,
            cell_px=int(canvas_raw.get("cell_px", 20)),
        )
        canvas.grid_n = CanvasData.grid_size_for_mode(canvas.quadrant_size, canvas.origin_mode)
        pixels = [
            PixelData(
                x=int(item["x"]),
                y=int(item["y"]),
                color=str(item["color"]),
                layer_id=item.get("layer_id"),
            )
            for item in payload.get("pixels", [])
        ]
        layers = [
            LayerData(
                layer_id=str(item["layer_id"]),
                name=str(item["name"]),
                visible=bool(item.get("visible", True)),
                locked=bool(item.get("locked", False)),
                order=int(item.get("order", 0)),
            )
            for item in payload.get("layers", [])
        ]
        return cls(
            version=int(payload.get("version", CURRENT_PROJECT_VERSION)),
            schema=str(payload.get("schema", PROJECT_SCHEMA)),
            canvas=canvas,
            pixels=pixels,
            layers=layers,
            metadata=dict(payload.get("metadata", {})),
        )
