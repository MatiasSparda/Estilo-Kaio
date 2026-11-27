"""Shell Figma: header, strip IA, setup, nav, status."""

from __future__ import annotations

import customtkinter as ctk

from app import ui_theme as T
from app.ui_icons import icon_image
from app.ui_kit import (
    accent_button,
    danger_button,
    ghost_button,
    secondary_button,
)


def build_header(app, parent) -> ctk.CTkFrame:
    header = ctk.CTkFrame(parent, height=92, fg_color=T.HEADER_TOP, corner_radius=0)
    header.pack(fill="x")
    header.pack_propagate(False)

    inner = ctk.CTkFrame(header, fg_color="transparent")
    inner.pack(fill="both", expand=True, padx=24)

    brand = ctk.CTkFrame(inner, fg_color="transparent")
    brand.pack(side="left", pady=18)

    mark = ctk.CTkFrame(
        brand,
        width=43,
        height=43,
        corner_radius=22,
        fg_color="#211f1a",
        border_width=1,
        border_color=T.ACCENT_BORDER,
    )
    mark.pack(side="left", padx=(0, 14))
    mark.pack_propagate(False)
    ctk.CTkLabel(mark, text="", image=icon_image("map", 22, T.ACCENT)).place(
        relx=0.5, rely=0.5, anchor="center"
    )

    titles = ctk.CTkFrame(brand, fg_color="transparent")
    titles.pack(side="left")
    ctk.CTkLabel(
        titles,
        text="Estilo Kaio",
        font=T.font_brand(29),
        text_color=T.TEXT_BRAND,
        anchor="w",
    ).pack(anchor="w")
    ctk.CTkLabel(
        titles,
        text="Traducción OCR + guía local",
        font=T.font_ui(12),
        text_color=T.TEXT_MUTED,
        anchor="w",
    ).pack(anchor="w", pady=(4, 0))

    tools = ctk.CTkFrame(inner, fg_color="transparent")
    tools.pack(side="right", anchor="n", pady=8)

    app._compact_btn = ctk.CTkButton(
        tools,
        text="860",
        width=56,
        height=26,
        corner_radius=6,
        fg_color="transparent",
        hover_color=T.SURFACE_2,
        border_width=1,
        border_color=T.BORDER,
        text_color=T.TEXT_MUTED,
        font=T.font_ui(11),
        command=app._toggle_compact_window,
    )
    app._compact_btn.pack(side="left", padx=(0, 10))

    app.create_sessions_section(parent=tools)
    return header


def build_ia_strip(app, parent) -> ctk.CTkFrame:
    strip = ctk.CTkFrame(parent, height=42, fg_color=T.STRIP, corner_radius=0)
    strip.pack(fill="x")
    strip.pack_propagate(False)
    app.gemma_panel = strip  # compat

    left = ctk.CTkFrame(strip, fg_color="transparent")
    left.pack(side="left", padx=20, fill="y")

    app._ia_summary_btn = ctk.CTkButton(
        left,
        text="  IA local",
        image=icon_image("cpu", 16, T.TEXT_MUTED),
        compound="left",
        height=32,
        fg_color="transparent",
        hover_color=T.SURFACE_2,
        text_color="#cdd2cf",
        font=T.font_ui_bold(12),
        command=app._toggle_ia_setup,
        anchor="w",
    )
    app._ia_summary_btn.pack(side="left")

    app._ia_status_pill = ctk.CTkLabel(
        left,
        text="  Detenida  ",
        corner_radius=20,
        fg_color="#232b30",
        text_color="#a9b0af",
        font=T.font_ui(10),
        height=22,
    )
    app._ia_status_pill.pack(side="left", padx=(8, 0))

    app.gemma_status_label = ctk.CTkLabel(
        left,
        text=app._gemma_status_text(),
        font=T.font_ui(11),
        text_color="#6f7c80",
        anchor="w",
    )
    app.gemma_status_label.pack(side="left", padx=(10, 0))

    actions = ctk.CTkFrame(strip, fg_color="transparent")
    actions.pack(side="right", padx=16)

    ctk.CTkButton(
        actions,
        text=" Setup",
        image=icon_image("settings", 14, T.TEXT_MUTED),
        compound="left",
        width=78,
        height=28,
        corner_radius=6,
        fg_color="#1c252a",
        hover_color="#263138",
        border_width=1,
        border_color=T.BORDER,
        text_color="#aeb6b4",
        font=T.font_ui(11),
        command=lambda: app._toggle_ia_setup(force_open=True),
    ).pack(side="left", padx=(0, 6))

    app._ia_start_btn = ctk.CTkButton(
        actions,
        text=" Iniciar",
        image=icon_image("play", 13, T.ACCENT),
        compound="left",
        width=86,
        height=28,
        corner_radius=6,
        fg_color="#1c252a",
        hover_color="#263138",
        border_width=1,
        border_color="#655438",
        text_color="#d8b77e",
        font=T.font_ui(11),
        command=app.start_gemma_quick,
    )
    app._ia_start_btn.pack(side="left", padx=(0, 6))

    app._ia_stop_btn = ctk.CTkButton(
        actions,
        text=" Detener",
        image=icon_image("stop", 13, T.DANGER_SOFT),
        compound="left",
        width=90,
        height=28,
        corner_radius=6,
        fg_color="#1c252a",
        hover_color="#263138",
        border_width=1,
        border_color="#623f3a",
        text_color=T.DANGER_SOFT,
        font=T.font_ui(11),
        command=app.stop_gemma_quick,
    )
    app._ia_stop_btn.pack(side="left")

    return strip


