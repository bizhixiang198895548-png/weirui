from __future__ import annotations


def fit_scale(content_w: int, content_h: int, avail_w: int, avail_h: int, min_scale: float = 0.1) -> float:
    if content_w <= 0 or content_h <= 0 or avail_w <= 0 or avail_h <= 0:
        return 1.0
    scale = min(avail_w / content_w, avail_h / content_h)
    return max(min_scale, scale)


def centered_offset(content_w: int, content_h: int, avail_w: int, avail_h: int, scale: float) -> tuple[float, float]:
    sw = content_w * scale
    sh = content_h * scale
    return (avail_w - sw) / 2.0, (avail_h - sh) / 2.0
