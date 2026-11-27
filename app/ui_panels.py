"""Paneles Guía / Traductor / Atajos (layout Figma, features reales)."""

from __future__ import annotations

from pathlib import Path

import customtkinter as ctk
from PIL import Image

from app import ui_theme as T
from app.ui_icons import icon_image
from app.ui_kit import accent_button, secondary_button, soft_combo, soft_entry
from app.translator import TRANSLATION_PROVIDERS, TRANSLATOR_LANGUAGES
from app.guide_assistant import ASSISTANT_LANGUAGES


SECTION_AUTO = "Auto (según mi pregunta)"


def _moonlit(size: tuple[int, int]) -> ctk.CTkImage | None:
    path = T.MOONLIT
    if not Path(path).is_file():
        return None
    pil = Image.open(path).convert("RGB")
    return ctk.CTkImage(light_image=pil, dark_image=pil, size=size)


def build_guide_panel(app, parent) -> ctk.CTkFrame:
    root = ctk.CTkFrame(parent, fg_color="transparent")
    root.pack(fill="both", expand=True)

    # 2 columnas vía grid
    root.grid_columnconfigure(0, weight=16)
    root.grid_columnconfigure(1, weight=9)
    root.grid_rowconfigure(0, weight=1)

    main = ctk.CTkScrollableFrame(root, fg_color="transparent")
    main.grid(row=0, column=0, sticky="nsew", padx=(24, 12), pady=18)

    aside = ctk.CTkFrame(root, fg_color="transparent")
    aside.grid(row=0, column=1, sticky="nsew", padx=(0, 24), pady=18)

    # heading
    head = ctk.CTkFrame(main, fg_color="transparent")
    head.pack(fill="x", pady=(0, 12))
    left_h = ctk.CTkFrame(head, fg_color="transparent")
    left_h.pack(side="left")
    ctk.CTkLabel(
        left_h, text="GUÍA ACTIVA", font=T.font_ui(9), text_color=T.ACCENT, anchor="w"
    ).pack(anchor="w")
    ctk.CTkLabel(
        left_h,
        text="Consulta tu aventura",
        font=T.font_ui(18),
        text_color=T.TEXT,
        anchor="w",
    ).pack(anchor="w", pady=(2, 0))
    app.guide_ready_chip = ctk.CTkLabel(
        head,
        text="  sin guía  ",
        corner_radius=10,
        fg_color=T.SURFACE_3,
        text_color=T.TEXT_MUTED,
        font=T.font_ui(9),
    )
    app.guide_ready_chip.pack(side="right")

    # file row
    file_row = ctk.CTkFrame(
        main,
        fg_color=T.SURFACE,
        corner_radius=9,
        border_width=1,
        border_color=T.BORDER_SOFT,
        height=58,
    )
    file_row.pack(fill="x", pady=(0, 10))

    icon_box = ctk.CTkFrame(
        file_row,
        width=36,
        height=36,
        corner_radius=8,
        fg_color="#26271f",
        border_width=1,
        border_color="#514b37",
    )
    icon_box.pack(side="left", padx=12, pady=10)
    icon_box.pack_propagate(False)
    ctk.CTkLabel(icon_box, text="", image=icon_image("book", 20, T.ACCENT)).place(
        relx=0.5, rely=0.5, anchor="center"
    )

    file_txt = ctk.CTkFrame(file_row, fg_color="transparent")
    file_txt.pack(side="left", fill="x", expand=True)
    app.guide_info_label = ctk.CTkLabel(
        file_txt,
        text="Sin guía en esta sesión",
        font=T.font_ui(12),
        text_color=T.TEXT,
        anchor="w",
    )
    app.guide_info_label.pack(anchor="w")
    app.guide_session_hint = ctk.CTkLabel(
        file_txt,
        text="La guía queda en el perfil de la sesión y se recarga al abrir.",
        font=T.font_ui(10),
        text_color=T.TEXT_MUTED,
        anchor="w",
    )
    app.guide_session_hint.pack(anchor="w")

    ctk.CTkButton(
        file_row,
        text="Cambiar",
        width=70,
        height=28,
        fg_color="transparent",
        hover_color=T.SURFACE_2,
        text_color=T.ACCENT,
        font=T.font_ui(10),
        command=app.load_guide_file,
    ).pack(side="right", padx=10)

    # answer area
    answer = ctk.CTkFrame(
        main,
        fg_color="#131b1f",
        corner_radius=8,
        border_width=0,
    )
    answer.pack(fill="x", pady=(4, 10))
    # left accent via thin frame
    accent_bar = ctk.CTkFrame(answer, width=2, fg_color="#806b47", corner_radius=0)
    accent_bar.pack(side="left", fill="y")

    answer_body = ctk.CTkFrame(answer, fg_color="transparent")
    answer_body.pack(side="left", fill="both", expand=True, padx=14, pady=12)

    ctk.CTkLabel(
        answer_body,
        text="ÚLTIMA RESPUESTA",
        font=T.font_ui(9),
        text_color="#7f898b",
        anchor="w",
    ).pack(anchor="w")
    app.guide_answer_question = ctk.CTkLabel(
        answer_body,
        text="Preguntá algo de tu partida…",
        font=T.font_ui_bold(11),
        text_color="#e4d9c5",
        anchor="w",
        wraplength=420,
        justify="left",
    )
    app.guide_answer_question.pack(anchor="w", pady=(4, 2))
    app.guide_answer_box = ctk.CTkTextbox(
        answer_body,
        height=90,
        fg_color="transparent",
        text_color="#b7bcb8",
        border_width=0,
        font=T.font_ui(11),
        activate_scrollbars=True,
    )
    app.guide_answer_box.pack(fill="x")
    app.guide_answer_box.insert(
        "1.0",
        "La respuesta de la IA local aparece acá (y en ventana aparte).",
    )
    app.guide_answer_box.configure(state="disabled")

    # ask box
    ask = ctk.CTkFrame(
        main,
        height=42,
        fg_color=T.SURFACE_2,
        corner_radius=8,
        border_width=1,
        border_color="#455159",
    )
    ask.pack(fill="x", pady=(4, 4))
    ask.pack_propagate(False)

    app.manual_input = ctk.CTkTextbox(
        ask,
        height=36,
        fg_color="transparent",
        border_width=0,
        text_color=T.TEXT,
        font=T.font_ui(11),
        activate_scrollbars=False,
    )
    app.manual_input.pack(side="left", fill="both", expand=True, padx=(8, 0), pady=2)
    app.manual_input.bind("<Control-Return>", lambda e: app.manual_consult())

    ctk.CTkButton(
        ask,
        text="",
        image=icon_image("spark", 16, T.ACCENT_INK),
        width=42,
        height=42,
        corner_radius=0,
        fg_color=T.ACCENT,
        hover_color=T.ACCENT_STRONG,
        command=app.manual_consult,
    ).pack(side="right")

    app.assistant_hotkey_label = ctk.CTkLabel(
        main,
        text=f"Alt+G · diario OCR · Ctrl+Enter pregunta",
        font=T.font_ui(10),
        text_color="#6f7a7c",
        anchor="w",
    )
    app.assistant_hotkey_label.pack(anchor="w", pady=(4, 10))

    # config secundaria (guía/sección/idioma)
    cfg = ctk.CTkFrame(main, fg_color=T.SURFACE, corner_radius=9, border_width=1, border_color=T.BORDER_SOFT)
    cfg.pack(fill="x", pady=(4, 8))

    ctk.CTkLabel(
        cfg, text="Guía y sección", font=T.font_ui_bold(12), text_color=T.TEXT, anchor="w"
    ).pack(anchor="w", padx=12, pady=(10, 6))

    load_row = ctk.CTkFrame(cfg, fg_color="transparent")
    load_row.pack(fill="x", padx=12, pady=2)
    secondary_button(load_row, "Cargar .txt", command=app.load_guide_file, height=30).pack(
        side="left", padx=(0, 6)
    )
    secondary_button(load_row, "Quitar guía", command=app.clear_session_guide, height=30).pack(
        side="left"
    )

    ctk.CTkLabel(
        cfg, text="Importar desde URL", font=T.font_ui(10), text_color=T.TEXT_MUTED, anchor="w"
    ).pack(anchor="w", padx=12, pady=(8, 2))
    app.guide_url_entry = soft_entry(cfg, placeholder_text="https://…")
    app.guide_url_entry.pack(fill="x", padx=12, pady=(0, 4))
    app.import_url_btn = secondary_button(
        cfg, "Importar URL", command=app.import_guide_from_url, height=30
    )
    app.import_url_btn.pack(anchor="w", padx=12, pady=(0, 8))

    sec_row = ctk.CTkFrame(cfg, fg_color="transparent")
    sec_row.pack(fill="x", padx=12, pady=4)
    ctk.CTkLabel(sec_row, text="Sección", font=T.font_ui(11), text_color=T.TEXT_MUTED).pack(
        side="left", padx=(0, 6)
    )
    app.section_combo = soft_combo(sec_row, values=[SECTION_AUTO], width=280)
    app.section_combo.set(SECTION_AUTO)
    app.section_combo.pack(side="left")

    filter_row = ctk.CTkFrame(cfg, fg_color="transparent")
    filter_row.pack(fill="x", padx=12, pady=(0, 4))
    ctk.CTkLabel(filter_row, text="Filtrar", font=T.font_ui(10), text_color=T.TEXT_MUTED).pack(
        side="left", padx=(0, 6)
    )
    app.section_filter_entry = soft_entry(filter_row, width=200, placeholder_text="ej. bosque…")
    app.section_filter_entry.pack(side="left")
    app.section_filter_entry.bind("<KeyRelease>", lambda e: app._refresh_section_combo())

    app.section_warn_label = ctk.CTkLabel(
        cfg, text="", font=T.font_ui(10), text_color=T.WARNING, wraplength=400, justify="left"
    )
    app.section_warn_label.pack(anchor="w", padx=12, pady=(0, 6))

    resp_row = ctk.CTkFrame(cfg, fg_color="transparent")
    resp_row.pack(fill="x", padx=12, pady=(0, 12))
    ctk.CTkLabel(
        resp_row, text="Idioma respuesta", font=T.font_ui(11), text_color=T.TEXT_MUTED
    ).pack(side="left", padx=(0, 6))
    assistant_labels = [f"{v} ({k})" for k, v in ASSISTANT_LANGUAGES.items()]
    app._assistant_label_to_code = {f"{v} ({k})": k for k, v in ASSISTANT_LANGUAGES.items()}
    app.assistant_lang_combo = soft_combo(
        resp_row,
        values=assistant_labels,
        width=180,
        command=app.on_assistant_lang_changed,
    )
    app.assistant_lang_combo.pack(side="left")

    # aside diario
    ctk.CTkLabel(
        aside, text="CONTEXTO VISUAL", font=T.font_ui(9), text_color=T.ACCENT, anchor="w"
    ).pack(anchor="w")
    ctk.CTkLabel(
        aside, text="Diario del juego", font=T.font_ui(16), text_color=T.TEXT, anchor="w"
    ).pack(anchor="w", pady=(2, 10))

    preview = ctk.CTkFrame(
        aside,
        height=158,
        corner_radius=9,
        border_width=1,
        border_color=T.BORDER,
        fg_color=T.SURFACE_2,
    )
    preview.pack(fill="x")
    preview.pack_propagate(False)
    moon = _moonlit((280, 158))
    if moon:
        app._journal_preview_img = moon  # keep ref
        ctk.CTkLabel(preview, text="", image=moon).place(relx=0.5, rely=0.5, anchor="center")
    frame_overlay = ctk.CTkFrame(
        preview,
        height=48,
        fg_color="#2a2418",
        border_width=1,
        border_color=T.ACCENT,
        corner_radius=4,
    )
    frame_overlay.place(relx=0.5, rely=0.72, anchor="center", relwidth=0.85)
    ctk.CTkLabel(
        frame_overlay, text="Área del diario", font=T.font_ui(10), text_color=T.ACCENT
    ).place(relx=0.5, rely=0.5, anchor="center")

    ctk.CTkLabel(
        aside,
        text="La guía lee esta zona para entender tu misión actual.",
        font=T.font_ui(11),
        text_color=T.TEXT_MUTED,
        wraplength=240,
        justify="left",
        anchor="w",
    ).pack(anchor="w", pady=(10, 8))

    secondary_button(
        aside, "  Definir región", command=app.select_journal_region, height=36
    ).pack(fill="x")
    # attach icon after create
    # (secondary_button doesn't take image easily — ok)

    app.journal_info_label = ctk.CTkLabel(
        aside,
        text=app.get_region_text(app.journal_region, "diario"),
        font=T.font_ui(10),
        text_color=T.TEXT_MUTED,
        wraplength=240,
        justify="left",
        anchor="w",
    )
    app.journal_info_label.pack(anchor="w", pady=(8, 0))

    return root


