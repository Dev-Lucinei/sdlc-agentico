"""Runner agentico determinístico (Fatia 1, Classe B).

Executa uma task com executor local, persiste eventos auditáveis e retorna
um resumo compatível com o Contrato Canônico v1.0.0.
"""

from __future__ import annotations

import os
import tempfile
import time
import uuid
from datetime import datetime, timezone
from typing import Any, cast

from .executor import (
    ExecutionContext,
    ExecutionResult,
    Executor,
    LocalDeterministicExecutor,
    resolve_executor,
)
from .observability import correlation_scope
from .persistence import InsertTaskResult, PersistenceDB, TaskIdempotencyConflict
from .state import AutonomyClass, new_state, transition_task

_CROCKFORD = "0123456789ABCDEFGHJKMNPQRSTVWXYZ"


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _ulid() -> str:
    """Gera ULID (26 chars, Crockford base32). Sem dependência externa."""
    ts_ms = int(time.time() * 1000) & ((1 << 48) - 1)
    randomness = int.from_bytes(os.urandom(10), "big")
    value = (ts_ms << 80) | randomness
    chars: list[str] = []
    for _ in range(26):
        chars.append(_CROCKFORD[value & 31])
        value >>= 5
    return "".join(reversed(chars))


def _ensure_ulid(value: str | None) -> str:
    if isinstance(value, str) and len(value) == 26:
        # Aceita ULID já válido; caso contrário gera novo para contrato.
        if all(c in _CROCKFORD for c in value.upper()):
            return value.upper()
    return _ulid()


def _default_db_path() -> str:
    fd, path = tempfile.mkstemp(suffix=".db", prefix="sdlc-run-")
    os.close(fd)
    return path


def _build_summary(
    *,
    task_id: str,
    correlation_id: str,
    autonomy_class: str,
    description: str,
    result: ExecutionResult,
) -> dict[str, Any]:
    status = result["status"]
    evidence = list(result.get("evidence") or [])
    blocked = list(result.get("blocked_reason") and [result["blocked_reason"]] or [])
    if status in ("blocked", "partial") and result.get("notes"):
        if result["notes"] not in blocked:
            blocked.append(result["notes"])
    if status in ("blocked", "partial") and not blocked:
        blocked.append("Execução bloqueada/parcial sem razão detalhada.")

    decision_id = _ulid()
    summary_id = _ulid()
    envelope_id = _ulid()
    corr_ulid = _ensure_ulid(correlation_id)

    machine_status = "blocked" if status in ("blocked", "partial") else "done"
    if status == "done":
        machine_status = "done"
    elif status == "blocked":
        machine_status = "blocked"
    else:
        machine_status = "partial"

    proxima = (
        "Aguardar aprovação humana explícita (Classe C)."
        if autonomy_class == "C" and status == "blocked"
        else "Revisar evidências e seguir fluxo de validação."
        if status != "done"
        else "Prosseguir para auditoria/validação do run."
    )

    summary: dict[str, Any] = {
        "schema_name": "sdlc.subagent.summary",
        "schema_version": "1.0.0",
        "summary_id": summary_id,
        "envelope_id": envelope_id,
        "correlation_id": corr_ulid,
        "objetivo": description,
        "acao_executada": "Execução determinística local via runner agentico (Fatia 1).",
        "resultado_artefato": [f"db:{task_id}"] if task_id else [],
        "evidencia": evidence,
        "status": status,
        "bloqueios_riscos": blocked,
        "decisao_pendente": (
            "Aprovação humana explícita necessária (Classe C)."
            if autonomy_class == "C" and status == "blocked"
            else None
        ),
        "proxima_acao_recomendada": proxima,
        "classe_autonomia": autonomy_class,
        "lacunas": [] if status == "done" else ["Execução não concluída como done."],
        "machine_readable": {
            "decision_id": decision_id,
            "papel": "code-implementer",
            "classe_autonomia": autonomy_class,
            "decision_type": "execucao",
            "adr_ref": "none",
            "status": machine_status,
            "evidencia": evidence,
            "lacunas": [] if status == "done" else ["Execução não concluída como done."],
            "proximas_acoes": [{"acao": proxima, "dono": "mantenedor"}],
            "schema_version": "1.0",
        },
    }
    return summary


def _validate_summary(summary: dict[str, Any]) -> list[str]:
    try:
        from .contract_validator import validate as validate_contract
    except (ImportError, ModuleNotFoundError) as exc:  # pragma: no cover - fail-safe
        _logger = _get_runner_logger()
        _logger.warning(
            "contract_validator indisponivel: %s",
            exc,
            extra={"event": "validator.unavailable"},
        )
        return [f"validator unavailable: {exc}"]
    try:
        return list(validate_contract(summary))
    except Exception as exc:  # pragma: no cover - fail-safe
        _logger = _get_runner_logger()
        _logger.exception(
            "erro inesperado na validacao de contrato",
            extra={"event": "validator.error"},
        )
        return [f"validator error: {exc}"]


