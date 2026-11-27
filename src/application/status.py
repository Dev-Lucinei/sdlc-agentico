"""Caso de uso read-only: consulta de status de task."""

from __future__ import annotations

import sqlite3

from ._readonly import ReadOnlyDBError, get_task, open_readonly
from .types import ReadResult, TaskStatusRequest


def get_task_status_service(request: TaskStatusRequest) -> ReadResult:
    """Consulta uma task por ID em modo read-only.

    Não formata transporte; retorna fatos para adaptadores CLI/MCP.
    """
    conn = None
    try:
        conn = open_readonly(request.db_path)
        task = get_task(conn, request.task_id)
        if task is None:
            return ReadResult(
                ok=False,
                payload={"task_id": request.task_id},
                error=f"task não encontrada: {request.task_id}",
                error_kind="not_found",
            )
        return ReadResult(ok=True, payload={"task_id": request.task_id, "task": task})
    except FileNotFoundError as exc:
        return ReadResult(
            ok=False,
            payload={"task_id": request.task_id},
            error=str(exc),
            error_kind="file_not_found",
        )
    except ReadOnlyDBError as exc:
        return ReadResult(
            ok=False,
            payload={"task_id": request.task_id},
            error=str(exc),
            error_kind="readonly_db",
        )
    except sqlite3.Error as exc:
        return ReadResult(
            ok=False,
            payload={"task_id": request.task_id},
            error=str(exc),
            error_kind="sqlite",
        )
    finally:
        if conn is not None:
            try:
                conn.close()
            except Exception as exc:
                _ = exc
