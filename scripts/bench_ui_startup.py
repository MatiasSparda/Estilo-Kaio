"""Feedback loop perf UI: mide init EstiloKaioApp. Objetivo: create_widgets < 2.5s (warm)."""

from __future__ import annotations

import time


def main() -> int:
    t0 = time.perf_counter()
    from app.main import EstiloKaioApp

    t_imp = time.perf_counter() - t0
    t1 = time.perf_counter()
    app = EstiloKaioApp()
    app.update_idletasks()
    t_init = time.perf_counter() - t1
    app.destroy()
    total = time.perf_counter() - t0
    print(f"import_app {t_imp:.3f}s")
    print(f"init_to_idle {t_init:.3f}s")
    print(f"total_wall {total:.3f}s")
    # Gate suave: init UI debe bajar fuerte vs baseline ~6s
    if t_init > 3.5:
        print("FAIL init_to_idle > 3.5s")
        return 1
    print("PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
