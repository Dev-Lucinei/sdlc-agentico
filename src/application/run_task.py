"""Caso de uso: execução de task determinística (Fatia 2)."""

from __future__ import annotations

import os
import tempfile
from typing import Any, Literal

from ..runner import run_task
from .types import RunTaskRequest, RunTaskResult


def _result_from_payload(payload: dict[str, Any]) -> RunTaskResult:
    status = payload.get("status")
    ok = status == "done"
    error: str | None = None
    error_kind: Literal["validation", "blocked", "conflict", "unexpected"] | None = None
    if not ok:
        blocked_reason = payload.get("blocked_reason")
        if isinstance(blocked_reason, str) and blocked_reason:
            error = blocked_reason
        elif isinstance(payload.get("error"), str):
            error = payload.get("error")
        else:
            error = str(status) if status is not None else "run_task failed"
        # Preserva semântica observável: conflito de idempotência vem marcado no payload.
        blocked_reason = payload.get("blocked_reason")
        evidence = payload.get("evidence")
        evidence_items = evidence if isinstance(evidence, list) else []
        has_idemp_conflict = any(
            isinstance(ev, str) and "task_idempotency_conflict" in ev for ev in evidence_items
        )
        if not has_idemp_conflict and isinstance(blocked_reason, str):
            has_idemp_conflict = "task_idempotency_conflict" in blocked_reason
        if has_idemp_conflict:
            error_kind = "conflict"
        elif status == "blocked":
            error_kind = "blocked"
        else:
            error_kind = "unexpected"
    return RunTaskResult(ok=ok, payload=payload, error=error, error_kind=error_kind)


def run_task_service(request: RunTaskRequest) -> RunTaskResult:
    """Orquestra execução de task delegando ao domínio `src.runner.run_task`.

    Não reimplementa lógica de domínio; centraliza boundary de aplicação e
    preserva o contrato de payload do runner.
    """

    description = request.description
    if not isinstance(description, str) or not description.strip():
        raise ValueError("description é obrigatória e deve ser string não vazia")

    if request.autonomy_class not in ("A", "B", "C"):
        raise ValueError(f"autonomy_class inválida: {request.autonomy_class}")

    executor_kwargs: dict[str, Any] | None = (
        dict(request.executor_kwargs) if request.executor_kwargs is not None else None
    )

    db_path = request.db_path
    temp_db: str | None = None
    try:
        if request.dry_run:
            fd, temp_db = tempfile.mkstemp(suffix=".db", prefix="sdlc-dryrun-")
            os.close(fd)
            db_path = temp_db

        payload = run_task(
            description=description,
            db_path=db_path,
            autonomy_class=request.autonomy_class,
            executor=None,
            executor_name=request.executor_name,
            executor_kwargs=executor_kwargs,
            task_id=request.task_id,
            correlation_id=request.correlation_id,
            task_idempotency_key=request.task_idempotency_key,
        )

        result_payload = dict(payload)
        if request.dry_run:
            result_payload["dry_run"] = True
            result_payload["db_path"] = None

        return _result_from_payload(result_payload)
    finally:
        if temp_db and os.path.exists(temp_db):
            try:
                os.remove(temp_db)
            except OSError:
                pass
