"""Caso de uso: ingestão de plano de tarefas (Fatia 1)."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Literal

from ..ingest import ingest_plan, parse_plan_file, validate_ingest_plan
from .types import IngestPlanRequest, IngestPlanResult


def _error_result(
    message: str,
    *,
    error_kind: Literal["validation", "io", "db", "unexpected"],
    payload: dict[str, Any] | None = None,
) -> IngestPlanResult:
    base_payload = {"status": "error", "error": message}
    if payload:
        base_payload.update(payload)
    return IngestPlanResult(
        ok=False,
        payload=base_payload,
        error=message,
        error_kind=error_kind,
    )


def ingest_plan_service(request: IngestPlanRequest) -> IngestPlanResult:
    """Orquestra ingestão de plano delegando ao domínio `src.ingest`.

    Não reimplementa regras de domínio; normaliza entrada e mapeia erros
    esperados para resultado tipado consumível por adaptadores.
    """

    try:
        tasks = _resolve_tasks(request)
    except FileNotFoundError as exc:
        return _error_result(str(exc), error_kind="io")
    except ValueError as exc:
        return _error_result(str(exc), error_kind="validation")
    except Exception as exc:  # noqa: BLE001 - boundary de aplicação
        return _error_result(str(exc), error_kind="unexpected")

    db_path = request.db_path
    if not isinstance(db_path, str) or not db_path:
        return _error_result(
            "Caminho do banco SQLite ('db_path') é obrigatório",
            error_kind="validation",
        )

    try:
        result = ingest_plan(tasks, db_path=db_path)
    except ValueError as exc:
        return _error_result(str(exc), error_kind="validation")
    except Exception as exc:  # noqa: BLE001 - boundary de aplicação
        return _error_result(
            f"Falha ao ingerir plano: {exc}",
            error_kind="unexpected",
        )

    payload: dict[str, Any] = dict(result)
    ok = result["error"] == 0 and not result["rolled_back"]
    return IngestPlanResult(ok=ok, payload=payload, error=None, error_kind=None)


def _resolve_tasks(request: IngestPlanRequest) -> list[dict[str, Any]]:
    provided = [
        request.tasks is not None,
        request.plan_file is not None,
        request.raw_plan is not None,
    ]
    if sum(provided) != 1:
        raise ValueError(
            "IngestPlanRequest deve informar exatamente um de: tasks, plan_file, raw_plan"
        )

    if request.plan_file is not None:
        raw_plan = parse_plan_file(Path(request.plan_file))
        return validate_ingest_plan(raw_plan)

    if request.raw_plan is not None:
        return validate_ingest_plan(request.raw_plan)

    if request.tasks is not None:
        return validate_ingest_plan({"schema_version": "1", "tasks": request.tasks})

    raise ValueError(
        "IngestPlanRequest deve informar exatamente um de: tasks, plan_file, raw_plan"
    )
