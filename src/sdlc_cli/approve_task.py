"""Subcomando `approve-task` — aprovação operacional humana de task Classe C."""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from datetime import datetime, timezone
from typing import Any

from src.persistence import PersistenceDB
from src.state import validate_transition

EXIT_CLI_SUCCESS = 0
EXIT_CLI_ARGUMENT_ERROR = 10
EXIT_CLI_TASK_NOT_FOUND = 11
EXIT_CLI_STATE_CONFLICT = 12
EXIT_CLI_IDEMPOTENCY_CONFLICT = 13
EXIT_CLI_INTERNAL_ERROR = 64


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Aprova operacionalmente uma task Classe C bloqueada.",
        prog="python3 -m sdlc_cli approve-task",
    )
    parser.add_argument("--db", required=True, help="Caminho do SQLite de persistência.")
    parser.add_argument("--task-id", required=True, help="ID da task.")
    parser.add_argument("--decided-by", required=True, help="Identificação do humano decisor.")
    parser.add_argument(
        "--interaction-ref",
        required=True,
        help="Referência de interação humana (sessão, prompt, commit).",
    )
    parser.add_argument(
        "--evidence",
        required=True,
        help="Evidência ou referência inspecionada para aprovação.",
    )
    parser.add_argument(
        "--action",
        required=True,
        choices=["complete", "unblock"],
        help="Ação operacional pós-aprovação: 'complete' ou 'unblock'.",
    )
    parser.add_argument(
        "--idempotency-key",
        default=None,
        help="Chave de idempotência (opcional, gerada por contexto se omitida).",
    )
    parser.add_argument("--json", action="store_true", help="Emite resultado em formato JSON.")
    return parser


def _derive_idempotency_key(
    task_id: str,
    decided_by: str,
    interaction_ref: str,
    action: str,
) -> str:
    ctx = f"{task_id}:{decided_by.strip()}:{interaction_ref.strip()}:{action.strip()}"
    h = hashlib.sha256(ctx.encode("utf-8")).hexdigest()[:16]
    return f"appr:{task_id}:{h}"