def build_translator_panel(app, parent) -> ctk.CTkFrame:
    root = ctk.CTkFrame(parent, fg_color="transparent")
    root.pack(fill="both", expand=True)
    root.grid_columnconfigure(0, weight=12)
    root.grid_columnconfigure(1, weight=10)
    root.grid_rowconfigure(0, weight=1)

    main = ctk.CTkScrollableFrame(root, fg_color="transparent")
    main.grid(row=0, column=0, sticky="nsew", padx=(24, 10), pady=18)

    aside = ctk.CTkFrame(root, fg_color="transparent")
    aside.grid(row=0, column=1, sticky="nsew", padx=(0, 24), pady=18)

    head = ctk.CTkFrame(main, fg_color="transparent")
    head.pack(fill="x", pady=(0, 12))
    lh = ctk.CTkFrame(head, fg_color="transparent")
    lh.pack(side="left")
    ctk.CTkLabel(
        lh, text="CAPTURA ACTIVA", font=T.font_ui(9), text_color=T.ACCENT, anchor="w"
    ).pack(anchor="w")
    ctk.CTkLabel(
        lh, text="Traducción en pantalla", font=T.font_ui(18), text_color=T.TEXT, anchor="w"
    ).pack(anchor="w", pady=(2, 0))
    ctk.CTkLabel(
        head,
        text="  preparado  ",
        corner_radius=10,
        fg_color="#1d2a22",
        text_color="#96af96",
        font=T.font_ui(9),
    ).pack(side="right")

    grid = ctk.CTkFrame(main, fg_color="transparent")
    grid.pack(fill="x")
    grid.grid_columnconfigure((0, 1), weight=1)

    app._translation_provider_label_to_id = {
        label: key for key, label in TRANSLATION_PROVIDERS.items()
    }
    ctk.CTkLabel(grid, text="Traductor", font=T.font_ui(10), text_color=T.TEXT_MUTED, anchor="w").grid(
        row=0, column=0, sticky="w", padx=(0, 8), pady=(0, 2)
    )
    app.translation_provider_combo = soft_combo(
        grid,
        values=list(app._translation_provider_label_to_id.keys()),
        command=app.on_translation_provider_changed,
    )
    app.translation_provider_combo.grid(row=1, column=0, sticky="ew", padx=(0, 8), pady=(0, 8))

    app._ocr_engine_label_to_id = {
        "OneOCR (recomendado)": "oneocr",
        "RapidOCR (escena/pixel)": "rapidocr",
        "EasyOCR": "easyocr",
        "Windows OCR": "winrt",
    }
    ctk.CTkLabel(grid, text="Motor OCR", font=T.font_ui(10), text_color=T.TEXT_MUTED, anchor="w").grid(
        row=0, column=1, sticky="w", pady=(0, 2)
    )
    app.ocr_engine_combo = soft_combo(
        grid,
        values=list(app._ocr_engine_label_to_id.keys()),
        command=app.on_ocr_engine_changed,
    )
    app.ocr_engine_combo.grid(row=1, column=1, sticky="ew", pady=(0, 8))

    labels = [f"{v} ({k})" for k, v in TRANSLATOR_LANGUAGES.items()]
    app._translator_label_to_code = {f"{v} ({k})": k for k, v in TRANSLATOR_LANGUAGES.items()}

    ctk.CTkLabel(grid, text="De", font=T.font_ui(10), text_color=T.TEXT_MUTED, anchor="w").grid(
        row=2, column=0, sticky="w", padx=(0, 8), pady=(0, 2)
    )
    app.source_combo = soft_combo(
        grid, values=labels, command=app.on_translator_langs_changed
    )
    app.source_combo.grid(row=3, column=0, sticky="ew", padx=(0, 8), pady=(0, 8))

    ctk.CTkLabel(grid, text="A", font=T.font_ui(10), text_color=T.TEXT_MUTED, anchor="w").grid(
        row=2, column=1, sticky="w", pady=(0, 2)
    )
    app.target_combo = soft_combo(
        grid, values=labels, command=app.on_translator_langs_changed
    )
    app.target_combo.grid(row=3, column=1, sticky="ew", pady=(0, 8))

    app.translation_provider_hint = ctk.CTkLabel(
        main,
        text=app._translation_provider_hint_text(),
        font=T.font_ui(10),
        text_color=T.TEXT_MUTED,
        wraplength=420,
        justify="left",
        anchor="w",
    )
    app.translation_provider_hint.pack(anchor="w", pady=(0, 8))

    # Avanzado disclosure
    app._adv_open = False
    app._adv_btn = ctk.CTkButton(
        main,
        text="  Avanzado  ·  Revisión y backends",
        image=icon_image("chevron", 14, T.TEXT_MUTED),
        compound="left",
        height=32,
        fg_color="transparent",
        hover_color=T.SURFACE_2,
        text_color=T.TEXT_MUTED,
        font=T.font_ui(11),
        anchor="w",
        command=app._toggle_translator_advanced,
    )
    app._adv_btn.pack(fill="x", pady=(0, 6))

    app._adv_frame = ctk.CTkFrame(
        main, fg_color=T.SURFACE, corner_radius=8, border_width=1, border_color=T.BORDER_SOFT
    )
    # packed on toggle

    app.ocr_engine_hint = ctk.CTkLabel(
        app._adv_frame,
        text="Diálogo pixel / CRPG: OneOCR. RapidOCR: escenas amplias.",
        font=T.font_ui(10),
        text_color=T.TEXT_MUTED,
        wraplength=400,
        justify="left",
        anchor="w",
    )
    app.ocr_engine_hint.pack(anchor="w", padx=12, pady=(10, 4))
    app.ocr_status_label = ctk.CTkLabel(
        app._adv_frame, text="", font=T.font_ui(11), text_color=T.TEXT_MUTED, wraplength=400, anchor="w"
    )
    app.ocr_status_label.pack(anchor="w", padx=12, pady=(0, 6))

    # capture row
    cap = ctk.CTkFrame(
        main,
        fg_color=T.SURFACE,
        corner_radius=9,
        border_width=1,
        border_color=T.BORDER_SOFT,
        height=64,
    )
    cap.pack(fill="x", pady=(4, 10))
    thumb = ctk.CTkFrame(cap, width=72, height=44, corner_radius=6, fg_color=T.SURFACE_3)
    thumb.pack(side="left", padx=10, pady=10)
    thumb.pack_propagate(False)
    moon_s = _moonlit((72, 44))
    if moon_s:
        app._cap_thumb_img = moon_s
        ctk.CTkLabel(thumb, text="", image=moon_s).place(relx=0.5, rely=0.5, anchor="center")

    cap_txt = ctk.CTkFrame(cap, fg_color="transparent")
    cap_txt.pack(side="left", fill="x", expand=True)
    ctk.CTkLabel(
        cap_txt, text="Región de diálogo", font=T.font_ui(12), text_color=T.TEXT, anchor="w"
    ).pack(anchor="w")
    app.translator_info_label = ctk.CTkLabel(
        cap_txt,
        text=app.get_region_text(app.translator_region, "traductor"),
        font=T.font_ui(10),
        text_color=T.TEXT_MUTED,
        anchor="w",
    )
    app.translator_info_label.pack(anchor="w")

    secondary_button(
        cap, "Definir región", command=app.select_translator_region, height=32
    ).pack(side="right", padx=10)

    action = ctk.CTkFrame(main, fg_color="transparent")
    action.pack(fill="x", pady=(4, 8))
    act_l = ctk.CTkFrame(action, fg_color="transparent")
    act_l.pack(side="left", fill="x", expand=True)
    ctk.CTkLabel(
        act_l, text="Pulsa para capturar y traducir", font=T.font_ui(12), text_color=T.TEXT, anchor="w"
    ).pack(anchor="w")
    app.translator_hotkey_label = ctk.CTkLabel(
        act_l,
        text=f"Atajo: {app.translate_hotkey.upper()}",
        font=T.font_ui(10),
        text_color="#6f7a7c",
        anchor="w",
    )
    app.translator_hotkey_label.pack(anchor="w", pady=(2, 0))
    accent_button(
        action, "Probar traducción", command=app._test_translate_now, height=36
    ).pack(side="right")

    # aside overlay preview
    card = ctk.CTkFrame(
        aside, fg_color=T.SURFACE, corner_radius=9, border_width=1, border_color=T.BORDER
    )
    card.pack(fill="both", expand=True)

    top = ctk.CTkFrame(card, fg_color="transparent")
    top.pack(fill="x", padx=12, pady=(12, 8))
    ctk.CTkLabel(
        top, text="Vista del overlay", font=T.font_ui(12), text_color=T.TEXT, anchor="w"
    ).pack(side="left")

    toggle = ctk.CTkFrame(top, fg_color=T.SURFACE_3, corner_radius=6)
    toggle.pack(side="right")
    app._overlay_layer_btn = ctk.CTkButton(
        toggle,
        text="Layer",
        width=58,
        height=26,
        corner_radius=5,
        fg_color=T.ACCENT,
        hover_color=T.ACCENT_STRONG,
        text_color=T.ACCENT_INK,
        font=T.font_ui(10),
        command=lambda: app._set_overlay_mode_ui("layer"),
    )
    app._overlay_layer_btn.pack(side="left", padx=2, pady=2)
    app._overlay_over_btn = ctk.CTkButton(
        toggle,
        text="Over",
        width=58,
        height=26,
        corner_radius=5,
        fg_color="transparent",
        hover_color=T.SECONDARY_HOVER,
        text_color=T.TEXT_MUTED,
        font=T.font_ui(10),
        command=lambda: app._set_overlay_mode_ui("over"),
    )
    app._overlay_over_btn.pack(side="left", padx=2, pady=2)

    # hidden combo for existing sync code
    app.overlay_mode_combo = soft_combo(
        card, values=["Layer (ventana)", "Over (sobre el juego)"], width=1
    )
    # don't pack — driven by toggle

    preview = ctk.CTkFrame(
        card, height=180, corner_radius=8, fg_color=T.SURFACE_2, border_width=1, border_color=T.BORDER
    )
    preview.pack(fill="x", padx=12, pady=(0, 8))
    preview.pack_propagate(False)
    moon_b = _moonlit((320, 180))
    if moon_b:
        app._overlay_preview_img = moon_b
        ctk.CTkLabel(preview, text="", image=moon_b).place(relx=0.5, rely=0.5, anchor="center")

    app._overlay_preview_caption = ctk.CTkLabel(
        card,
        text="Layer añade una banda legible bajo el juego.",
        font=T.font_ui(11),
        text_color=T.TEXT_MUTED,
        wraplength=280,
        justify="left",
        anchor="w",
    )
    app._overlay_preview_caption.pack(anchor="w", padx=12, pady=(0, 8))

    app.layer_controls_frame = ctk.CTkFrame(card, fg_color="transparent")
    app.layer_controls_frame.pack(fill="x", padx=12, pady=(0, 12))
    accent_button(
        app.layer_controls_frame,
        "Colocar ventana de traducción",
        command=app.place_overlay_position,
        height=34,
    ).pack(fill="x", pady=(0, 4))
    app.overlay_pos_label = ctk.CTkLabel(
        app.layer_controls_frame,
        text=app._overlay_pos_text(),
        font=T.font_ui(10),
        text_color=T.TEXT_MUTED,
        anchor="w",
    )
    app.overlay_pos_label.pack(anchor="w")

    return root


