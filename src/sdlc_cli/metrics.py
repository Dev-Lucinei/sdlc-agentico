"""Subcomando `metrics` — agregados observáveis locais (read-only, stdlib).

Lê o DB de persistência e reporta métricas mínimas de execução:
contagens por status, reexecuções/dedup, e lead time quando disponível.
Sem PII/segredo; sem aprovação de targets/KPIs.
"""

from __future__ import annotations

import argparse
import json
from datetime import datetime
from pathlib import Path
from typing import Any

from src.persistence import PersistenceDB


def _parse_iso(ts: Any) -> datetime | None:
    if not isinstance(ts, str) or not ts.strip():
        return None
    s = ts.strip()
    if s.endswith("Z"):
        s = s[:-1] + "+00:00"
    try:
        return datetime.fromisoformat(s)
    except ValueError:
        return None


def _duration_ms(start: Any, end: Any) -> int | None:
    dt0 = _parse_iso(start)
    dt1 = _parse_iso(end)
    if dt0 is None or dt1 is None:
        return None
    delta = int((dt1 - dt0).total_seconds() * 1000)
    return delta if delta >= 0 else None


def _open_db(db_path: str | None) -> PersistenceDB:
    if not db_path:
        raise ValueError("db_path é obrigatório para métricas (read-only)")
    p = Path(db_path)
    if not p.exists():
        raise FileNotFoundError(f"DB não encontrado: {db_path}")
    db = PersistenceDB(path=p)
    db.connect()
    return db


def collect_metrics(*, db: PersistenceDB) -> dict[str, Any]:
    events = db.list_events()
    tasks = db.list_tasks()

    # Index events by type and by (task_id, correlation_id)
    by_type: dict[str, list[dict[str, Any]]] = {}
    for ev in events:
        et = ev.get("event_type")
        if isinstance(et, str):
            by_type.setdefault(et, []).append(ev)

    started = by_type.get("run.started", [])
    done = by_type.get("run.done", [])
    deduped = by_type.get("run.deduplicated", [])

    # Lead time por run (pair run.started/run.done por task_id+correlation_id)
    done_by_key: dict[tuple[str, str], dict[str, Any]] = {}
    for ev in done:
        payload_raw = ev.get("payload")
        payload = payload_raw if isinstance(payload_raw, dict) else {}
        tid = payload.get("task_id")
        cid = payload.get("correlation_id")
        if isinstance(tid, str) and isinstance(cid, str):
            done_by_key[(tid, cid)] = ev

    durations: list[int] = []
    run_outcomes: dict[str, int] = {"done": 0, "blocked": 0, "partial": 0, "failed": 0}
    runs_with_outcome = 0
    for ev in started:
        payload_raw = ev.get("payload")
        payload = payload_raw if isinstance(payload_raw, dict) else {}
        tid = payload.get("task_id")
        cid = payload.get("correlation_id")
        if not (isinstance(tid, str) and isinstance(cid, str)):
            continue
        done_ev = done_by_key.get((tid, cid))
        if done_ev is None:
            continue
        dms = _duration_ms(ev.get("timestamp"), done_ev.get("timestamp"))
        if dms is not None:
            durations.append(dms)
        done_payload_raw = done_ev.get("payload")
        done_payload = (
            done_payload_raw if isinstance(done_payload_raw, dict) else {}
        )
        outcome = done_payload.get("status") or done_payload.get("result")
        if isinstance(outcome, str):
            runs_with_outcome += 1
            if outcome in run_outcomes:
                run_outcomes[outcome] += 1
            else:
                run_outcomes["failed"] += 1

    # Reexecuções: task_ids com mais de um run.started (ou run.done) indicam reexecução.
    started_by_task: dict[str, int] = {}
    for ev in started:
        payload_raw = ev.get("payload")
        payload = payload_raw if isinstance(payload_raw, dict) else {}
        tid = payload.get("task_id")
        if isinstance(tid, str):
            started_by_task[tid] = started_by_task.get(tid, 0) + 1
    reexecution_runs = sum(max(0, c - 1) for c in started_by_task.values())
    reexecuted_tasks = sum(1 for c in started_by_task.values() if c > 1)

    # Status de tasks (estado atual no DB)
    task_status_counts: dict[str, int] = {}
    for t in tasks:
        st = t.get("status")
        if isinstance(st, str):
            task_status_counts[st] = task_status_counts.get(st, 0) + 1

    lead_time = None
    if durations:
        lead_time = {
            "count": len(durations),
            "avg_ms": int(sum(durations) / len(durations)),
            "min_ms": min(durations),
            "max_ms": max(durations),
        }

    return {
        "schema_name": "sdlc.metrics.local",
        "schema_version": "1.0.0",
        "scope": "local_observability_non_approved",
        "totals": {
            "tasks": len(tasks),
            "runs_started": len(started),
            "runs_done": len(done),
            "runs_with_outcome": runs_with_outcome,
            "deduplicated_runs": len(deduped),
            "reexecution_runs": reexecution_runs,
            "reexecuted_tasks": reexecuted_tasks,
        },
        "outcomes": run_outcomes,
        "task_status_counts": task_status_counts,
        "lead_time_ms": lead_time,
        "notes": [
            "Métricas observáveis locais; sem aprovação de targets/KPIs (DEC-035).",
            "Sem PII/segredo; read-only.",
        ],
    }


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
