"""Agregador del bake-off local LLM (sin llamadas reales)."""

from __future__ import annotations

import importlib.util
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[1]
_SCRIPT = _ROOT / "scripts" / "bench_local_llm.py"


def _load_bench():
    spec = importlib.util.spec_from_file_location("bench_local_llm", _SCRIPT)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_percentile_p50_p95():
    bench = _load_bench()
    vals = [10.0, 20.0, 30.0, 40.0, 50.0]
    assert bench.percentile(vals, 50) == 30.0
    assert bench.percentile(vals, 95) == 50.0


def test_aggregate_case_timings_drops_warmup():
    bench = _load_bench()
    # warmup 99s discarded; measured 1.0, 2.0, 3.0
    row = bench.aggregate_case(
        case_id="t1",
        kind="translate",
        difficulty="easy",
        wall_times_s=[99.0, 1.0, 2.0, 3.0],
        outputs=["a", "b", "c", "d"],
        error=None,
    )
    assert row["p50_s"] == 2.0
    assert row["p95_s"] == 3.0
    assert row["n_runs"] == 3
    assert row["sample_output"] == "d"


def test_speed_gate_vs_baseline():
    bench = _load_bench()
    # Inkling 1.0 vs Gemma 2.0 → 50% faster → pass (>=30%)
    assert bench.speed_gate_pass(candidate_p50=1.0, baseline_p50=2.0) is True
    assert bench.speed_gate_pass(candidate_p50=1.5, baseline_p50=2.0) is False


def test_markdown_report_includes_candidate_and_gate():
    bench = _load_bench()
    report = {
        "candidates": {
            "gemma-litert": {
                "status": "ok",
                "translate_p50_s": 2.0,
                "cases": [
                    {
                        "id": "t1",
                        "kind": "translate",
                        "difficulty": "easy",
                        "p50_s": 2.0,
                        "p95_s": 2.5,
                        "sample_output": "Hola",
                        "error": None,
                    }
                ],
            },
            "inkling-ollama": {
                "status": "ok",
                "translate_p50_s": 1.0,
                "cases": [
                    {
                        "id": "t1",
                        "kind": "translate",
                        "difficulty": "easy",
                        "p50_s": 1.0,
                        "p95_s": 1.2,
                        "sample_output": "Hola mundo",
                        "error": None,
                    }
                ],
            },
        },
        "gates": {
            "inkling-ollama": {
                "speed_vs_gemma": True,
                "baseline": "gemma-litert",
            }
        },
    }
    md = bench.render_markdown(report)
    assert "gemma-litert" in md
    assert "inkling-ollama" in md
    assert "speed" in md.lower()
    assert "Hola mundo" in md


if __name__ == "__main__":
    test_percentile_p50_p95()
    test_aggregate_case_timings_drops_warmup()
    test_speed_gate_vs_baseline()
    test_markdown_report_includes_candidate_and_gate()
    print("ALL TESTS PASSED")
