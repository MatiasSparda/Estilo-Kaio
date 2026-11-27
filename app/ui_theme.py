"""Tokens visuales Estilo Kaio — Figma Make (ink / ámbar)."""

from __future__ import annotations

from pathlib import Path

_ASSETS = Path(__file__).resolve().parent / "assets"
_FONTS = _ASSETS / "fonts"

# Paleta Figma
BG = "#0e1418"
SURFACE = "#172026"
SURFACE_2 = "#1d282e"
SURFACE_3 = "#242f35"
HEADER_TOP = "#1b2429"
HEADER_BOT = "#171f24"
STRIP = "#121b20"
BORDER = "#344148"
BORDER_SOFT = "#29353b"
TEXT = "#e8e3d7"
TEXT_BRAND = "#eee4d0"
TEXT_MUTED = "#9ca6a5"
ACCENT = "#d0a35d"
ACCENT_STRONG = "#e0b870"
ACCENT_INK = "#211a10"
ACCENT_BORDER = "#806b46"
SUCCESS = "#78a179"
SUCCESS_BG = "#1d2b21"
SUCCESS_BORDER = "#425b45"
DANGER = "#c7685b"
DANGER_HOVER = "#b85a4e"
DANGER_SOFT = "#d68a81"
SECONDARY = "#252f34"
SECONDARY_HOVER = "#303b41"
PRIMARY = ACCENT
PRIMARY_HOVER = ACCENT_STRONG
WARNING = "#e0b870"

# Alias legacy
PAD = 12
PAD_SM = 8
PAD_LG = 16
PAD_FRAME = 24
PAD_GROUP = 16
RADIUS = 9
RADIUS_SM = 7
WINDOW_DEFAULT = "960x720"
WINDOW_COMPACT = "860x640"
WINDOW_MIN = (860, 640)

MOONLIT = _ASSETS / "moonlit-pass.jpg"


def _font_path(*names: str) -> str | None:
    for name in names:
        p = _FONTS / name
        if p.is_file():
            return str(p)
    return None


def register_fonts() -> None:
    """Registra TTF privados (Windows) para Marcellus / DM Sans."""
    import os
    import sys

    fonts = [
        _FONTS / "Marcellus-Regular.ttf",
        _FONTS / "DMSans-Regular.ttf",
        _FONTS / "DMSans-Medium.ttf",
        _FONTS / "DMSans-SemiBold.ttf",
    ]
    if os.name == "nt":
        try:
            import ctypes

            FR_PRIVATE = 0x10
            for f in fonts:
                if f.is_file():
                    ctypes.windll.gdi32.AddFontResourceExW(str(f), FR_PRIVATE, 0)
        except Exception:
            pass
    elif sys.platform == "darwin":
        # macOS: CTk usa family name si el font está en el bundle path; no-op seguro
        pass


def font_brand(size: int = 29):
    import customtkinter as ctk

    path = _font_path("Marcellus-Regular.ttf")
    if path:
        return ctk.CTkFont(family="Marcellus", size=size, weight="normal")
    return ctk.CTkFont(family="Georgia", size=size, weight="normal")


def font_ui(size: int = 12, weight: str = "normal"):
    import customtkinter as ctk

    path = _font_path("DMSans-Regular.ttf", "DMSans-Medium.ttf")
    family = "DM Sans" if path else "Segoe UI"
    return ctk.CTkFont(family=family, size=size, weight=weight)


def font_ui_bold(size: int = 12):
    return font_ui(size, "bold")
