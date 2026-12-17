"""Subcomando `metrics` — agregados observáveis locais (read-only, stdlib).

Lê o DB de persistência e reporta métricas mínimas de execução:
contagens por status, reexecuções/dedup, e lead time quando disponível.
Sem PII/segredo; sem aprovação de targets/KPIs.
"""

from __future__ import annotations

import argparse
import json
from typing import Any

from ..application.metrics import _duration_ms, _open_db, _parse_iso, collect_metrics
from ..persistence import PersistenceDB  # noqa: F401 - compat/re-export implícito

__all__ = [
    "_build_parser",
    "_duration_ms",
    "_emit",
    "_open_db",
    "_parse_iso",
    "collect_metrics",
    "main",
]


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Reporta métricas observáveis locais do DB (read-only)."
    )
    parser.add_argument("--db", required=True, help="Caminho do SQLite de persistência.")
    parser.add_argument("--json", action="store_true", help="Emite JSON em stdout.")
    return parser


def _emit(result: dict[str, Any], *, as_json: bool) -> None:
    if as_json:
        print(json.dumps(result, ensure_ascii=False, indent=2, default=str))
        return
    totals = result.get("totals", {})
    outcomes = result.get("outcomes", {})
    print("metrics (local, non-approved):")
    print(f"  tasks: {totals.get('tasks')}")
    print(f"  runs_started: {totals.get('runs_started')}")
    print(f"  runs_done: {totals.get('runs_done')}")
    print(f"  deduplicated_runs: {totals.get('deduplicated_runs')}")
    print(f"  reexecution_runs: {totals.get('reexecution_runs')}")
    print(f"  reexecuted_tasks: {totals.get('reexecuted_tasks')}")
    print("  outcomes:")
    for k, v in outcomes.items():
        print(f"    - {k}: {v}")
    lt = result.get("lead_time_ms")
    if isinstance(lt, dict):
        print("  lead_time_ms:")
        print(f"    - count: {lt.get('count')}")
        print(f"    - avg_ms: {lt.get('avg_ms')}")
        print(f"    - min_ms: {lt.get('min_ms')}")
        print(f"    - max_ms: {lt.get('max_ms')}")
    else:
        print("  lead_time_ms: null")


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)
    try:
        with _open_db(args.db) as db:
            result = collect_metrics(db=db)
        _emit(result, as_json=args.json)
        return 0
    except Exception as exc:
        err = {"status": "blocked", "error": str(exc)}
        _emit(err, as_json=args.json)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
