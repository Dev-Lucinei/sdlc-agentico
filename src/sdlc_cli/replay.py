"""Subcomando `replay` — trilha de eventos da task (read-only, sem reexecução)."""

from __future__ import annotations

import argparse
import json
from typing import Any

from ..application.replay import replay_task_service
from ..application.types import ReplayTaskRequest


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Replay read-only da trilha de eventos da task (sem reexecução)."
    )
    parser.add_argument("--db", required=True, help="Caminho do SQLite de persistência.")
    parser.add_argument("--task-id", required=True, help="ID da task.")
    parser.add_argument("--json", action="store_true", help="Emite JSON em stdout.")
    return parser


def _emit(result: dict[str, Any], *, as_json: bool) -> None:
    if as_json:
        print(json.dumps(result, ensure_ascii=False, indent=2, default=str))
        return
    if result.get("status") == "blocked" and result.get("error"):
        print("status: blocked")
        print(f"error: {result.get('error')}")
        return
    print(f"task_id: {result.get('task_id')}")
    print(f"count: {result.get('count', 0)}")
    print("read_only: true")
    print("reexecution: false")
    print("d4_fusion: none")
    print("events:")
    for ev in result.get("events", []):
        if not isinstance(ev, dict):
            continue
        print(
            f"  - seq={ev.get('seq')} ts={ev.get('timestamp')} "
            f"type={ev.get('event_type')} event_id={ev.get('event_id')} "
            f"idempotency_key={ev.get('idempotency_key')}"
        )


def _error_result(error: str, task_id: str) -> dict[str, Any]:
    return {
        "status": "blocked",
        "error": error,
        "task_id": task_id,
        "read_only": True,
    }


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)
    res = replay_task_service(
        ReplayTaskRequest(db_path=args.db, task_id=args.task_id, source="cli")
    )
    if not res.ok:
        msg = res.error or "erro desconhecido"
        if res.error_kind == "sqlite":
            msg = f"erro ao ler DB: {res.error}"
        err = _error_result(msg, args.task_id)
        _emit(err, as_json=args.json)
        return 1
    result = {
        "status": "ok",
        "task_id": args.task_id,
        "task_status": res.payload.get("task_status"),
        "count": res.payload.get("count", 0),
        "events": res.payload.get("events", []),
        "read_only": True,
        "reexecution": False,
        "d4_fusion_applied": False,
    }
    _emit(result, as_json=args.json)
    return 0
