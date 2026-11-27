#!/usr/bin/env python3
"""Bake-off traducción EN→ES: Marian vs Hy-MT2 (Ollama) vs Gemma (LiteRT)."""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path
from typing import Any, Callable
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

_ROOT = Path(__file__).resolve().parents[1]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

import importlib.util

_spec = importlib.util.spec_from_file_location(
    "bench_local_llm", _ROOT / "scripts" / "bench_local_llm.py"
)
assert _spec and _spec.loader
_bench = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_bench)
aggregate_case = _bench.aggregate_case
render_markdown = _bench.render_markdown
speed_gate_pass = _bench.speed_gate_pass
translate_p50 = _bench.translate_p50

DEFAULT_SUITE = _ROOT / "fixtures" / "bench" / "local_llm_suite.json"
LITERT = "http://127.0.0.1:9379"
OLLAMA = "http://127.0.0.1:11434"
HY_MODEL_CANDIDATES = (
    "kaelri/hy-mt2:1.8b-q4_K_M",
    "kaelri/hy-mt2:1.8b",
    "hy-mt2:1.8b-q4_K_M",
    "hy-mt2:latest",
)


def _http_json(url: str, payload: dict | None = None, *, timeout: float = 60.0) -> dict:
    data = None
    headers = {"Accept": "application/json"}
    method = "GET"
    if payload is not None:
        method = "POST"
        data = json.dumps(payload).encode("utf-8")
        headers["Content-Type"] = "application/json"
    req = Request(url, data=data, headers=headers, method=method)
    with urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8", errors="replace") or "{}")


def resolve_hy_model() -> str | None:
    try:
        tags = _http_json(f"{OLLAMA}/api/tags", timeout=5)
    except Exception:
        return None
    names = [m.get("name", "") for m in (tags.get("models") or [])]
    for cand in HY_MODEL_CANDIDATES:
        for n in names:
            if n == cand or cand.lower() in n.lower() or "hy-mt2" in n.lower():
                return n
    return None


def hy_prompt(text: str, target: str = "Spanish") -> str:
    return (
        f"Translate the following text into {target}. "
        "Note that you should only output the translated result without any additional "
        f"explanation:\n{text}"
    )


def translate_marian(text: str) -> str:
    from app.offline_translate import translate_text

    return translate_text(text, "en", "es")


def translate_gemma(text: str, label: str | None) -> str:
    from app.gemma_translate import (
        build_system_prompt,
        build_translate_prompt,
        scrub_translation,
    )

    messages = [
        {"role": "system", "content": build_system_prompt("en", "es")},
        {
            "role": "user",
            "content": build_translate_prompt(text, "en", "es", block_label=label),
        },
    ]
    raw = _http_json(
        f"{LITERT}/v1/chat/completions",
        {
            "model": "gemma4-e4b",
            "messages": messages,
            "temperature": 0.12,
            "max_tokens": 512,
            "reasoning_effort": "medium",
        },
        timeout=120.0,
    )
    content = ((raw.get("choices") or [{}])[0].get("message") or {}).get("content") or ""
    return scrub_translation(content)


def translate_hy(text: str, model: str) -> str:
    messages = [{"role": "user", "content": hy_prompt(text)}]
    try:
        raw = _http_json(
            f"{OLLAMA}/v1/chat/completions",
            {
                "model": model,
                "messages": messages,
                "temperature": 0.7,
                "top_p": 0.6,
                "max_tokens": 512,
            },
            timeout=120.0,
        )
        content = ((raw.get("choices") or [{}])[0].get("message") or {}).get("content")
        if content and str(content).strip():
            return str(content).strip()
    except (HTTPError, URLError, TimeoutError, OSError, json.JSONDecodeError):
        pass
    raw = _http_json(
        f"{OLLAMA}/api/chat",
        {
            "model": model,
            "messages": messages,
            "stream": False,
            "options": {
                "temperature": 0.7,
                "top_p": 0.6,
                "top_k": 20,
                "repeat_penalty": 1.05,
                "num_predict": 512,
            },
        },
        timeout=120.0,
    )
    return ((raw.get("message") or {}).get("content") or "").strip()


def timed_runs(
    fn: Callable[[], str],
    *,
    case: dict[str, Any],
    runs: int,
) -> dict[str, Any]:
    times: list[float] = []
    outputs: list[str] = []
    err: str | None = None
    total = max(1, runs) + 1
    for _ in range(total):
        t0 = time.perf_counter()
        try:
            out = fn()
            times.append(time.perf_counter() - t0)
            outputs.append(out)
            if not (out or "").strip():
                err = "empty response"
                break
        except Exception as exc:  # noqa: BLE001
            times.append(time.perf_counter() - t0)
            outputs.append("")
            err = str(exc)
            break
    return aggregate_case(
        case_id=str(case.get("id")),
        kind="translate",
        difficulty=str(case.get("difficulty") or "easy"),
        wall_times_s=times,
        outputs=outputs,
        error=err,
    )


