"""Adapter para a ferramenta MCP sdlc_list_tasks."""

from __future__ import annotations

import json
from typing import Any

from ...application.list_tasks import list_tasks_service
from ...application.types import ListTasksRequest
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

    res = list_tasks_service(
        ListTasksRequest(
            db_path=db_path, status=status_filter, limit=limit, source="mcp"
        )
    )
    if not res.ok:
        if res.error_kind in {"file_not_found", "readonly_db"}:
            return json.dumps({
                "status": "blocked",
                "error": f"Nao foi possivel abrir banco em modo leitura: {res.error}",
            }), True
        return json.dumps({
            "status": "blocked",
            "error": res.error or "Erro ao listar tarefas",
        }), True

    result = {
        "status": "ok",
        "count": res.payload.get("count", 0),
        "tasks": res.payload.get("tasks", []),
        "read_only": True,
        "schema_version": "1.0",
        "filters": res.payload.get("filters", {"status": status_filter, "limit": limit}),
    }
    return json.dumps(result, ensure_ascii=False), False
