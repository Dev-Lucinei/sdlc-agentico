"""Tipos de request/result da camada de aplicação."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Literal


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
