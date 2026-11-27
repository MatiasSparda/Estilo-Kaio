# Estilo Kaio — contrato visual (Figma → CTk)

## Dirección

Utility desktop CRPG/cartógrafo nocturno: ink `#0e1418` + ámbar `#d0a35d`. Sin purple-AI, sin dashboard SaaS.

## Shell (orden vertical)

1. Header 92px — brand Marcellus + sesiones
2. Strip IA 42px — estado / Setup / Iniciar / Detener
3. Setup expandible — motor local CPU|GPU (sin marca de modelo en UI)
4. Nav 62px — Guía · Traductor · Atajos
5. Content 2 columnas
6. Status 29px — estado · hotkeys · versión

Ventana default `960×720` (compact `860×640`).

## Naming UI

| UI | Código interno |
|----|----------------|
| Offline | `offline` |
| Offline + IA | `offline_gemma` |
| IA local | `gemma` |
| CPU / GPU | backends LiteRT |

No mostrar nombres de modelo concretos en labels/hints/dialogs de usuario.

## Módulos

- `app/ui_theme.py` — tokens + fonts
- `app/ui_icons.py` — stroke icons
- `app/ui_kit.py` — botones/fields
- `app/ui_shell.py` — header/strip/nav/status
- `app/ui_panels.py` — Guía / Traductor / Atajos

## Feature ↔ panel

| Feature | Panel |
|---------|-------|
| Guía `.txt` + pregunta | Guía (main) |
| Diario OCR Alt+G | Guía (aside) |
| Región diálogo + providers + OCR | Traductor |
| Overlay Layer/Over | Traductor (aside preview) |
| Hotkeys Alt+T/G/X | Atajos + status |
| Setup/Iniciar IA | Strip + Setup |

## Checklist fidelidad

1. Orden shell
2. Paleta + tipografía
3. Strip + Setup
4. Tabs underline accent
5. Guía 2 col
6. Traductor 2 col
7. Status 3 zonas
8. Empty/loading/error sin romper layout

Ref mock: `docs/design/figma-make-ref/`.