def build_shortcuts_panel(app, parent) -> ctk.CTkFrame:
    root = ctk.CTkFrame(parent, fg_color="transparent")
    root.pack(fill="both", expand=True)
    root.grid_columnconfigure(0, weight=3)
    root.grid_columnconfigure(1, weight=2)

    main = ctk.CTkScrollableFrame(root, fg_color="transparent")
    main.grid(row=0, column=0, sticky="nsew", padx=(24, 12), pady=18)

    aside = ctk.CTkFrame(
        root, fg_color=T.SURFACE, corner_radius=9, border_width=1, border_color=T.BORDER
    )
    aside.grid(row=0, column=1, sticky="nsew", padx=(0, 24), pady=18)

    ctk.CTkLabel(main, text="ATAJOS", font=T.font_ui(9), text_color=T.ACCENT, anchor="w").pack(
        anchor="w"
    )
    ctk.CTkLabel(
        main, text="Controles rápidos", font=T.font_ui(18), text_color=T.TEXT, anchor="w"
    ).pack(anchor="w", pady=(2, 4))
    ctk.CTkLabel(
        main,
        text="Cambiálos si entran en conflicto con tu juego. En Windows son globales.",
        font=T.font_ui(11),
        text_color=T.TEXT_MUTED,
        wraplength=420,
        justify="left",
        anchor="w",
    ).pack(anchor="w", pady=(0, 12))

    def _hk_row(label, attr_name, initial):
        row = ctk.CTkFrame(
            main, fg_color=T.SURFACE, corner_radius=8, border_width=1, border_color=T.BORDER_SOFT
        )
        row.pack(fill="x", pady=4)
        ctk.CTkLabel(row, text=label, font=T.font_ui(12), text_color=T.TEXT).pack(
            side="left", padx=14, pady=10
        )
        entry = soft_entry(row, width=120)
        entry.insert(0, initial)
        entry.pack(side="right", padx=12, pady=8)
        setattr(app, attr_name, entry)

    _hk_row("Traducir región", "translate_hotkey_entry", app.translate_hotkey)
    _hk_row("Abrir guía / diario", "assistant_hotkey_entry", app.assistant_hotkey)
    _hk_row("Ocultar overlay", "stop_overlay_hotkey_entry", app.stop_overlay_hotkey)

    accent_button(
        main, "Aplicar atajos", command=app.apply_hotkeys_from_ui, height=36
    ).pack(anchor="w", pady=(12, 16))

    ctk.CTkLabel(
        main, text="Motor OCR (herramientas)", font=T.font_ui_bold(13), text_color=T.TEXT, anchor="w"
    ).pack(anchor="w", pady=(4, 6))

    ocr_btns = ctk.CTkFrame(main, fg_color="transparent")
    ocr_btns.pack(anchor="w", pady=4)
    secondary_button(ocr_btns, "Actualizar OCR", command=app._refresh_ocr_status, height=30).pack(
        side="left", padx=(0, 6)
    )
    secondary_button(ocr_btns, "Preparar OneOCR", command=app.prepare_oneocr_quick, height=30).pack(
        side="left", padx=(0, 6)
    )
    secondary_button(ocr_btns, "Instalar EasyOCR", command=app.install_easyocr_quick, height=30).pack(
        side="left", padx=(0, 6)
    )
    secondary_button(
        ocr_btns, "Idiomas WinRT", command=app.open_windows_language_settings, height=30
    ).pack(side="left")

    ctk.CTkLabel(
        main,
        text="Correcciones OCR: editá guias/ocr_dic.txt",
        font=T.font_ui(10),
        text_color=T.TEXT_MUTED,
        anchor="w",
    ).pack(anchor="w", pady=(8, 0))

    # aside tokens
    ctk.CTkLabel(
        aside, text="VENTANA", font=T.font_ui(9), text_color=T.ACCENT, anchor="w"
    ).pack(anchor="w", padx=14, pady=(14, 2))
    ctk.CTkLabel(
        aside, text="Espaciado", font=T.font_ui(16), text_color=T.TEXT, anchor="w"
    ).pack(anchor="w", padx=14, pady=(0, 10))
    for k, v in (("Marco", "20–24 px"), ("Grupos", "16 px"), ("Controles", "10 px"), ("Radio", "8–12 px")):
        r = ctk.CTkFrame(aside, fg_color="transparent")
        r.pack(fill="x", padx=14, pady=2)
        ctk.CTkLabel(r, text=k, font=T.font_ui(11), text_color=T.TEXT_MUTED).pack(side="left")
        ctk.CTkLabel(r, text=v, font=T.font_ui(11), text_color=T.TEXT).pack(side="right")

    swatch = ctk.CTkFrame(aside, fg_color="transparent")
    swatch.pack(fill="x", padx=14, pady=(14, 14))
    for color in ("#11171B", "#1A2227", "#344047", "#D0A35D", "#78A179", "#C7685B"):
        ctk.CTkFrame(swatch, width=22, height=22, corner_radius=4, fg_color=color).pack(
            side="left", padx=2
        )

    return root
