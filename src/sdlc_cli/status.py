"""Subcomando `status` — estado de uma task (read-only, sem writes no DB)."""

from __future__ import annotations

import argparse
import json
from typing import Any

from ..application.status import get_task_status_service
from ..application.types import TaskStatusRequest


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Mostra estado de uma task (read-only)."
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
    task = result.get("task")
    if not isinstance(task, dict):
        print("status: blocked")
        print(f"error: {result.get('error', 'task inválida')}")
        return
    print(f"task_id: {task.get('task_id')}")
    print(f"status: {task.get('status')}")
    print(f"title: {task.get('title')}")
    print(f"domain: {task.get('domain')}")
    print(f"idempotency_key: {task.get('idempotency_key')}")
    print(f"created_at: {task.get('created_at')}")
    print(f"updated_at: {task.get('updated_at')}")
    print(f"result_path: {task.get('result_path')}")
    print("read_only: true")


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
    res = get_task_status_service(
        TaskStatusRequest(db_path=args.db, task_id=args.task_id, source="cli")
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
        "task": res.payload["task"],
        "read_only": True,
    }
    _emit(result, as_json=args.json)
    return 0
