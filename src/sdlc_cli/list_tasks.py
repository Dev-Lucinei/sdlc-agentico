"""Subcomando `list` — lista tasks (read-only, sem writes no DB)."""

from __future__ import annotations

import argparse
import json
import sqlite3
from typing import Any

from ._readonly import ReadOnlyDBError, open_readonly
from ._readonly import list_tasks as _list_tasks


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
    conn = None
    try:
        if args.limit is not None and args.limit < 0:
            raise ValueError("limit deve ser >= 0")
        conn = open_readonly(args.db)
        tasks = _list_tasks(conn, status=args.status, limit=args.limit)
        result = {
            "status": "ok",
            "count": len(tasks),
            "tasks": tasks,
            "read_only": True,
            "filters": {
                "status": args.status,
                "limit": args.limit,
            },
        }
        _emit(result, as_json=args.json)
        return 0
    except FileNotFoundError as exc:
        err = {"status": "blocked", "error": str(exc), "read_only": True}
        _emit(err, as_json=args.json)
        return 1
    except (ReadOnlyDBError, ValueError) as exc:
        err = {"status": "blocked", "error": str(exc), "read_only": True}
        _emit(err, as_json=args.json)
        return 1
    except sqlite3.Error as exc:
        err = {"status": "blocked", "error": f"erro ao ler DB: {exc}", "read_only": True}
        _emit(err, as_json=args.json)
        return 1
    finally:
        if conn is not None:
            try:
                conn.close()
            except Exception as exc:
                # best-effort close em caminho read-only
                _ = exc
