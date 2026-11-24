"""Parser e serializador para envelopes JSON-RPC 2.0 e Model Context Protocol (MCP).

Especificação MCP 2024-11-05 pura sobre Python 3.12 stdlib (DEC-018 / DEC-040).
"""

from __future__ import annotations

import json
from typing import Any

# Códigos de erro JSON-RPC 2.0 padrão
PARSE_ERROR = -32700
INVALID_REQUEST = -32600
METHOD_NOT_FOUND = -32601
INVALID_PARAMS = -32602
INTERNAL_ERROR = -32603

# Códigos semânticos estendidos para falhas de domínio / transporte
TASK_NOT_FOUND = -32001
DATABASE_ERROR = -32002


def parse_jsonrpc_message(line: str) -> dict[str, Any]:
    """Faz o parse estrito de uma linha JSON-RPC.

    Raises:
        ValueError: com código e mensagem em caso de JSON inválido ou request malformada.
    """
    stripped = line.strip()
    if not stripped:
        raise ValueError("Linha vazia")

    try:
        data = json.loads(stripped)
    except Exception as exc:
        raise ValueError("Parse error") from exc

    if not isinstance(data, dict):
        raise ValueError("Request deve ser um objeto JSON")

    if data.get("jsonrpc") != "2.0":
        raise ValueError("Campo jsonrpc deve ser '2.0'")

    return data


def format_success_response(
    request_id: str | int | None,
    result: dict[str, Any],
) -> dict[str, Any]:
    """Cria envelope de resposta de sucesso JSON-RPC 2.0."""
    return {
        "jsonrpc": "2.0",
        "id": request_id,
        "result": result,
    }


def format_error_response(
    request_id: str | int | None,
    code: int,
    message: str,
    data: Any = None,
) -> dict[str, Any]:
    """Cria envelope de resposta de erro JSON-RPC 2.0."""
    err: dict[str, Any] = {
        "code": code,
        "message": message,
    }
    if data is not None:
        err["data"] = data

    return {
        "jsonrpc": "2.0",
        "id": request_id,
        "error": err,
    }


def format_tool_content(
    text: str,
    is_error: bool = False,
) -> dict[str, Any]:
    """Formata resultado no padrão de tool call MCP."""
    res: dict[str, Any] = {
        "content": [
            {
                "type": "text",
                "text": text,
            }
        ]
    }
    if is_error:
        res["isError"] = True
    return res
