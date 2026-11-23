"""Subcomando `status` — estado de uma task (read-only, sem writes no DB)."""

from __future__ import annotations

import argparse
import json
import sqlite3
from typing import Any

from ._readonly import ReadOnlyDBError, get_task, open_readonly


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
        result = {
            "status": "ok",
            "task_id": args.task_id,
            "task": task,
            "read_only": True,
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