def _get_runner_logger() -> "Any":
    """Importação lazy de logger para evitar ciclo de import em nível de módulo."""
    from .observability import get_logger

    return get_logger(__name__)


def _apply_result_to_db(
    db: PersistenceDB,
    *,
    task_id: str,
    result: ExecutionResult,
    autonomy_class: str,
) -> str:
    """Atualiza task no DB conforme resultado. Retorna status final da task."""
    status = result["status"]
    if status == "done":
        db.update_task(task_id, status="done", output_log={
            "status": "done",
            "evidence": result.get("evidence", []),
        })
        if autonomy_class in ("A", "B"):
            db.update_task(task_id, status="completed")
            return "completed"
        return "done"
    if status == "partial":
        db.update_task(task_id, status="partial", output_log={
            "status": "partial",
            "evidence": result.get("evidence", []),
            "blocked_reason": result.get("blocked_reason"),
        })
        return "partial"
    # blocked
    db.update_task(task_id, status="blocked", output_log={
        "status": "blocked",
        "evidence": result.get("evidence", []),
        "blocked_reason": result.get("blocked_reason"),
    })
    return "blocked"


def _build_run_metrics(
    *,
    started_at: str | None,
    finished_at: str | None,
    duration_ms: int | None,
    status: str,
    deduplicated_task: bool,
    task_idempotency_key: str | None,
    reexecution: bool | None = None,
) -> dict[str, Any]:
    return {
        "started_at": started_at,
        "finished_at": finished_at,
        "duration_ms": duration_ms,
        "outcome": status,
        "status": status,
        "deduplicated_task": deduplicated_task,
        "reexecution": bool(reexecution) if reexecution is not None else False,
        "task_idempotency_key": task_idempotency_key,
    }


