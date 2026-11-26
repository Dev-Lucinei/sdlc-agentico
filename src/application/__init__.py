"""Camada de aplicação: casos de uso desacoplados de transporte (CLI/MCP)."""

from .ingest import ingest_plan_service
from .types import IngestPlanRequest, IngestPlanResult

__all__ = [
    "IngestPlanRequest",
    "IngestPlanResult",
    "ingest_plan_service",
]
