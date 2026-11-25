"""Adapter para a ferramenta MCP sdlc_ingest_plan (PROD-03, DEC-042)."""

from __future__ import annotations

import json
from typing import Any

from src.ingest import MAX_PLAN_TASKS, ingest_plan, validate_ingest_plan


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

    db_path = arguments.get("db") or default_db
    if not db_path or not isinstance(db_path, str):
        return json.dumps({
            "status": "error",
            "error": "Caminho do banco SQLite nao informado",
        }), True

    try:
        validated = validate_ingest_plan({"schema_version": "1", "tasks": tasks})
    except ValueError as exc:
        return json.dumps({
            "status": "error",
            "error": f"Plano invalido: {exc}",
        }, ensure_ascii=False), True

    try:
        result = ingest_plan(validated, db_path=db_path)
    except Exception as exc:
        return json.dumps({
            "status": "error",
            "error": f"Falha ao ingerir plano: {exc}",
        }, ensure_ascii=False), True

    is_error = result["error"] > 0
    return json.dumps(result, ensure_ascii=False), is_error
