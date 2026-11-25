"""Adapter para a ferramenta MCP sdlc_audit_task (DEC-039 / Check 1-8)."""

from __future__ import annotations

import json
from typing import Any

from ...sdlc_cli.audit_task import run_audit
from ..security import validate_db_path


def handle_audit_task(
    arguments: dict[str, Any],
    default_db: str | None = None,
) -> tuple[str, bool]:
    """Executa os 8 checks de auditoria e retorna (payload_str, is_error)."""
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

    try:
        report, exit_code = run_audit(task_id, db_path=db_path)
        is_error = exit_code != 0
        if isinstance(report, dict):
            report["schema_version"] = "1.0"
        return json.dumps(report, ensure_ascii=False), is_error
    except Exception as exc:
        return json.dumps({
            "status": "blocked",
            "error": f"Erro inesperado ao auditar tarefa: {exc}",
            "task_id": task_id,
        }), True
