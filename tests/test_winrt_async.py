"""WinRT OCR no debe romper si ya hay un event loop (extract_blocks usa asyncio.run)."""

from __future__ import annotations

import asyncio


def test_run_coro_nested_loop():
    from app.ocr_backends.winrt_backend import run_coro

    async def inner():
        await asyncio.sleep(0)
        return 42

    async def outer():
        # Simula extract_blocks → asyncio.run → recognize_lines → run_coro
        return run_coro(inner())

    assert asyncio.run(outer()) == 42


def test_run_coro_no_loop():
    from app.ocr_backends.winrt_backend import run_coro

    async def inner():
        return 7

    assert run_coro(inner()) == 7


if __name__ == "__main__":
    test_run_coro_no_loop()
    test_run_coro_nested_loop()
    print("ALL TESTS PASSED")