def run_approve_task(
    *,
    db_path: str,
    task_id: str,
    decided_by: str,
    interaction_ref: str,
    evidence: str,
    action: str,
    idempotency_key: str | None = None,
) -> tuple[dict[str, Any], int]:
    if not decided_by or not decided_by.strip():
        return ({"error": "decided_by não pode ser vazio"}, EXIT_CLI_ARGUMENT_ERROR)
    if not interaction_ref or not interaction_ref.strip():
        return ({"error": "interaction_ref não pode ser vazio"}, EXIT_CLI_ARGUMENT_ERROR)
    if not evidence or not evidence.strip():
        return ({"error": "evidence não pode ser vazio"}, EXIT_CLI_ARGUMENT_ERROR)
    if action not in ("complete", "unblock"):
        return ({"error": f"action inválida: {action}"}, EXIT_CLI_ARGUMENT_ERROR)

    db = PersistenceDB(db_path)
    try:
        task = db.get_task(task_id)
        if task is None:
            return ({"error": f"task não encontrada: {task_id}"}, EXIT_CLI_TASK_NOT_FOUND)

        current_status = str(task.get("status"))
        target_status = "completed" if action == "complete" else "ready"

        # Obtém correlation_id da task ou dos eventos existentes
        correlation_id = str(task.get("correlation_id") or "")
        if not correlation_id:
            for ev in db.list_events():
                p = ev.get("payload")
                if isinstance(p, dict) and p.get("correlation_id"):
                    correlation_id = str(p["correlation_id"])
                    break
        effective_key = idempotency_key or _derive_idempotency_key(
            task_id, decided_by, interaction_ref, action
        )

        # 1. Verifica se a chave de idempotência já existe (antes de checar status atual)
        existing_event = None
        for ev in db.list_events(idempotency_key=effective_key):
            existing_event = ev
            break

        if existing_event is not None:
            existing_payload = existing_event.get("payload")
            if isinstance(existing_payload, str):
                try:
                    existing_payload = json.loads(existing_payload)
                except Exception:
                    existing_payload = {}
            if not isinstance(existing_payload, dict):
                existing_payload = {}

            if (
                existing_payload.get("task_id") == task_id
                and existing_payload.get("action") == action
                and existing_payload.get("decided_by") == decided_by.strip()
            ):
                return (
                    {
                        "task_id": task_id,
                        "status": current_status,
                        "target_status": target_status,
                        "action": action,
                        "idempotency_key": effective_key,
                        "deduplicated": True,
                        "message": "aprovação operacional já registrada anteriormente",
                    },
                    EXIT_CLI_SUCCESS,
                )
            else:
                return (
                    {
                        "error": (
                            "conflito de idempotência: "
                            "chave já registrada com payload divergente"
                        ),
                        "idempotency_key": effective_key,
                    },
                    EXIT_CLI_IDEMPOTENCY_CONFLICT,
                )

        # 2. Se for nova tentativa, valida se o status atual é 'blocked'
        if current_status != "blocked":
            err_msg = (
                f"task {task_id} está com status '{current_status}', "
                "mas aprovação exige status 'blocked'"
            )
            return (
                {
                    "error": err_msg,
                    "current_status": current_status,
                },
                EXIT_CLI_STATE_CONFLICT,
            )

        # 3. Validação canônica de transição de estado via src.state.validate_transition
        # Garante que o write path e o audit path compartilhem a mesma guarda formal
        task_autonomy = "C"
        input_data = task.get("input_data")
        if isinstance(input_data, dict) and input_data.get("autonomy_class"):
            task_autonomy = str(input_data["autonomy_class"])

        allowed, reason = validate_transition(
            "blocked",
            target_status,
            manual_confirmation=True,
            autonomy_class=task_autonomy,
        )
        if not allowed:
            return (
                {
                    "error": f"transição ilegal de 'blocked' para '{target_status}': {reason}",
                    "current_status": current_status,
                    "target_status": target_status,
                },
                EXIT_CLI_STATE_CONFLICT,
            )

        decided_at = datetime.now(timezone.utc).isoformat()
        approval_payload = {
            "task_id": task_id,
            "correlation_id": correlation_id,
            "decided_by": decided_by.strip(),
            "decided_at": decided_at,
            "human_interaction_ref": interaction_ref.strip(),
            "evidence": [evidence.strip()],
            "action": action,
        }

        # Insere evento de aprovação operacional compatível com Check 7
        appr_insert = db.insert_event(
            "approval.granted",
            approval_payload,
            idempotency_key=effective_key,
        )

        # Insere evento de transição de estado auditável
        trans_key = f"trans:{effective_key}"
        db.insert_event(
            "state.transition",
            {
                "task_id": task_id,
                "correlation_id": correlation_id,
                "from_status": "blocked",
                "to_status": target_status,
                "manual_confirmation": True,
                "approval_event_id": appr_insert.event_id,
            },
            idempotency_key=trans_key,
        )

        # Atualiza a tabela tasks
        db.update_task(task_id, status=target_status)

        return (
            {
                "task_id": task_id,
                "previous_status": "blocked",
                "new_status": target_status,
                "action": action,
                "approval_event_id": appr_insert.event_id,
                "idempotency_key": effective_key,
                "decided_by": decided_by.strip(),
                "decided_at": decided_at,
                "deduplicated": False,
            },
            EXIT_CLI_SUCCESS,
        )
    except Exception as exc:
        return ({"error": f"erro interno: {exc}"}, EXIT_CLI_INTERNAL_ERROR)
    finally:
        db.close()


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    try:
        args = parser.parse_args(argv)
    except SystemExit as exc:
        return EXIT_CLI_ARGUMENT_ERROR if exc.code != 0 else 0

    result, code = run_approve_task(
        db_path=args.db,
        task_id=args.task_id,
        decided_by=args.decided_by,
        interaction_ref=args.interaction_ref,
        evidence=args.evidence,
        action=args.action,
        idempotency_key=args.idempotency_key,
    )

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2, default=str))
    else:
        if code == EXIT_CLI_SUCCESS:
            if result.get("deduplicated"):
                print(f"[IDEMPOTENT] {result.get('message')}")
            else:
                tid = result.get('task_id')
                act = result.get('action')
                print(f"[OK] Task {tid} aprovada operacionalmente ({act}).")
                print(f"Status atualizado: blocked -> {result.get('new_status')}")
                print(f"Event ID: {result.get('approval_event_id')}")
        else:
            print(f"[ERROR {code}] {result.get('error')}", file=sys.stderr)

    return code
