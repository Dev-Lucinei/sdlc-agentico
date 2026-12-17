"""Tipos de request/result da camada de aplicação."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Literal, Mapping

AutonomyClass = Literal["A", "B", "C"]
ExecutorKind = Literal["local", "command"]
RunErrorKind = Literal["validation", "blocked", "conflict", "unexpected", None]
ReadErrorKind = Literal[
    "not_found",
    "file_not_found",
    "readonly_db",
    "sqlite",
    "io",
    "db",
    "validation",
    "unexpected",
    None,
]


@dataclass(frozen=True)
class IngestPlanRequest:
    """Request canônico para ingestão de plano."""

    tasks: list[dict[str, Any]] | None = None
    plan_file: str | Path | None = None
    raw_plan: dict[str, Any] | None = None
    db_path: str | None = None
    source: Literal["cli", "mcp", "api", "test"] = "api"


@dataclass(frozen=True)
class IngestPlanResult:
    """Resultado de caso de uso de ingestão.

    `payload` preserva o contrato observável do domínio (`IngestPlanResult` de src.ingest)
    e pode incluir campos de envelope para compatibilidade de adaptadores.
    """

    ok: bool
    payload: dict[str, Any] = field(default_factory=dict)
    error: str | None = None
    error_kind: Literal["validation", "io", "db", "unexpected", None] = None


@dataclass(frozen=True)
class RunTaskRequest:
    """Request canônico para execução de task."""

    description: str
    db_path: str | None = None
    autonomy_class: AutonomyClass = "A"
    executor_name: ExecutorKind | None = None
    executor_kwargs: Mapping[str, Any] | None = None
    task_id: str | None = None
    correlation_id: str | None = None
    task_idempotency_key: str | None = None
    dry_run: bool = False
    source: Literal["cli", "mcp", "api", "test"] = "api"


@dataclass(frozen=True)
class RunTaskResult:
    """Resultado de caso de uso de execução de task.

    `payload` preserva o contrato observável de `src.runner.run_task`.
    """

    ok: bool
    payload: dict[str, Any] = field(default_factory=dict)
    error: str | None = None
    error_kind: RunErrorKind = None


@dataclass(frozen=True)
class TaskStatusRequest:
    """Request de consulta read-only de status de task."""

    db_path: str
    task_id: str
    source: Literal["cli", "mcp", "api", "test"] = "api"


@dataclass(frozen=True)
class ListTasksRequest:
    """Request de listagem read-only de tasks."""

    db_path: str
    status: str | None = None
    limit: int | None = None
    source: Literal["cli", "mcp", "api", "test"] = "api"


@dataclass(frozen=True)
class ReplayTaskRequest:
    """Request de replay read-only de trilha de eventos."""

    db_path: str
    task_id: str
    source: Literal["cli", "mcp", "api", "test"] = "api"


@dataclass(frozen=True)
class MetricsRequest:
    """Request de métricas observáveis locais (read-only)."""

    db_path: str
    source: Literal["cli", "mcp", "api", "test"] = "api"


@dataclass(frozen=True)
class ReadResult:
    """Resultado read-only genérico para status/list/replay/metrics."""

    ok: bool
    payload: dict[str, Any] = field(default_factory=dict)
    error: str | None = None
    error_kind: ReadErrorKind = None