def build_ia_setup(app, parent) -> ctk.CTkFrame:
    setup = ctk.CTkFrame(parent, height=142, fg_color=T.HEADER_TOP, corner_radius=0)
    # hidden until toggled
    app._ia_setup_frame = setup
    app._ia_setup_open = False

    pad = ctk.CTkFrame(setup, fg_color="transparent")
    pad.pack(fill="both", expand=True, padx=24, pady=14)

    left = ctk.CTkFrame(pad, fg_color="transparent")
    left.pack(side="left", fill="both", expand=True, padx=(0, 20))

    ctk.CTkLabel(
        left,
        text="MOTOR LOCAL",
        font=T.font_ui(9),
        text_color=T.ACCENT,
        anchor="w",
    ).pack(anchor="w")
    app._ia_setup_title = ctk.CTkLabel(
        left,
        text="Prepara tu guía local",
        font=T.font_ui(18),
        text_color=T.TEXT,
        anchor="w",
    )
    app._ia_setup_title.pack(anchor="w", pady=(4, 4))
    app._ia_setup_copy = ctk.CTkLabel(
        left,
        text="Descargá el motor local para consultar guías sin salir del juego ni enviar datos.",
        font=T.font_ui(11),
        text_color=T.TEXT_MUTED,
        wraplength=320,
        justify="left",
        anchor="w",
    )
    app._ia_setup_copy.pack(anchor="w")

    right = ctk.CTkFrame(
        pad,
        fg_color="#11191d",
        corner_radius=9,
        border_width=1,
        border_color=T.BORDER_SOFT,
    )
    right.pack(side="left", fill="both", expand=True)

    model_row = ctk.CTkFrame(right, fg_color="transparent")
    model_row.pack(fill="x", padx=12, pady=(11, 4))

    icon_box = ctk.CTkFrame(
        model_row,
        width=36,
        height=36,
        corner_radius=8,
        fg_color="#26271f",
        border_width=1,
        border_color="#514b37",
    )
    icon_box.pack(side="left", padx=(0, 10))
    icon_box.pack_propagate(False)
    ctk.CTkLabel(icon_box, text="", image=icon_image("cpu", 20, T.ACCENT)).place(
        relx=0.5, rely=0.5, anchor="center"
    )

    model_txt = ctk.CTkFrame(model_row, fg_color="transparent")
    model_txt.pack(side="left", fill="x", expand=True)
    ctk.CTkLabel(
        model_txt,
        text="Motor local",
        font=T.font_ui(12),
        text_color=T.TEXT,
        anchor="w",
    ).pack(anchor="w")
    app._ia_model_sub = ctk.CTkLabel(
        model_txt,
        text="Recomendado · listo para instalar",
        font=T.font_ui(10),
        text_color=T.TEXT_MUTED,
        anchor="w",
    )
    app._ia_model_sub.pack(anchor="w")

    app._ia_ready_chip = ctk.CTkLabel(
        model_row,
        text="Sin instalar",
        font=T.font_ui(10),
        text_color="#a59b87",
    )
    app._ia_ready_chip.pack(side="right")

    actions = ctk.CTkFrame(right, fg_color="transparent")
    actions.pack(fill="x", padx=12, pady=(6, 11))

    from app.gemma_translate import BACKEND_LABELS

    app._gemma_backend_label_to_id = {label: key for key, label in BACKEND_LABELS.items()}
    # Labels neutrales UI: CPU / GPU
    ui_backends = {"CPU": "cpu", "GPU": "gpu"}
    app._gemma_backend_label_to_id = ui_backends
    app.gemma_backend_combo = ctk.CTkComboBox(
        actions,
        values=list(ui_backends.keys()),
        width=100,
        height=30,
        command=app.on_gemma_backend_changed,
        fg_color=T.SURFACE_2,
        border_color=T.BORDER,
        button_color=T.SURFACE_3,
        font=T.font_ui(11),
    )
    app.gemma_backend_combo.pack(side="left", padx=(0, 8))

    ghost_button(actions, "Borrar viejos", command=app.purge_gemma_legacy_quick, height=30).pack(
        side="left", padx=(0, 8)
    )
    secondary_button(
        actions, "Instalar y comenzar", command=app.setup_gemma_quick, height=30
    ).pack(side="left", padx=(0, 8))
    accent_button(actions, "Iniciar", command=app.start_gemma_quick, height=30).pack(
        side="left", padx=(0, 8)
    )
    danger_button(actions, "Detener", command=app.stop_gemma_quick, height=30).pack(
        side="left"
    )

    app.auto_start_gemma_var = ctk.BooleanVar(value=app.auto_start_gemma)
    ctk.CTkCheckBox(
        right,
        text="Iniciar IA local al abrir (solo Offline+IA / IA local)",
        variable=app.auto_start_gemma_var,
        command=app.on_auto_start_changed,
        font=T.font_ui(11),
        text_color=T.TEXT_MUTED,
        fg_color=T.ACCENT,
        hover_color=T.ACCENT_STRONG,
        checkmark_color=T.ACCENT_INK,
    ).pack(anchor="w", padx=12, pady=(0, 8))

    return setup