def run_task(
    *,
    description: str,
    db_path: str | None = None,
    autonomy_class: str = "A",
    executor: Executor | None = None,
    executor_name: str | None = None,
    executor_kwargs: dict[str, Any] | None = None,
    task_id: str | None = None,
    correlation_id: str | None = None,
    task_idempotency_key: str | None = None,
) -> dict[str, Any]:
    """Executa uma task e persiste eventos auditáveis."""
    if autonomy_class not in ("A", "B", "C"):
        raise ValueError(f"autonomy_class inválida: {autonomy_class}")

    if executor is not None and executor_name is not None:
        raise ValueError("forneça executor ou executor_name, não ambos")

    db_file = db_path or _default_db_path()
    caller_supplied_task_id = task_id is not None
    task_id = task_id or str(uuid.uuid4())
    correlation_id = _ensure_ulid(correlation_id) if correlation_id else _ulid()
    with correlation_scope(correlation_id):
        if executor is None:
            if executor_name is not None:
                executor = resolve_executor(executor_name, **(executor_kwargs or {}))
            else:
                executor = LocalDeterministicExecutor()

        events_emitted: list[dict[str, str]] = []
        run_started_at = _now_iso()
        run_t0 = time.monotonic()

        with PersistenceDB(db_file) as db:
            existing = db.get_task(task_id) if caller_supplied_task_id else None
            is_reexecution = existing is not None
            if existing is None and not caller_supplied_task_id and task_idempotency_key is None:
                # keyless sem task_id: manter comportamento atual (gera novo id)
                pass
            if existing is None:
                try:
                    ins = db.insert_task(
                        task_id=task_id if caller_supplied_task_id else None,
                        title=description,
                        status="todo",
                        domain="run-task",
                        input_data={"description": description, "autonomy_class": autonomy_class},
                        idempotency_key=task_idempotency_key,
                    )
                except TaskIdempotencyConflict as exc:
                    # Conflito/ambiguidade de idempotência: bloqueado, sem fusão silenciosa.
                    conflict_event = db.insert_event(
                        "run.blocked",
                        {
                            "task_id": task_id,
                            "correlation_id": correlation_id,
                            "reason": "task_idempotency_conflict",
                            "error": str(exc),
                            "task_idempotency_key": task_idempotency_key,
                        },
                        idempotency_key=f"run.blocked:{task_id}:{correlation_id}:idemp-conflict",
                    )
                    events_emitted.append(
                        {"event_type": "run.blocked", "event_id": conflict_event.event_id}
                    )
                    conflict_ids_by_type = {
                        ev["event_type"]: [ev["event_id"]] for ev in events_emitted
                    }
                    finished_at = _now_iso()
                    duration_ms = int((time.monotonic() - run_t0) * 1000)
                    return {
                        "task_id": task_id,
                        "correlation_id": correlation_id,
                        "run_id": None,
                        "status": "blocked",
                        "task_status": "blocked",
                        "evidence": [f"task_idempotency_conflict:{task_idempotency_key}"],
                        "artifacts": [],
                        "db_path": db_file,
                        "events_emitted": events_emitted,
                        "event_ids_by_type": conflict_ids_by_type,
                        "summary": {
                            "schema_name": "sdlc.subagent.summary",
                            "schema_version": "1.0.0",
                            "status": "blocked",
                            "bloqueios_riscos": [str(exc)],
                            "decisao_pendente": (
                                "Conflito de idempotência de task (LAC-IDEMP-02/D4)."
                            ),
                            "proxima_acao_recomendada": (
                                "Escalar conflito de idempotência; não fundir tarefas."
                            ),
                            "evidencia": [f"task_idempotency_conflict:{task_idempotency_key}"],
                            "objetivo": description,
                            "classe_autonomia": autonomy_class,
                        },
                        "summary_validation": {
                            "valid": False,
                            "errors": ["task_idempotency_conflict"],
                        },
                        "deduplicated_task": False,
                        "task_idempotency_key": task_idempotency_key,
                        "blocked_reason": str(exc),
                        "metrics": _build_run_metrics(
                            started_at=run_started_at,
                            finished_at=finished_at,
                            duration_ms=duration_ms,
                            status="blocked",
                            deduplicated_task=False,
                            task_idempotency_key=task_idempotency_key,
                            reexecution=False,
                        ),
                    }
                if isinstance(ins, InsertTaskResult):
                    if ins.deduplicated:
                        # Reentrega R5: mesma key/identidade compatível => dedupe explícito.
                        original_task_id = ins.task_id
                        task_id = original_task_id
                        existing = db.get_task(original_task_id)
                        dedupe_event = db.insert_event(
                            "run.deduplicated",
                            {
                                "task_id": original_task_id,
                                "correlation_id": correlation_id,
                                "task_idempotency_key": task_idempotency_key,
                                "deduplicated_task": True,
                                "reason": "same_task_idempotency_key",
                            },
                            idempotency_key=(
                                f"run.deduplicated:{original_task_id}:{correlation_id}:"
                                f"{task_idempotency_key}"
                            ),
                        )
                        events_emitted.append(
                            {"event_type": "run.deduplicated", "event_id": dedupe_event.event_id}
                        )
                        task_status = (
                            existing.get("status") if isinstance(existing, dict) else "unknown"
                        )
                        evidence = [
                            f"task_idempotency_key={task_idempotency_key}",
                            "deduplicated_task=True",
                            f"original_task_id={original_task_id}",
                        ]
                        dedupe_ids_by_type = {
                            ev["event_type"]: [ev["event_id"]] for ev in events_emitted
                        }
                        finished_at = _now_iso()
                        duration_ms = int((time.monotonic() - run_t0) * 1000)
                        return {
                            "task_id": original_task_id,
                            "correlation_id": correlation_id,
                            "run_id": None,
                            "status": "done",
                            "task_status": task_status,
                            "evidence": evidence,
                            "artifacts": [],
                            "db_path": db_file,
                            "events_emitted": events_emitted,
                            "event_ids_by_type": dedupe_ids_by_type,
                            "summary": {
                                "schema_name": "sdlc.subagent.summary",
                                "schema_version": "1.0.0",
                                "status": "done",
                                "bloqueios_riscos": [],
                                "decisao_pendente": None,
                                "proxima_acao_recomendada": (
                                    "Nenhuma; task deduplicada por idempotency_key (R5)."
                                ),
                                "evidencia": evidence,
                                "objetivo": description,
                                "classe_autonomia": autonomy_class,
                            },
                            "summary_validation": {
                                "valid": True,
                                "errors": [],
                                "skipped": "deduplicated_task",
                            },
                            "deduplicated_task": True,
                            "task_idempotency_key": task_idempotency_key,
                            "original_task_id": original_task_id,
                            "metrics": _build_run_metrics(
                                started_at=run_started_at,
                                finished_at=finished_at,
                                duration_ms=duration_ms,
                                status="done",
                                deduplicated_task=True,
                                task_idempotency_key=task_idempotency_key,
                                reexecution=False,
                            ),
                        }
                    task_id = str(ins.task_id)

            # run.started
            started = db.insert_event(
                "run.started",
                {
                    "task_id": task_id,
                    "correlation_id": correlation_id,
                    "autonomy_class": autonomy_class,
                    "description": description,
                },
                idempotency_key=f"run.started:{task_id}:{correlation_id}",
            )
            events_emitted.append({"event_type": "run.started", "event_id": started.event_id})

            # Estado inicial e execução
            ac = cast(AutonomyClass, autonomy_class)
            state = new_state(request_id=correlation_id, task_id=task_id, autonomy_class=ac)
            state["tasks"].append(
                {"task_id": task_id, "status": "in_progress", "title": description}
            )
            db.update_task(task_id, status="in_progress")

            ctx = ExecutionContext(
                task_id=task_id,
                correlation_id=correlation_id,
                db_path=db_file,
                autonomy_class=ac,
            )
            result = executor.execute({"task_id": task_id, "title": description}, state, ctx)

            # Normaliza resultado
            status = result.get("status")
            if status not in ("done", "blocked", "partial"):
                status = "blocked"
                result = ExecutionResult(
                    status="blocked",
                    evidence=list(result.get("evidence") or [f"task_id={task_id}"]),
                    artifacts=list(result.get("artifacts") or []),
                    notes=str(result.get("notes") or "Status inválido retornado pelo executor."),
                    blocked_reason=str(
                        result.get("blocked_reason") or "Status inválido do executor."
                    ),
                )

            # Summary
            summary = _build_summary(
                task_id=task_id,
                correlation_id=correlation_id,
                autonomy_class=autonomy_class,
                description=description,
                result=result,
            )
            validation_errors = _validate_summary(summary)
            summary_meta = {"valid": len(validation_errors) == 0, "errors": validation_errors}

            # run.emitted
            emitted = db.insert_event(
                "run.emitted",
                {
                    "task_id": task_id,
                    "correlation_id": correlation_id,
                    "summary": summary,
                    "summary_validation": summary_meta,
                },
                idempotency_key=f"run.emitted:{task_id}:{correlation_id}",
            )
            events_emitted.append({"event_type": "run.emitted", "event_id": emitted.event_id})

            # Aplica transições/estado no DB
            # Persistimos transição de execução quando aplicável
            from_status = "in_progress"
            if status == "done":
                to_status = "done"
            elif status == "blocked":
                to_status = "blocked"
            else:
                to_status = "partial"
            transition_task(
                task_id,
                from_status,
                to_status,
                evidence_ref=",".join(result.get("evidence") or []),
                autonomy_class=autonomy_class,
                db=db,
                persist=True,
                correlation_id=correlation_id,
            )

            final_task_status = _apply_result_to_db(
                db, task_id=task_id, result=result, autonomy_class=autonomy_class
            )

            # Para A/B done, registra autopromoção como transição
            if status == "done" and autonomy_class in ("A", "B"):
                transition_task(
                    task_id,
                    "done",
                    "completed",
                    evidence_ref="autopromocao:A/B",
                    autonomy_class=autonomy_class,
                    db=db,
                    persist=True,
                    correlation_id=correlation_id,
                )

            # run.done (evidência obrigatória para auditoria)
            done_payload = {
                "task_id": task_id,
                "correlation_id": correlation_id,
                "status": status,
                "result": status,
                "evidence": list(result.get("evidence") or []),
                "evidencia": list(result.get("evidence") or []),
                "artifacts": list(result.get("artifacts") or []),
                "blocked_reason": result.get("blocked_reason"),
                "task_status": final_task_status,
            }
            done = db.insert_event(
                "run.done",
                done_payload,
                idempotency_key=f"run.done:{task_id}:{correlation_id}",
            )
            events_emitted.append({"event_type": "run.done", "event_id": done.event_id})

        event_ids_by_type: dict[str, list[str]] = {}
        for ev in events_emitted:
            event_ids_by_type.setdefault(ev["event_type"], []).append(ev["event_id"])
        started_ids = event_ids_by_type.get("run.started") or []
        run_id: str | None = started_ids[0] if started_ids else None

        finished_at = _now_iso()
        duration_ms = int((time.monotonic() - run_t0) * 1000)
        metrics = _build_run_metrics(
            started_at=run_started_at,
            finished_at=finished_at,
            duration_ms=duration_ms,
            status=status,
            deduplicated_task=False,
            task_idempotency_key=task_idempotency_key,
            reexecution=is_reexecution,
        )

        return {
            "task_id": task_id,
            "correlation_id": correlation_id,
            "run_id": run_id,
            "status": status,
            "task_status": final_task_status,
            "evidence": list(result.get("evidence") or []),
            "artifacts": list(result.get("artifacts") or []),
            "db_path": db_file,
            "events_emitted": events_emitted,
            "event_ids_by_type": event_ids_by_type,
            "summary": summary,
            "summary_validation": summary_meta,
            "deduplicated_task": False,
            "task_idempotency_key": task_idempotency_key,
            "metrics": metrics,
        }
