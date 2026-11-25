"""Adapter para a ferramenta MCP sdlc_list_tasks."""

from __future__ import annotations

import json
from typing import Any

from ...sdlc_cli._readonly import ReadOnlyDBError, open_readonly
from ...sdlc_cli.list_tasks import _list_tasks
from ..security import validate_db_path


def handle_list_tasks(
    arguments: dict[str, Any],
    default_db: str | None = None,
) -> tuple[str, bool]:
    """Lista tarefas e retorna (payload_str, is_error)."""
    db_path = arguments.get("db") or default_db
    db_err = validate_db_path(db_path)
    if db_err is not None or not isinstance(db_path, str):
        return json.dumps({"status": "blocked", "error": db_err or "Caminho invalido"}), True

    status_filter = arguments.get("status")
    limit = arguments.get("limit")
    if limit is not None:
        try:
            limit = int(limit)
            if limit < 0:
                raise ValueError("limit deve ser >= 0")
        except (ValueError, TypeError) as exc:
            return json.dumps({
                "status": "blocked",
                "error": f"Parametro 'limit' invalido: {exc}",
            }), True

    try:
        conn = open_readonly(db_path)
    except (FileNotFoundError, ReadOnlyDBError) as exc:
        return json.dumps({
            "status": "blocked",
            "error": f"Nao foi possivel abrir banco em modo leitura: {exc}",
        }), True

    try:
        tasks = _list_tasks(conn, status=status_filter, limit=limit)
        result = {
            "status": "ok",
            "count": len(tasks),
            "tasks": tasks,
            "read_only": True,
            "schema_version": "1.0",
            "filters": {
                "status": status_filter,
                "limit": limit,
            },
        }
        return json.dumps(result, ensure_ascii=False), False
    finally:
        try:
            conn.close()
        except Exception as exc:
            # best-effort close em caminho read-only
            _ = exc
