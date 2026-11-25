"""Adapter para a ferramenta MCP sdlc_run_task (PROD-04, DEC-043)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from src.runner import run_task
from src.sdlc_mcp.tools.status import build_hitl_payload


def _validate_db_path(db_path: Any) -> str | None:
    """Valida db_path conforme Threat Model DEC-043 (.db, sem '..')."""
    if not db_path or not isinstance(db_path, str):
        return "Caminho do banco SQLite ('db') e obrigatorio"
    p = Path(db_path)
    if ".." in p.parts:
        return "Caminho do banco invalido: traversal ('..') proibido (DEC-043)"
    if p.suffix.lower() != ".db":
        return "Caminho do banco invalido: extensao deve ser '.db' (DEC-043)"
    return None


def handle_run_task(
    arguments: dict[str, Any],
    default_db: str | None = None,
) -> tuple[str, bool]:
    """Executa uma tarefa deterministica local via runner e retorna (payload_str, is_error)."""
    description = arguments.get("description")
    if not description or not isinstance(description, str) or not description.strip():
        return json.dumps({
            "status": "blocked",
            "error": "Argumento 'description' e obrigatorio e deve ser string nao vazia",
        }), True

    executor_arg = arguments.get("executor", "local")
    if executor_arg != "local":
        return json.dumps({
            "status": "blocked",
            "error": (
                f"Executor '{executor_arg}' bloqueado via MCP pelo Threat Model (DEC-043); "
                "apenas executor='local' e permitido"
            ),
        }), True

    autonomy = arguments.get("autonomy_class", "A")
    if autonomy not in ("A", "B", "C"):
        return json.dumps({
            "status": "blocked",
            "error": f"autonomy_class invalida: {autonomy!r} (esperado A, B ou C)",
        }), True

    db_path = arguments.get("db") or default_db
    db_err = _validate_db_path(db_path)
    if db_err is not None:
        return json.dumps({"status": "blocked", "error": db_err}), True

    try:
        result = run_task(
            description=description,
            db_path=str(db_path),
            autonomy_class=autonomy,
            task_id=arguments.get("task_id"),
            correlation_id=arguments.get("correlation_id"),
            task_idempotency_key=arguments.get("task_idempotency_key"),
        )
    except Exception as exc:
        return json.dumps({
            "status": "blocked",
            "error": f"Falha ao executar task: {exc}",
        }, ensure_ascii=False), True

    if result.get("task_status") == "blocked" or result.get("status") == "blocked":
        tid = str(result.get("task_id") or "")
        result["human_action_required"] = build_hitl_payload(tid, str(db_path))

    return json.dumps(result, ensure_ascii=False, default=str), False
