"""Adapter para a ferramenta MCP sdlc_get_metrics."""

from __future__ import annotations

import json
from typing import Any

from ...application.metrics import collect_metrics
from ...persistence import PersistenceDB
from ..security import validate_db_path


def handle_get_metrics(
    arguments: dict[str, Any],
    default_db: str | None = None,
) -> tuple[str, bool]:
    """Coleta métricas agregadas do SDLC e retorna (payload_str, is_error)."""
    db_path = arguments.get("db") or default_db
    db_err = validate_db_path(db_path)
    if db_err is not None or not isinstance(db_path, str):
        return json.dumps({"status": "blocked", "error": db_err or "Caminho invalido"}), True

    try:
        db = PersistenceDB(db_path)
    except Exception as exc:
        return json.dumps({
            "status": "blocked",
            "error": f"Nao foi possivel acessar banco de persistencia: {exc}",
        }), True

    try:
        mdata = collect_metrics(db=db)
        if isinstance(mdata, dict):
            mdata["schema_version"] = "1.0"
        return json.dumps(mdata, ensure_ascii=False), False
    except Exception as exc:
        return json.dumps({
            "status": "blocked",
            "error": f"Erro ao coletar metricas: {exc}",
        }), True
