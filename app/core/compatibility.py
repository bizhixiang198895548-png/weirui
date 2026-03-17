from __future__ import annotations

from copy import deepcopy

from app.constants import CURRENT_PROJECT_VERSION, PROJECT_SCHEMA


def upgrade_project_version(payload: dict) -> dict:
    data = deepcopy(payload)
    version = int(data.get("version", 0) or 0)

    if "schema" not in data:
        data["schema"] = PROJECT_SCHEMA

    if "metadata" not in data or not isinstance(data["metadata"], dict):
        data["metadata"] = {}

    canvas = data.get("canvas")
    if not isinstance(canvas, dict):
        q = int(data.get("Q", 64))
        canvas = {
            "quadrant_size": q,
            "grid_n": q * 2 + 1,
            "origin_mode": "center",
            "cell_px": int(data.get("cell_px", 20)),
        }
        data["canvas"] = canvas

    if "quadrant_size" not in canvas:
        if "grid_n" in canvas:
            canvas["quadrant_size"] = max(0, (int(canvas["grid_n"]) - 1) // 2)
        else:
            canvas["quadrant_size"] = int(data.get("Q", 64))
    if "grid_n" not in canvas:
        canvas["grid_n"] = int(canvas["quadrant_size"]) * 2 + 1
    canvas.setdefault("origin_mode", "center")
    canvas.setdefault("cell_px", int(data.get("cell_px", 20)))

    data["version"] = max(version, CURRENT_PROJECT_VERSION)
    return data
