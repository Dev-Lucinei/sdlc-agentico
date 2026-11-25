"""Adapter para a ferramenta MCP sdlc_get_task_status com suporte a HITL (DEC-039)."""

from __future__ import annotations

import json
from typing import Any

from ...sdlc_cli._readonly import ReadOnlyDBError, open_readonly
from ...sdlc_cli.status import get_task
from ..security import validate_db_path


def build_hitl_payload(task_id: str, db_path: str) -> dict[str, Any]:
    """Constrói o bloco canônico human_action_required (DEC-039)."""
    return {
        "approval_command": (
            f"python3 -m src.sdlc_cli approve-task --db {db_path} "
            f"--task-id {task_id} --decided-by <OPERADOR> "
            "--human-interaction-ref <REF> --evidence-ref <SHA256> "
            "--action <complete|unblock>"
        ),
        "note": "Operational approval != PO value acceptance (DEC-039)",
        "required_fields": {
            "decided_by": "Nome/ID do operador humano que aprova",
            "human_interaction_ref": "Referencia da interacao humana (ex: sessao-revisao)",
            "evidence_ref": "Hash SHA-256 ou URI de evidencia verificavel",
            "action": "complete (blocked -> completed) ou unblock (blocked -> ready)",
        },
    }


def handle_get_task_status(
    arguments: dict[str, Any],
    default_db: str | None = None,
) -> tuple[str, bool]:
    """Consulta o status de uma tarefa e retorna (payload_str, is_error).

    Se a tarefa estiver no status 'blocked', anexa o bloco human_action_required
    com o comando canônico approve-task (DEC-039).
    """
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
        conn = open_readonly(db_path)
    except (FileNotFoundError, ReadOnlyDBError) as exc:
        return json.dumps({
            "status": "blocked",
            "error": f"Nao foi possivel abrir banco em modo leitura: {exc}",
        }), True

    try:
        task = get_task(conn, task_id)
        if task is None:
            return json.dumps({
                "status": "blocked",
                "error": f"Tarefa nao encontrada: {task_id}",
                "task_id": task_id,
            }), True

        status = task.get("status")
        if status == "blocked":
            task["human_action_required"] = build_hitl_payload(task_id, db_path)

        task["schema_version"] = "1.0"
        return json.dumps(task, ensure_ascii=False), False
    finally:
        try:
            conn.close()
        except Exception as exc:
            # best-effort close em caminho read-only
            _ = exc
