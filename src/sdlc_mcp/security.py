"""Políticas de segurança centralizadas para ferramentas MCP (DEC-043 / DEC-045)."""

from __future__ import annotations

from pathlib import Path
from typing import Any


def validate_db_path(db_path: Any) -> str | None:
    """Valida db_path conforme Threat Model DEC-043/DEC-045 (.db, sem '..').

    Retorna None se válido, ou mensagem de erro descritiva caso contrário.
    """
    if not db_path or not isinstance(db_path, str) or not db_path.strip():
        return "Caminho do banco SQLite nao informado"
    p = Path(db_path)
    if ".." in p.parts:
        return "Caminho do banco invalido: traversal ('..') proibido (DEC-043)"
    if p.suffix.lower() != ".db":
        return "Caminho do banco invalido: extensao deve ser '.db' (DEC-043)"
    return None
