"""Helpers read-only para subcomandos de inspeção (status/list/replay).

Compat shim: implementação canônica em `src.application._readonly`.
Sem escrita em DB; abre SQLite em mode=ro.
"""

from __future__ import annotations

from src.application._readonly import (  # noqa: F401
    ReadOnlyDBError,
    get_task,
    list_events_for_task,
    list_tasks,
    open_readonly,
    row_to_event,
    row_to_task,
)

__all__ = [
    "ReadOnlyDBError",
    "get_task",
    "list_events_for_task",
    "list_tasks",
    "open_readonly",
    "row_to_event",
    "row_to_task",
]
