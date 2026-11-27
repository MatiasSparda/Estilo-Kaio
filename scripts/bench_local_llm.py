#!/usr/bin/env python3
"""Bake-off local: Gemma LiteRT vs Inkling (LiteRT / llama.cpp / Ollama).

No descarga ni arranca modelos. El operador deja el server HTTP up.
"""

from __future__ import annotations

import argparse
import json
import math
import statistics
import sys
import time
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

_ROOT = Path(__file__).resolve().parents[1]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

DEFAULT_SUITE = _ROOT / "fixtures" / "bench" / "local_llm_suite.json"
LITERT_BASE = "http://127.0.0.1:9379"
OLLAMA_BASE = "http://127.0.0.1:11434"

CANDIDATE_DEFAULTS: dict[str, dict[str, str]] = {
    "gemma-litert": {"base_url": LITERT_BASE, "model": "gemma4-e4b"},
    "inkling-litert": {"base_url": LITERT_BASE, "model": "Inkling-2-Mini"},
    "inkling-llamacpp": {"base_url": "http://127.0.0.1:8080", "model": "inkling-2-mini"},
    "inkling-ollama": {"base_url": OLLAMA_BASE, "model": "inkling-2-mini"},
}

TRANSLATE_TIMEOUT = 120.0
GUIDE_TIMEOUT = 180.0


def percentile(values: list[float], p: float) -> float:
    if not values:
        raise ValueError("percentile: empty values")
    ordered = sorted(values)
    if len(ordered) == 1:
        return float(ordered[0])
    # nearest-rank (ceil) — stable for small N bake-off samples
    rank = max(1, min(len(ordered), math.ceil(p / 100.0 * len(ordered))))
    return float(ordered[rank - 1])


def speed_gate_pass(candidate_p50: float, baseline_p50: float, min_improvement: float = 0.30) -> bool:
    if baseline_p50 <= 0:
        return False
    return candidate_p50 <= baseline_p50 * (1.0 - min_improvement)


def aggregate_case(
    *,
    case_id: str,
    kind: str,
    difficulty: str,
    wall_times_s: list[float],
    outputs: list[str],
    error: str | None,
) -> dict[str, Any]:
    """Primera medición = warmup descartado."""
    measured = wall_times_s[1:] if len(wall_times_s) > 1 else list(wall_times_s)
    sample = ""
    for out in reversed(outputs):
        if (out or "").strip():
            sample = out
            break
    row: dict[str, Any] = {
        "id": case_id,
        "kind": kind,
        "difficulty": difficulty,
        "n_runs": len(measured),
        "sample_output": sample,
        "error": error,
        "p50_s": None,
        "p95_s": None,
    }
    if measured and error is None:
        row["p50_s"] = percentile(measured, 50)
        row["p95_s"] = percentile(measured, 95)
    return row


def render_markdown(report: dict[str, Any]) -> str:
    lines = ["# Local LLM bake-off report", ""]
    cands = report.get("candidates") or {}
    for name, data in cands.items():
        status = data.get("status", "?")
        lines.append(f"## `{name}` — {status}")
        if data.get("skip_reason"):
            lines.append(f"- skip: {data['skip_reason']}")
        tp = data.get("translate_p50_s")
        if tp is not None:
            lines.append(f"- translate p50: **{tp:.3f}s**")
        lines.append("")
        lines.append("| id | kind | diff | p50 | p95 | error |")
        lines.append("|----|------|------|-----|-----|-------|")
        for case in data.get("cases") or []:
            p50 = case.get("p50_s")
            p95 = case.get("p95_s")
            lines.append(
                "| {id} | {kind} | {diff} | {p50} | {p95} | {err} |".format(
                    id=case.get("id"),
                    kind=case.get("kind"),
                    diff=case.get("difficulty"),
                    p50=f"{p50:.3f}" if isinstance(p50, (int, float)) else "—",
                    p95=f"{p95:.3f}" if isinstance(p95, (int, float)) else "—",
                    err=(case.get("error") or "—")[:40],
                )
            )
        lines.append("")
        lines.append("### Sample outputs")
        for case in data.get("cases") or []:
            out = (case.get("sample_output") or "").strip()
            if not out:
                continue
            lines.append(f"**{case.get('id')}**")
            lines.append("")
            lines.append("```")
            lines.append(out[:2000])
            lines.append("```")
            lines.append("")

    gates = report.get("gates") or {}
    if gates:
        lines.append("## Speed gates (≥30% faster than Gemma translate p50)")
        lines.append("")
        for name, g in gates.items():
            ok = g.get("speed_vs_gemma")
            mark = "PASS" if ok else "FAIL"
            lines.append(f"- `{name}` speed: **{mark}** (baseline `{g.get('baseline')}`)")
        lines.append("")
        lines.append(
            "Quality is human-scored (0–2). Gate: mean ≥1.5 and no zeros on easy translate items."
        )
    return "\n".join(lines).rstrip() + "\n"


