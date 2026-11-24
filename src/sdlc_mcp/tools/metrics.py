"""Adapter para a ferramenta MCP sdlc_get_metrics."""

from __future__ import annotations

import json
from typing import Any

from src.persistence import PersistenceDB
from src.sdlc_cli.metrics import collect_metrics


def handle_get_metrics(
    arguments: dict[str, Any],
    default_db: str | None = None,
) -> tuple[str, bool]:
    """Coleta métricas agregadas do SDLC e retorna (payload_str, is_error)."""
    db_path = arguments.get("db") or default_db
    if not db_path:
        return json.dumps({
            "status": "blocked",
            "error": "Caminho do banco SQLite nao informado",
        }), True

    try:
        db = PersistenceDB(db_path)
    except Exception as exc:
        return json.dumps({
            "status": "blocked",
            "error": f"Nao foi possivel acessar banco de persistencia: {exc}",
        }), True

    try:
        metrics = collect_metrics(db=db)
        return json.dumps(metrics, ensure_ascii=False), False
    except Exception as exc:
        return json.dumps({
            "status": "blocked",
            "error": f"Erro ao coletar metricas: {exc}",
        }), True
