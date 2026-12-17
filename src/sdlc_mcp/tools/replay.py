"""Adapter read-only para a ferramenta MCP sdlc_replay_task (PROD-04, DEC-043)."""

from __future__ import annotations

import json
from typing import Any

from ...application.replay import replay_task_service
from ...application.types import ReplayTaskRequest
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

    res = replay_task_service(
        ReplayTaskRequest(db_path=db_path, task_id=task_id, source="mcp")
    )
    if not res.ok:
        if res.error_kind == "not_found":
            return json.dumps({
                "status": "blocked",
                "error": f"Tarefa nao encontrada: {task_id}",
                "task_id": task_id,
                "read_only": True,
            }), True
        return json.dumps({
            "status": "blocked",
            "error": f"Erro ao ler trilha de eventos: {res.error}",
            "task_id": task_id,
            "read_only": True,
        }), True

    payload = {
        "status": "ok",
        "task_id": task_id,
        "task_status": res.payload.get("task_status"),
        "count": res.payload.get("count", 0),
        "events": res.payload.get("events", []),
        "read_only": True,
        "schema_version": "1.0",
        "reexecution": False,
        "d4_fusion_applied": False,
    }
    return json.dumps(payload, ensure_ascii=False, default=str), False