def _http_json(
    method: str,
    url: str,
    payload: dict | None = None,
    *,
    timeout: float = 30.0,
) -> dict[str, Any]:
    data = None
    headers = {"Accept": "application/json"}
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        headers["Content-Type"] = "application/json"
    req = Request(url, data=data, headers=headers, method=method)
    with urlopen(req, timeout=timeout) as resp:
        body = resp.read().decode("utf-8", errors="replace")
    if not body.strip():
        return {}
    return json.loads(body)


def probe_candidate(base_url: str, model: str, *, timeout: float = 8.0) -> str | None:
    """Return skip reason or None if usable."""
    base = base_url.rstrip("/")
    try:
        models = _http_json("GET", f"{base}/v1/models", timeout=timeout)
    except (URLError, HTTPError, TimeoutError, OSError, json.JSONDecodeError) as exc:
        # Ollama also exposes /api/tags
        try:
            tags = _http_json("GET", f"{base}/api/tags", timeout=timeout)
            names = [m.get("name", "") for m in (tags.get("models") or [])]
            if any(model in n or n.startswith(model) for n in names):
                return None
            if names:
                return f"model '{model}' not in ollama tags ({len(names)} models)"
            return f"unreachable: {exc}"
        except (URLError, HTTPError, TimeoutError, OSError, json.JSONDecodeError) as exc2:
            return f"unreachable: {exc2}"
    data = models.get("data") or models.get("models") or []
    ids: list[str] = []
    for item in data:
        if isinstance(item, dict):
            ids.append(str(item.get("id") or item.get("name") or ""))
        elif isinstance(item, str):
            ids.append(item)
    if not ids:
        return None  # some servers omit list; try chat anyway
    if any(model == i or model in i or i.startswith(model) for i in ids):
        return None
    return f"model '{model}' not listed ({ids[:5]})"


def build_chat_messages(case: dict[str, Any]) -> list[dict[str, str]]:
    kind = case.get("kind") or "translate"
    if kind == "translate":
        from app.gemma_translate import build_system_prompt, build_translate_prompt

        source = case.get("source_lang") or "en"
        target = case.get("target_lang") or "es"
        text = case.get("text") or ""
        label = case.get("block_label")
        return [
            {"role": "system", "content": build_system_prompt(source, target)},
            {
                "role": "user",
                "content": build_translate_prompt(
                    text, source, target, block_label=label
                ),
            },
        ]
    # guide
    prompt = case.get("prompt") or ""
    system = case.get("system") or (
        "You help players with game walkthroughs. Be concise and factual."
    )
    return [
        {"role": "system", "content": system},
        {"role": "user", "content": prompt},
    ]


def chat_completion(
    base_url: str,
    model: str,
    messages: list[dict[str, str]],
    *,
    timeout: float,
    reasoning_effort: str | None = None,
    allow_ollama_fallback: bool = False,
) -> tuple[str, dict[str, Any]]:
    base = base_url.rstrip("/")
    payload: dict[str, Any] = {
        "model": model,
        "messages": messages,
        "temperature": 0.12,
        "max_tokens": 1024,
    }
    if reasoning_effort:
        payload["reasoning_effort"] = reasoning_effort
    url = f"{base}/v1/chat/completions"
    try:
        raw = _http_json("POST", url, payload, timeout=timeout)
    except (HTTPError, URLError, TimeoutError, OSError, json.JSONDecodeError):
        if not allow_ollama_fallback:
            raise
        ollama_payload = {
            "model": model,
            "messages": messages,
            "stream": False,
            "options": {"temperature": 0.12, "num_predict": 512},
        }
        raw = _http_json("POST", f"{base}/api/chat", ollama_payload, timeout=timeout)
        text = ((raw.get("message") or {}).get("content")) or ""
        return text.strip(), raw
    choices = raw.get("choices") or []
    if not choices:
        return "", raw
    msg = choices[0].get("message") or {}
    text = (msg.get("content") or "").strip()
    return text, raw


def run_case(
    case: dict[str, Any],
    *,
    base_url: str,
    model: str,
    runs: int,
    reasoning_effort: str | None,
) -> dict[str, Any]:
    kind = case.get("kind") or "translate"
    timeout = TRANSLATE_TIMEOUT if kind == "translate" else GUIDE_TIMEOUT
    messages = build_chat_messages(case)
    times: list[float] = []
    outputs: list[str] = []
    err: str | None = None
    total = max(1, runs) + 1  # +warmup
    ollama_fb = "11434" in base_url or "ollama" in base_url.lower()
    for _i in range(total):
        t0 = time.perf_counter()
        try:
            text, _meta = chat_completion(
                base_url,
                model,
                messages,
                timeout=timeout,
                reasoning_effort=reasoning_effort if kind == "translate" else None,
                allow_ollama_fallback=ollama_fb,
            )
            elapsed = time.perf_counter() - t0
            times.append(elapsed)
            outputs.append(text)
            if not text.strip():
                err = "empty response"
                break
        except Exception as exc:  # noqa: BLE001 — bench must continue
            elapsed = time.perf_counter() - t0
            times.append(elapsed)
            outputs.append("")
            err = str(exc)
            break
    return aggregate_case(
        case_id=str(case.get("id")),
        kind=kind,
        difficulty=str(case.get("difficulty") or "easy"),
        wall_times_s=times,
        outputs=outputs,
        error=err,
    )