def build_nav(app, parent) -> ctk.CTkFrame:
    nav = ctk.CTkFrame(parent, height=62, fg_color="#141c21", corner_radius=0)
    nav.pack(fill="x")
    nav.pack_propagate(False)

    primary = ctk.CTkFrame(nav, fg_color="transparent")
    primary.pack(side="left", padx=20, pady=(10, 0))

    app._nav_btns = {}
    for key, label, icon in (
        ("guide", "Guía", "book"),
        ("translator", "Traductor", "scan"),
    ):
        btn = ctk.CTkButton(
            primary,
            text=f"  {label}",
            image=icon_image(icon, 16, T.TEXT_MUTED),
            compound="left",
            width=126,
            height=40,
            corner_radius=0,
            fg_color="transparent",
            hover_color="#1a2227",
            text_color="#8f9a9b",
            font=T.font_ui(14),
            command=lambda k=key: app._switch_tab(k),
        )
        btn.pack(side="left", padx=(0, 4))
        # underline
        under = ctk.CTkFrame(btn, height=2, fg_color="transparent")
        under.place(relx=0.1, rely=1.0, relwidth=0.8, anchor="sw")
        app._nav_btns[key] = (btn, under)

    secondary = ctk.CTkFrame(nav, fg_color="transparent")
    secondary.pack(side="right", padx=16, pady=(10, 0))

    for key, label, icon in (
        ("hotkeys", "Atajos", "keyboard"),
        ("settings", "Ajustes", "settings"),
    ):
        btn = ctk.CTkButton(
            secondary,
            text=f" {label}",
            image=icon_image(icon, 15, "#859194"),
            compound="left",
            height=36,
            width=90,
            corner_radius=6,
            fg_color="transparent",
            hover_color="#20292e",
            text_color="#859194",
            font=T.font_ui(11),
            command=(
                (lambda: app._toggle_ia_setup(force_open=True))
                if key == "settings"
                else (lambda k=key: app._switch_tab(k))
            ),
        )
        btn.pack(side="left", padx=2)
        if key == "hotkeys":
            under = ctk.CTkFrame(btn, height=2, fg_color="transparent")
            under.place(relx=0.1, rely=1.0, relwidth=0.8, anchor="sw")
            app._nav_btns[key] = (btn, under)

    return nav


def build_status_bar(app, parent) -> ctk.CTkFrame:
    bar = ctk.CTkFrame(parent, height=29, fg_color=T.SURFACE, corner_radius=0)
    bar.pack(fill="x", side="bottom")
    bar.pack_propagate(False)

    app.status_dot = ctk.CTkLabel(
        bar, text="●", font=T.font_ui(10), text_color=T.SUCCESS, width=16
    )
    app.status_dot.pack(side="left", padx=(14, 0))

    app.status_label = ctk.CTkLabel(
        bar,
        text="Listo",
        font=T.font_ui(11),
        text_color=T.SUCCESS,
        anchor="w",
    )
    app.status_label.pack(side="left", padx=(4, 12))

    app.status_mid_label = ctk.CTkLabel(
        bar,
        text="Alt+G Guía  ·  Alt+T Traducir  ·  Alt+X Overlay",
        font=T.font_ui(10),
        text_color=T.TEXT_MUTED,
    )
    app.status_mid_label.pack(side="left", expand=True)

    app.status_version_label = ctk.CTkLabel(
        bar,
        text="v0.9.4",
        font=T.font_ui(10),
        text_color=T.TEXT_MUTED,
    )
    app.status_version_label.pack(side="right", padx=14)

    return bar
