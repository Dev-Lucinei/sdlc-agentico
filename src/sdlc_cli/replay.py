"""Subcomando `replay` — trilha de eventos da task (read-only, sem reexecução)."""

from __future__ import annotations

import argparse
import json
import sqlite3
from typing import Any

from ._readonly import ReadOnlyDBError, get_task, list_events_for_task, open_readonly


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


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)
    conn = None
    try:
        conn = open_readonly(args.db)
        task = get_task(conn, args.task_id)
        if task is None:
            err = {
                "status": "blocked",
                "error": f"task não encontrada: {args.task_id}",
                "task_id": args.task_id,
                "read_only": True,
            }
            _emit(err, as_json=args.json)
            return 1
        events = list_events_for_task(conn, args.task_id)
        result = {
            "status": "ok",
            "task_id": args.task_id,
            "task_status": task.get("status"),
            "count": len(events),
            "events": events,
            "read_only": True,
            "reexecution": False,
            "d4_fusion_applied": False,
        }
        _emit(result, as_json=args.json)
        return 0
    except FileNotFoundError as exc:
        err = {"status": "blocked", "error": str(exc), "task_id": args.task_id, "read_only": True}
        _emit(err, as_json=args.json)
        return 1
    except ReadOnlyDBError as exc:
        err = {"status": "blocked", "error": str(exc), "task_id": args.task_id, "read_only": True}
        _emit(err, as_json=args.json)
        return 1
    except sqlite3.Error as exc:
        err = {
            "status": "blocked",
            "error": f"erro ao ler DB: {exc}",
            "task_id": args.task_id,
            "read_only": True,
        }
        _emit(err, as_json=args.json)
        return 1
    finally:
        if conn is not None:
            try:
                conn.close()
            except Exception as exc:
                # best-effort close em caminho read-only
                _ = exc
