"""Caso de uso read-only: listagem de tasks."""

from __future__ import annotations

import sqlite3

from ._readonly import ReadOnlyDBError, open_readonly
from ._readonly import list_tasks as _list_tasks
from .types import ListTasksRequest, ReadResult


def list_tasks_service(request: ListTasksRequest) -> ReadResult:
    """Lista tasks em modo read-only com filtros opcionais."""
    conn = None
    try:
        if request.limit is not None and request.limit < 0:
            return ReadResult(
                ok=False,
                payload={
                    "filters": {"status": request.status, "limit": request.limit}
                },
                error="limit deve ser >= 0",
                error_kind="validation",
            )
        conn = open_readonly(request.db_path)
        tasks = _list_tasks(conn, status=request.status, limit=request.limit)
        return ReadResult(
            ok=True,
            payload={
                "count": len(tasks),
                "tasks": tasks,
                "filters": {"status": request.status, "limit": request.limit},
            },
        )
    except FileNotFoundError as exc:
        return ReadResult(ok=False, error=str(exc), error_kind="file_not_found")
    except ReadOnlyDBError as exc:
        return ReadResult(ok=False, error=str(exc), error_kind="readonly_db")
    except sqlite3.Error as exc:
        return ReadResult(
            ok=False,
            error=str(exc),
            error_kind="sqlite",
        )
    finally:
        if conn is not None:
            try:
                conn.close()
            except Exception as exc:
                _ = exc
