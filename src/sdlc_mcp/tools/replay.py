"""Adapter read-only para a ferramenta MCP sdlc_replay_task (PROD-04, DEC-043)."""

from __future__ import annotations

import json
import sqlite3
from typing import Any

from ...sdlc_cli._readonly import (
    ReadOnlyDBError,
    get_task,
    list_events_for_task,
    open_readonly,
)
from ..security import validate_db_path


def handle_replay_task(
    arguments: dict[str, Any],
    default_db: str | None = None,
) -> tuple[str, bool]:
    """Retorna a timeline cronologica de eventos de uma tarefa (read-only)."""
    task_id = arguments.get("task_id")
    if not task_id or not isinstance(task_id, str):
        return json.dumps({
            "status": "blocked",
            "error": "Argumento 'task_id' e obrigatorio e deve ser string",
        }), True

    db_path = arguments.get("db") or default_db
    db_err = validate_db_path(db_path)
    if db_err is not None or not isinstance(db_path, str):
        return json.dumps({"status": "blocked", "error": db_err or "Caminho invalido"}), True

    conn = None
    try:
        conn = open_readonly(db_path)
        task = get_task(conn, task_id)
        if task is None:
            return json.dumps({
                "status": "blocked",
                "error": f"Tarefa nao encontrada: {task_id}",
                "task_id": task_id,
                "read_only": True,
            }), True

        events = list_events_for_task(conn, task_id)
        payload = {
            "status": "ok",
            "task_id": task_id,
            "task_status": task.get("status"),
            "count": len(events),
            "events": events,
            "read_only": True,
            "schema_version": "1.0",
            "reexecution": False,
            "d4_fusion_applied": False,
        }
        return json.dumps(payload, ensure_ascii=False, default=str), False
    except (FileNotFoundError, ReadOnlyDBError, sqlite3.Error) as exc:
        return json.dumps({
            "status": "blocked",
            "error": f"Erro ao ler trilha de eventos: {exc}",
            "task_id": task_id,
            "read_only": True,
        }), True
    finally:
        if conn is not None:
            try:
                conn.close()
            except Exception as exc:
                _ = exc
