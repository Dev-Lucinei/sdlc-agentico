"""Subcomando `list` — lista tasks (read-only, sem writes no DB)."""

from __future__ import annotations

import argparse
import json
from typing import Any

from ..application.list_tasks import list_tasks_service
from ..application.types import ListTasksRequest
from ._readonly import list_tasks as _list_tasks  # compat para importadores legados

__all__ = ["main", "_list_tasks"]


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Lista tasks (read-only)."
    )
    parser.add_argument("--db", required=True, help="Caminho do SQLite de persistência.")
    parser.add_argument("--json", action="store_true", help="Emite JSON em stdout.")
    parser.add_argument("--status", default=None, help="Filtra por status.")
    parser.add_argument(
        "--limit",
        type=int,
        default=None,
        help="Limite máximo de tasks retornadas.",
    )
    return parser


def _emit(result: dict[str, Any], *, as_json: bool) -> None:
    if as_json:
        print(json.dumps(result, ensure_ascii=False, indent=2, default=str))
        return
    if result.get("status") == "blocked" and result.get("error"):
        print("status: blocked")
        print(f"error: {result.get('error')}")
        return
    tasks = result.get("tasks", [])
    print(f"count: {result.get('count', len(tasks))}")
    print("read_only: true")
    for t in tasks:
        if not isinstance(t, dict):
            continue
        print(
            f"- task_id={t.get('task_id')} status={t.get('status')} "
            f"idempotency_key={t.get('idempotency_key')} created_at={t.get('created_at')}"
        )


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)
    res = list_tasks_service(
        ListTasksRequest(
            db_path=args.db, status=args.status, limit=args.limit, source="cli"
        )
    )
    if not res.ok:
        msg = res.error or "erro desconhecido"
        if res.error_kind == "sqlite":
            msg = f"erro ao ler DB: {res.error}"
        err = {"status": "blocked", "error": msg, "read_only": True}
        _emit(err, as_json=args.json)
        return 1
    result = {
        "status": "ok",
        "count": res.payload["count"],
        "tasks": res.payload["tasks"],
        "read_only": True,
        "filters": res.payload["filters"],
    }
    _emit(result, as_json=args.json)
    return 0
