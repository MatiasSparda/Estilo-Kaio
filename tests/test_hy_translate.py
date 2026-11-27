"""Hy-MT2 draft via Ollama (mocks HTTP)."""

from __future__ import annotations

import sys
from pathlib import Path
from unittest.mock import patch

_ROOT = Path(__file__).resolve().parents[1]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

import app.hy_translate as hy


def test_build_user_prompt_spanish():
    p = hy.build_user_prompt("Press E", "es")
    assert "Spanish" in p
    assert "Press E" in p
    assert "only output the translated result" in p.lower()


def test_translate_text_uses_ollama_chat():
    fake = {
        "message": {"role": "assistant", "content": "Presiona E"},
        "done": True,
    }
    with (
        patch.object(hy, "is_available", return_value=True),
        patch.object(hy, "_ollama_chat", return_value=fake) as chat,
    ):
        out = hy.translate_text("Press E", "en", "es")
    assert out == "Presiona E"
    assert chat.called
    messages = chat.call_args[0][0]
    assert messages[0]["role"] == "user"
    assert "Press E" in messages[0]["content"]


def test_translate_blocks_shape():
    with (
        patch.object(hy, "is_available", return_value=True),
        patch.object(hy, "translate_text", return_value="Hola"),
    ):
        out = hy.translate_blocks([{"text": "Hi", "label": "UI", "x": 1}])
    assert len(out) == 1
    assert out[0]["translated"] == "Hola"
    assert out[0]["source_text"] == "Hi"
    assert out[0]["label"] == "UI"


def test_pipeline_offline_gemma_prefers_hy_draft():
    from app.translation_pipeline import TranslationCallbacks, run_translation

    draft = [{"label": "A", "translated": "Hy", "source_text": "Hi"}]
    final = [{"label": "A", "translated": "Gemma", "source_text": "Hi"}]

    with (
        patch("app.hy_translate.is_available", return_value=True),
        patch("app.hy_translate.translate_blocks", return_value=draft) as hy_blocks,
        patch("app.offline_translate.translate_blocks") as marian,
        patch("app.gemma_translate.is_server_running", return_value=True),
        patch("app.gemma_translate.translate_blocks", return_value=final),
    ):
        drafts: list = []
        finals: list = []
        run_translation(
            [{"text": "Hi"}],
            provider="offline_gemma",
            src="en",
            tgt="es",
            callbacks=TranslationCallbacks(
                on_draft=drafts.append,
                on_final=finals.append,
            ),
        )
    assert drafts == [draft]
    assert finals == [final]
    assert hy_blocks.called
    assert not marian.called


def test_pipeline_offline_gemma_falls_back_marian():
    from app.translation_pipeline import TranslationCallbacks, run_translation

    draft = [{"label": "A", "translated": "Marian", "source_text": "Hi"}]
    final = [{"label": "A", "translated": "Gemma", "source_text": "Hi"}]

    with (
        patch("app.hy_translate.is_available", return_value=False),
        patch("app.offline_translate.translate_blocks", return_value=draft) as marian,
        patch("app.gemma_translate.is_server_running", return_value=True),
        patch("app.gemma_translate.translate_blocks", return_value=final),
    ):
        drafts: list = []
        finals: list = []
        run_translation(
            [{"text": "Hi"}],
            provider="offline_gemma",
            src="en",
            tgt="es",
            callbacks=TranslationCallbacks(
                on_draft=drafts.append,
                on_final=finals.append,
            ),
        )
    assert drafts == [draft]
    assert finals == [final]
    assert marian.called


def test_pipeline_offline_prefers_hy():
    from app.translation_pipeline import TranslationCallbacks, run_translation

    out = [{"label": "A", "translated": "Hy", "source_text": "Hi"}]
    with (
        patch("app.hy_translate.is_available", return_value=True),
        patch("app.hy_translate.translate_blocks", return_value=out) as hy_blocks,
        patch("app.offline_translate.translate_blocks") as marian,
    ):
        finals: list = []
        run_translation(
            [{"text": "Hi"}],
            provider="offline",
            src="en",
            tgt="es",
            callbacks=TranslationCallbacks(on_final=finals.append),
        )
    assert finals == [out]
    assert hy_blocks.called
    assert not marian.called


def test_pipeline_offline_falls_back_marian():
    from app.translation_pipeline import TranslationCallbacks, run_translation

    out = [{"label": "A", "translated": "Marian", "source_text": "Hi"}]
    with (
        patch("app.hy_translate.is_available", return_value=False),
        patch("app.offline_translate.translate_blocks", return_value=out) as marian,
    ):
        finals: list = []
        run_translation(
            [{"text": "Hi"}],
            provider="offline",
            src="en",
            tgt="es",
            callbacks=TranslationCallbacks(on_final=finals.append),
        )
    assert finals == [out]
    assert marian.called


if __name__ == "__main__":
    test_build_user_prompt_spanish()
    test_translate_text_uses_ollama_chat()
    test_translate_blocks_shape()
    test_pipeline_offline_gemma_prefers_hy_draft()
    test_pipeline_offline_gemma_falls_back_marian()
    test_pipeline_offline_prefers_hy()
    test_pipeline_offline_falls_back_marian()
    print("ALL TESTS PASSED")
