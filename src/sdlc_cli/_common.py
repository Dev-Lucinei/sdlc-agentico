"""Helpers comuns para a CLI do SDLC (T7 — DEC-045).

Centraliza parsing reutilizado entre subcomandos: resolução de ``db_path``
com precedência CLI > spec > default, e parsing de flags JSON inline.
"""

from __future__ import annotations

import json
from typing import Any


def resolve_db_path(
    cli_db: str | None,
    spec_db: str | None = None,
    default: str | None = None,
) -> str | None:
    """Resolve o caminho do banco de dados com precedência: CLI > spec > default.

    Args:
        cli_db: Valor fornecido explicitamente via argumento CLI (``--db``).
        spec_db: Valor lido do arquivo de spec (``task_spec.db_path``).
        default: Fallback final (ex: variável de ambiente ou constante).

    Returns:
        O primeiro valor não-None e não-vazio na ordem de precedência, ou None.
    """
    for candidate in (cli_db, spec_db, default):
        if candidate and isinstance(candidate, str) and candidate.strip():
            return candidate.strip()
    return None


def parse_json_flag(value: str | None, flag_name: str) -> Any:
    """Parseia uma string JSON fornecida via flag CLI.

    Args:
        value: String JSON bruta (pode ser None se flag não foi passada).
        flag_name: Nome da flag para mensagem de erro.

    Returns:
        O objeto Python deserializado, ou None se ``value`` for None/vazio.

    Raises:
        ValueError: Se ``value`` não for JSON válido.
    """
    if value is None or value.strip() == "":
        return None
    try:
        return json.loads(value)
    except json.JSONDecodeError as exc:
        raise ValueError(
            f"Flag '--{flag_name}' contém JSON inválido: {exc}"
        ) from exc