def run_engine(
    name: str,
    cases: list[dict[str, Any]],
    *,
    runs: int,
    fn_for: Callable[[dict[str, Any]], Callable[[], str]],
    probe: Callable[[], str | None] | None = None,
) -> dict[str, Any]:
    if probe:
        reason = probe()
        if reason:
            return {
                "status": "skipped",
                "skip_reason": reason,
                "cases": [],
                "translate_p50_s": None,
            }
    rows: list[dict[str, Any]] = []
    for case in cases:
        print(f"   … {name} {case.get('id')}", flush=True)
        rows.append(timed_runs(fn_for(case), case=case, runs=runs))
    return {
        "status": "ok",
        "cases": rows,
        "translate_p50_s": translate_p50(rows),
    }


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--suite", type=Path, default=DEFAULT_SUITE)
    p.add_argument("--runs", type=int, default=1)
    p.add_argument(
        "--out",
        type=Path,
        default=_ROOT / ".scratch" / "bench" / "trio_marian_hy_gemma.json",
    )
    p.add_argument("--hy-model", default=None)
    args = p.parse_args(argv)

    suite = json.loads(args.suite.read_text(encoding="utf-8"))
    cases = [c for c in (suite.get("cases") or []) if c.get("kind") == "translate"]
    results: dict[str, Any] = {}

    # Marian
    print("== marian-offline", flush=True)
    try:
        from app.offline_translate import translate_text as _ot

        _ot("hi", "en", "es")
        marian_ok = True
    except Exception as exc:
        marian_ok = False
        results["marian-offline"] = {
            "status": "skipped",
            "skip_reason": str(exc),
            "cases": [],
            "translate_p50_s": None,
        }
    if marian_ok:
        results["marian-offline"] = run_engine(
            "marian",
            cases,
            runs=args.runs,
            fn_for=lambda c: (lambda t=c.get("text") or "": translate_marian(t)),
        )
        print(f"   p50={results['marian-offline'].get('translate_p50_s')}", flush=True)

    # Hy-MT2
    hy_model = args.hy_model or resolve_hy_model()
    print(f"== hy-mt2-ollama model={hy_model}", flush=True)

    def hy_probe() -> str | None:
        if not hy_model:
            return "Hy-MT2 not found in ollama list (pull first)"
        try:
            _http_json(f"{OLLAMA}/api/tags", timeout=3)
        except Exception as exc:
            return f"ollama down: {exc}"
        return None

    results["hy-mt2-ollama"] = run_engine(
        "hy",
        cases,
        runs=args.runs,
        probe=hy_probe,
        fn_for=lambda c: (
            lambda t=c.get("text") or "", m=hy_model: translate_hy(t, m or "")
        ),
    )
    print(f"   p50={results['hy-mt2-ollama'].get('translate_p50_s')}", flush=True)

    # Gemma
    print("== gemma-litert", flush=True)

    def gemma_probe() -> str | None:
        try:
            models = _http_json(f"{LITERT}/v1/models", timeout=3)
            ids = [d.get("id") for d in (models.get("data") or [])]
            if ids and "gemma4-e4b" not in ids:
                return f"gemma4-e4b not listed ({ids})"
        except Exception as exc:
            return f"litert down: {exc}"
        return None

    results["gemma-litert"] = run_engine(
        "gemma",
        cases,
        runs=args.runs,
        probe=gemma_probe,
        fn_for=lambda c: (
            lambda t=c.get("text") or "", lab=c.get("block_label"): translate_gemma(
                t, lab
            )
        ),
    )
    print(f"   p50={results['gemma-litert'].get('translate_p50_s')}", flush=True)

    gemma_p50 = results["gemma-litert"].get("translate_p50_s")
    gates: dict[str, Any] = {}
    if isinstance(gemma_p50, (int, float)):
        for name in ("marian-offline", "hy-mt2-ollama"):
            cp = results[name].get("translate_p50_s")
            if isinstance(cp, (int, float)) and results[name].get("status") == "ok":
                gates[name] = {
                    "baseline": "gemma-litert",
                    "speed_vs_gemma": speed_gate_pass(float(cp), float(gemma_p50)),
                    "candidate_p50_s": cp,
                    "baseline_p50_s": gemma_p50,
                }

    report = {
        "suite_id": suite.get("id"),
        "focus": "translate-only trio Marian/Hy-MT2/Gemma",
        "candidates": results,
        "gates": gates,
    }
    md = render_markdown(report)
    print(md)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    args.out.with_suffix(".md").write_text(md, encoding="utf-8")
    print(f"Wrote {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
