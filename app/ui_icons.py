"""Iconos stroke simples (PhotoImage) al estilo Figma Make."""

from __future__ import annotations

from functools import lru_cache

from PIL import Image, ImageDraw

_CACHE: dict[tuple, object] = {}


def _draw_icon(name: str, size: int, color: str) -> Image.Image:
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    s = size
    m = max(2, s // 12)
    # stroke approx via thicker lines
    w = max(1, s // 14)

    def line(*xy):
        d.line(xy, fill=color, width=w)

    def rect(box, r=2):
        d.rounded_rectangle(box, radius=r, outline=color, width=w)

    if name == "map":
        line((s * 0.2, s * 0.28), (s * 0.4, s * 0.18), (s * 0.65, s * 0.3), (s * 0.82, s * 0.2))
        line((s * 0.2, s * 0.28), (s * 0.2, s * 0.78), (s * 0.4, s * 0.68), (s * 0.4, s * 0.18))
        line((s * 0.4, s * 0.68), (s * 0.65, s * 0.8), (s * 0.65, s * 0.3))
        line((s * 0.65, s * 0.8), (s * 0.82, s * 0.7), (s * 0.82, s * 0.2))
    elif name == "book":
        rect((s * 0.18, s * 0.2, s * 0.48, s * 0.82), 3)
        rect((s * 0.52, s * 0.2, s * 0.82, s * 0.82), 3)
        line((s * 0.5, s * 0.22), (s * 0.5, s * 0.8))
    elif name == "scan":
        line((s * 0.2, s * 0.35), (s * 0.2, s * 0.22), (s * 0.35, s * 0.22))
        line((s * 0.65, s * 0.22), (s * 0.8, s * 0.22), (s * 0.8, s * 0.35))
        line((s * 0.8, s * 0.65), (s * 0.8, s * 0.78), (s * 0.65, s * 0.78))
        line((s * 0.35, s * 0.78), (s * 0.2, s * 0.78), (s * 0.2, s * 0.65))
        line((s * 0.3, s * 0.5), (s * 0.7, s * 0.5))
    elif name == "cpu":
        rect((s * 0.32, s * 0.32, s * 0.68, s * 0.68), 2)
        for x in (0.4, 0.6):
            line((s * x, s * 0.12), (s * x, s * 0.28))
            line((s * x, s * 0.72), (s * x, s * 0.88))
            line((s * 0.12, s * x), (s * 0.28, s * x))
            line((s * 0.72, s * x), (s * 0.88, s * x))
    elif name == "keyboard":
        rect((s * 0.12, s * 0.28, s * 0.88, s * 0.72), 3)
        for i in range(4):
            x = s * (0.22 + i * 0.16)
            d.ellipse((x, s * 0.4, x + m, s * 0.4 + m), fill=color)
            d.ellipse((x, s * 0.55, x + m, s * 0.55 + m), fill=color)
    elif name == "settings":
        d.ellipse((s * 0.38, s * 0.38, s * 0.62, s * 0.62), outline=color, width=w)
        for ang in range(0, 360, 45):
            import math

            r1, r2 = s * 0.28, s * 0.42
            a = math.radians(ang)
            line(
                (s / 2 + r1 * math.cos(a), s / 2 + r1 * math.sin(a)),
                (s / 2 + r2 * math.cos(a), s / 2 + r2 * math.sin(a)),
            )
    elif name == "play":
        d.polygon(
            [(s * 0.32, s * 0.22), (s * 0.78, s * 0.5), (s * 0.32, s * 0.78)],
            outline=color,
            fill=color,
        )
    elif name == "stop":
        rect((s * 0.3, s * 0.3, s * 0.7, s * 0.7), 2)
        d.rounded_rectangle(
            (s * 0.32, s * 0.32, s * 0.68, s * 0.68), radius=2, fill=color
        )
    elif name == "spark":
        d.polygon(
            [
                (s * 0.5, s * 0.12),
                (s * 0.58, s * 0.42),
                (s * 0.88, s * 0.5),
                (s * 0.58, s * 0.58),
                (s * 0.5, s * 0.88),
                (s * 0.42, s * 0.58),
                (s * 0.12, s * 0.5),
                (s * 0.42, s * 0.42),
            ],
            outline=color,
            fill=color,
        )
    elif name == "chevron":
        line((s * 0.32, s * 0.4), (s * 0.5, s * 0.58), (s * 0.68, s * 0.4))
    elif name == "check":
        line((s * 0.22, s * 0.5), (s * 0.42, s * 0.7), (s * 0.78, s * 0.3))
    elif name == "folder":
        line((s * 0.18, s * 0.38), (s * 0.18, s * 0.3), (s * 0.38, s * 0.3), (s * 0.45, s * 0.38))
        rect((s * 0.18, s * 0.38, s * 0.82, s * 0.78), 3)
    else:
        d.ellipse((m, m, s - m, s - m), outline=color, width=w)
    return img


@lru_cache(maxsize=64)
def icon_image(name: str, size: int = 18, color: str = "#d0a35d"):
    """CTkImage cached."""
    import customtkinter as ctk

    key = (name, size, color)
    if key in _CACHE:
        return _CACHE[key]
    pil = _draw_icon(name, size * 2, color)  # 2x for retina-ish
    img = ctk.CTkImage(light_image=pil, dark_image=pil, size=(size, size))
    _CACHE[key] = img
    return img
