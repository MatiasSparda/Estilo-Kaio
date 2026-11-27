"""Controles CTk reutilizables (Figma Make → CustomTkinter)."""

from __future__ import annotations

import customtkinter as ctk

from app import ui_theme as T


def accent_button(parent, text: str, command=None, height: int = 36, **kw) -> ctk.CTkButton:
    return ctk.CTkButton(
        parent,
        text=text,
        command=command,
        height=height,
        corner_radius=T.RADIUS,
        fg_color=T.ACCENT,
        hover_color=T.ACCENT_STRONG,
        text_color=T.ACCENT_INK,
        border_width=0,
        font=T.font_ui_bold(12),
        **kw,
    )


def secondary_button(parent, text: str, command=None, height: int = 36, **kw) -> ctk.CTkButton:
    return ctk.CTkButton(
        parent,
        text=text,
        command=command,
        height=height,
        corner_radius=T.RADIUS,
        fg_color=T.SECONDARY,
        hover_color=T.SECONDARY_HOVER,
        text_color=T.TEXT,
        border_width=1,
        border_color=T.BORDER,
        font=T.font_ui(12),
        **kw,
    )


def danger_button(parent, text: str, command=None, height: int = 36, **kw) -> ctk.CTkButton:
    return ctk.CTkButton(
        parent,
        text=text,
        command=command,
        height=height,
        corner_radius=T.RADIUS,
        fg_color=T.DANGER,
        hover_color=T.DANGER_HOVER,
        text_color="#fff8f6",
        font=T.font_ui_bold(12),
        **kw,
    )


def ghost_button(parent, text: str, command=None, height: int = 32, **kw) -> ctk.CTkButton:
    return ctk.CTkButton(
        parent,
        text=text,
        command=command,
        height=height,
        corner_radius=T.RADIUS_SM,
        fg_color="transparent",
        hover_color=T.SURFACE_2,
        text_color=T.TEXT_MUTED,
        border_width=0,
        font=T.font_ui(11),
        **kw,
    )


def soft_entry(parent, **kw) -> ctk.CTkEntry:
    return ctk.CTkEntry(
        parent,
        height=34,
        corner_radius=T.RADIUS_SM,
        fg_color=T.SURFACE_2,
        border_color=T.BORDER,
        border_width=1,
        text_color=T.TEXT,
        font=T.font_ui(12),
        **kw,
    )


def soft_combo(parent, **kw) -> ctk.CTkComboBox:
    return ctk.CTkComboBox(
        parent,
        height=34,
        corner_radius=T.RADIUS_SM,
        fg_color=T.SURFACE_2,
        border_color=T.BORDER,
        button_color=T.SURFACE_3,
        button_hover_color=T.SECONDARY_HOVER,
        dropdown_fg_color=T.SURFACE,
        dropdown_hover_color=T.SURFACE_2,
        text_color=T.TEXT,
        font=T.font_ui(12),
        **kw,
    )