def translate_p50(cases: list[dict[str, Any]]) -> float | None:
    vals = [
        c["p50_s"]
        for c in cases
        if c.get("kind") == "translate"
        and isinstance(c.get("p50_s"), (int, float))
        and not c.get("error")
    ]
    if not vals:
        return None
    return float(statistics.median(vals))


def run_candidate(
    name: str,
    suite: dict[str, Any],
    *,
    base_url: str,
    model: str,
    runs: int,
) -> dict[str, Any]:
    skip = probe_candidate(base_url, model)
    if skip:
        return {
            "status": "skipped",
            "skip_reason": skip,
            "base_url": base_url,
            "model": model,
            "cases": [],
            "translate_p50_s": None,
        }
    reasoning = "medium" if "litert" in name or "gemma" in name else None
    case_rows: list[dict[str, Any]] = []
    for case in suite.get("cases") or []:
        cid = case.get("id")
        print(f"   … {cid}", flush=True)
        case_rows.append(
            run_case(
                case,
                base_url=base_url,
                model=model,
                runs=runs,
                reasoning_effort=reasoning,
            )
        )
    return {
        "status": "ok",
        "base_url": base_url,
        "model": model,
        "cases": case_rows,
        "translate_p50_s": translate_p50(case_rows),
    }


def build_report(
    suite: dict[str, Any],
    candidate_results: dict[str, dict[str, Any]],
) -> dict[str, Any]:
    baseline_name = "gemma-litert"
    baseline = candidate_results.get(baseline_name) or {}
    base_p50 = baseline.get("translate_p50_s")
    gates: dict[str, Any] = {}
    if isinstance(base_p50, (int, float)):
        for name, data in candidate_results.items():
            if name == baseline_name:
                continue
            cp = data.get("translate_p50_s")
            if isinstance(cp, (int, float)) and data.get("status") == "ok":
                gates[name] = {
                    "baseline": baseline_name,
                    "speed_vs_gemma": speed_gate_pass(float(cp), float(base_p50)),
                    "candidate_p50_s": cp,
                    "baseline_p50_s": base_p50,
                }
    return {
        "suite_id": suite.get("id"),
        "candidates": candidate_results,
        "gates": gates,
    }


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Bake-off Gemma vs Inkling (phase C)")
    p.add_argument(
        "--candidate",
        action="append",
        dest="candidates",
        choices=sorted(CANDIDATE_DEFAULTS),
        help="Repeatable. Default: gemma-litert only.",
    )
    p.add_argument("--suite", type=Path, default=DEFAULT_SUITE)
    p.add_argument("--runs", type=int, default=3, help="Measured runs after 1 warmup")
    p.add_argument("--out", type=Path, default=None, help="Write JSON report path")
    p.add_argument(
        "--base-url",
        default=None,
        help="Override base URL for non-default (applies to all non-gemma candidates)",
    )
    p.add_argument(
        "--model",
        default=None,
        help="Override model id for candidates other than gemma-litert",
    )
    return p.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    candidates = args.candidates or ["gemma-litert"]
    suite_path = args.suite
    if not suite_path.is_file():
        print(f"ERROR: suite not found: {suite_path}", file=sys.stderr)
        return 2
    suite = json.loads(suite_path.read_text(encoding="utf-8"))
    results: dict[str, dict[str, Any]] = {}
    for name in candidates:
        defaults = dict(CANDIDATE_DEFAULTS[name])
        base_url = defaults["base_url"]
        model = defaults["model"]
        if name != "gemma-litert":
            if args.base_url:
                base_url = args.base_url.rstrip("/")
            if args.model:
                model = args.model
        print(f"== {name} @ {base_url} model={model}", flush=True)
        results[name] = run_candidate(
            name,
            suite,
            base_url=base_url,
            model=model,
            runs=max(1, args.runs),
        )
        status = results[name].get("status")
        if status == "skipped":
            print(f"   skipped: {results[name].get('skip_reason')}", flush=True)
        else:
            print(
                f"   translate_p50={results[name].get('translate_p50_s')}",
                flush=True,
            )

    report = build_report(suite, results)
    md = render_markdown(report)
    print(md)
    out = args.out
    if out is None:
        out = _ROOT / ".scratch" / "bench" / "last_report.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    md_path = out.with_suffix(".md")
    md_path.write_text(md, encoding="utf-8")
    print(f"Wrote {out} and {md_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
