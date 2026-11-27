"""Caso de uso read-only: replay de trilha de eventos da task."""

from __future__ import annotations

import sqlite3

from ._readonly import ReadOnlyDBError, get_task, list_events_for_task, open_readonly
from .types import ReadResult, ReplayTaskRequest


def replay_task_service(request: ReplayTaskRequest) -> ReadResult:
    """Retorna trilha de eventos da task em modo read-only, sem reexecução."""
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
        events = list_events_for_task(conn, request.task_id)
        return ReadResult(
            ok=True,
            payload={
                "task_id": request.task_id,
                "task_status": task.get("status"),
                "count": len(events),
                "events": events,
            },
        )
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
