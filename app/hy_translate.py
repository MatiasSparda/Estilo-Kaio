"""Borrador rápido EN→ES vía Hy-MT2 (Ollama). Fallback lo decide el pipeline."""

from __future__ import annotations

import json
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

OLLAMA_HOST = "127.0.0.1"
OLLAMA_PORT = 11434
OLLAMA_BASE = f"http://{OLLAMA_HOST}:{OLLAMA_PORT}"

# Empaquetado Ollama con template Hunyuan correcto (kaelri).
DEFAULT_MODEL = "kaelri/hy-mt2:1.8b-q4_K_M"
MODEL_ALIASES = (
    DEFAULT_MODEL,
    "kaelri/hy-mt2:1.8b",
)

_LANG_FULL = {
    "en": "English",
    "es": "Spanish",
    "ja": "Japanese",
    "ko": "Korean",
    "zh-CN": "Simplified Chinese",
    "zh-TW": "Traditional Chinese",
    "pt": "Portuguese",
    "fr": "French",
    "de": "German",
    "it": "Italian",
    "ru": "Russian",
    "ar": "Arabic",
}

_cached_model: str | None = None
_cached_available: bool | None = None


def _lang_full(code: str) -> str:
    return _LANG_FULL.get((code or "").strip(), code or "Spanish")


def build_user_prompt(text: str, target: str = "es") -> str:
    tgt = _lang_full(target)
    return (
        f"Translate the following text into {tgt}. "
        "Note that you should only output the translated result without any additional "
        f"explanation:\n{(text or '').strip()}"
    )


def _http_json(url: str, payload: dict | None = None, *, timeout: float = 30.0) -> dict:
    data = None
    headers = {"Accept": "application/json"}
    method = "GET"
    if payload is not None:
        method = "POST"
        data = json.dumps(payload).encode("utf-8")
        headers["Content-Type"] = "application/json"
    req = Request(url, data=data, headers=headers, method=method)
    with urlopen(req, timeout=timeout) as resp:
        body = resp.read().decode("utf-8", errors="replace")
    return json.loads(body) if body.strip() else {}


def resolve_model_id() -> str | None:
    global _cached_model
    if _cached_model:
        return _cached_model
    try:
        tags = _http_json(f"{OLLAMA_BASE}/api/tags", timeout=3.0)
    except (URLError, HTTPError, TimeoutError, OSError, json.JSONDecodeError):
        return None
    names = [str(m.get("name") or "") for m in (tags.get("models") or [])]
    for cand in MODEL_ALIASES:
        for n in names:
            if n == cand:
                _cached_model = n
                return n
    for n in names:
        low = n.lower()
        if "hy-mt2" in low or "hy_mt2" in low:
            _cached_model = n
            return n
    return None


def is_available(*, force: bool = False) -> bool:
    """True si Ollama responde y hay un modelo Hy-MT2."""
    global _cached_available
    if not force and _cached_available is not None:
        return _cached_available
    ok = resolve_model_id() is not None
    _cached_available = ok
    return ok


def clear_availability_cache() -> None:
    global _cached_available, _cached_model
    _cached_available = None
    _cached_model = None


def _ollama_chat(
    messages: list[dict[str, str]],
    *,
    model: str | None = None,
    timeout: float = 45.0,
) -> dict[str, Any]:
    mid = model or resolve_model_id()
    if not mid:
        raise RuntimeError("Hy-MT2 no está en Ollama (kaelri/hy-mt2:1.8b-q4_K_M).")
    payload = {
        "model": mid,
        "messages": messages,
        "stream": False,
        "options": {
            "temperature": 0.7,
            "top_p": 0.6,
            "top_k": 20,
            "repeat_penalty": 1.05,
            "num_predict": 512,
        },
    }
    return _http_json(f"{OLLAMA_BASE}/api/chat", payload, timeout=timeout)


def translate_text(
    text: str,
    source: str = "en",
    target: str = "es",
    *,
    timeout: float = 45.0,
) -> str:
    del source  # prompt solo fija el target; Hy es MT multilingüe
    chunk = (text or "").strip()
    if not chunk:
        return ""
    if not is_available():
        raise RuntimeError("Hy-MT2 / Ollama no disponible")
    raw = _ollama_chat(
        [{"role": "user", "content": build_user_prompt(chunk, target)}],
        timeout=timeout,
    )
    content = ((raw.get("message") or {}).get("content") or "").strip()
    if not content:
        raise RuntimeError("Hy-MT2 devolvió vacío")
    return content


def translate_blocks(
    blocks: list,
    source: str = "en",
    target: str = "es",
    *,
    timeout: float = 45.0,
) -> list[dict]:
    normalized: list[tuple[str, str, object]] = []
    for block in blocks or []:
        if hasattr(block, "text"):
            src_text = block.text or ""
            label = getattr(block, "label", "Texto") or "Texto"
        else:
            src_text = (block or {}).get("text") or ""
            label = (block or {}).get("label") or "Texto"
        if src_text.strip():
            normalized.append((src_text, label, block))

    if not normalized:
        return []

    from .ocr_engine import _looks_like_party_roster

    narrative: list[tuple[str, str, object]] = []
    extra: list[tuple[str, str, object]] = []
    for item in normalized:
        src, label, block = item
        if label.startswith("Party") and _looks_like_party_roster(src):
            extra.append(item)
        else:
            narrative.append(item)
    ordered = narrative + extra

    def _geom(block, key: str, default=0.0) -> float:
        if hasattr(block, key):
            return float(getattr(block, key, default) or default)
        return float((block or {}).get(key) or default)

    out: list[dict] = []
    for src_text, label, block in ordered:
        try:
            translated = translate_text(
                src_text, source, target, timeout=timeout
            )
        except Exception as e:
            translated = f"[Error: {e}]"
        out.append(
            {
                "label": label,
                "source_text": src_text,
                "translated": translated,
                "x": _geom(block, "x"),
                "y": _geom(block, "y"),
                "w": _geom(block, "w"),
                "h": _geom(block, "h"),
                "img_w": _geom(block, "img_w"),
                "img_h": _geom(block, "img_h"),
            }
        )
    return out
