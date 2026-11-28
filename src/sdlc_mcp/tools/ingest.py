"""Adapter para a ferramenta MCP sdlc_ingest_plan (PROD-03, DEC-042)."""

from __future__ import annotations

import json
from typing import Any

from ...application import IngestPlanRequest, ingest_plan_service
from ...ingest import MAX_PLAN_TASKS
from ..security import validate_db_path


def handle_ingest_plan(
    arguments: dict[str, Any],
    default_db: str | None = None,
) -> tuple[str, bool]:
    """Ingere um plano de tarefas inline e retorna (payload_str, is_error)."""
    tasks = arguments.get("tasks")
    if not isinstance(tasks, list) or len(tasks) == 0:
        return json.dumps({
            "status": "error",
            "error": "Argumento 'tasks' e obrigatorio e deve ser uma lista nao vazia",
        }), True

    if len(tasks) > MAX_PLAN_TASKS:
        return json.dumps({
            "status": "error",
            "error": f"Plano excede o limite maximo de {MAX_PLAN_TASKS} tarefas",
        }), True

    correlation_id = arguments.get("correlation_id")
    if not isinstance(correlation_id, str) or not correlation_id.strip():
        return json.dumps({
            "status": "error",
            "error": "Argumento 'correlation_id' e obrigatorio para tools mutaveis",
        }), True

    db_path = arguments.get("db") or default_db
    db_err = validate_db_path(db_path)
    if db_err is not None or not isinstance(db_path, str):
        return json.dumps({"status": "error", "error": db_err or "Caminho invalido"}), True

    service_result = ingest_plan_service(
        IngestPlanRequest(tasks=tasks, db_path=db_path, source="mcp")
    )
    payload: dict[str, Any] = dict(service_result.payload)

    if service_result.error_kind is not None and "total" not in payload:
        if service_result.error_kind == "validation":
            error_msg = f"Plano invalido: {service_result.error}"
        elif service_result.error_kind == "unexpected":
            error_msg = service_result.error or "Falha ao ingerir plano"
            if not error_msg.startswith("Falha ao ingerir plano"):
                error_msg = f"Falha ao ingerir plano: {error_msg}"
        else:
            error_msg = service_result.error or "Erro ao ingerir plano"
        return json.dumps({"status": "error", "error": error_msg}, ensure_ascii=False), True

    payload["schema_version"] = "1.0"
    is_error = (
        payload.get("status") == "error"
        or int(payload.get("error", 0)) > 0
        or bool(payload.get("rolled_back", False))
    )
    return json.dumps(payload, ensure_ascii=False), is_error
