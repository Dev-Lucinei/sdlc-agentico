"""Helpers read-only para subcomandos de inspeção (status/list/replay).

Sem escrita em DB; abre SQLite em mode=ro. Sem PII/segredo além do que já
está armazenado no DB (apenas exibe dados como armazenados).
"""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any


class ReadOnlyDBError(RuntimeError):
    """Erro de abertura/leitura read-only."""


def open_readonly(db_path: str) -> sqlite3.Connection:
    """Abre DB SQLite em modo read-only. Não cria schema, não escreve."""
    if not db_path or not isinstance(db_path, str):
        raise ReadOnlyDBError("db_path inválido")
    p = Path(db_path)
    if not p.exists():
        raise FileNotFoundError(f"DB não encontrado: {db_path}")
    if p.is_dir():
        raise ReadOnlyDBError(f"DB path é diretório, não arquivo: {db_path}")
    try:
        conn = sqlite3.connect(f"file:{p.resolve()}?mode=ro", uri=True, timeout=5.0)
    except sqlite3.OperationalError as exc:
        raise ReadOnlyDBError(f"não foi possível abrir DB read-only: {exc}") from exc
    except sqlite3.Error as exc:
        raise ReadOnlyDBError(f"erro ao abrir DB: {exc}") from exc
    conn.row_factory = sqlite3.Row
    return conn


def _load_json(value: Any) -> Any:
    if value is None:
        return None
    if isinstance(value, (dict, list, int, float, bool)):
        return value
    try:
        return json.loads(value)
    except (json.JSONDecodeError, TypeError):
        return value


def row_to_task(row: sqlite3.Row) -> dict[str, Any]:
    # Lê campos como armazenados; idempotency_key pode estar ausente em DBs legados.
    keys = set(row.keys())
    idempotency_key = row["idempotency_key"] if "idempotency_key" in keys else None
    return {
        "task_id": row["task_id"],
        "title": row["title"],
        "status": row["status"],
        "domain": row["domain"],
        "estimates": _load_json(row["estimates"]),
        "input_data": _load_json(row["input_data"]),
        "output_log": _load_json(row["output_log"]),
        "result_path": row["result_path"],
        "idempotency_key": idempotency_key,
        "created_at": row["created_at"],
        "updated_at": row["updated_at"],
    }


def row_to_event(row: sqlite3.Row) -> dict[str, Any]:
    keys = set(row.keys())
    idempotency_key = row["idempotency_key"] if "idempotency_key" in keys else None
    payload_raw = row["payload"]
    payload = _load_json(payload_raw)
    return {
        "event_id": row["event_id"],
        "timestamp": row["timestamp"],
        "event_type": row["event_type"],
        "payload": payload,
        "idempotency_key": idempotency_key,
        "hash_integrity": row["hash_integrity"],
    }


def get_task(conn: sqlite3.Connection, task_id: str) -> dict[str, Any] | None:
    cur = conn.execute("SELECT * FROM tasks WHERE task_id = ?", (task_id,))
    row = cur.fetchone()
    if row is None:
        return None
    return row_to_task(row)


def list_tasks(
    conn: sqlite3.Connection,
    *,
    status: str | None = None,
    limit: int | None = None,
) -> list[dict[str, Any]]:
    query = "SELECT * FROM tasks"
    params: list[Any] = []
    if status is not None:
        query += " WHERE status = ?"
        params.append(status)
    query += " ORDER BY created_at ASC, rowid ASC"
    if limit is not None:
        query += " LIMIT ?"
        params.append(limit)
    cur = conn.execute(query, params)
    return [row_to_task(r) for r in cur.fetchall()]


def list_events_for_task(conn: sqlite3.Connection, task_id: str) -> list[dict[str, Any]]:
    """Eventos da task como armazenados, ordem determinística (rowid ASC).

    Sem dedupe DEC-033/D4: exibe dados como armazenados.
    Filtra por payload.task_id (compatível com formato atual).
    """
    cur = conn.execute("SELECT rowid, * FROM events ORDER BY rowid ASC")
    out: list[dict[str, Any]] = []
    for row in cur.fetchall():
        ev = row_to_event(row)
        payload = ev.get("payload")
        tid = None
        if isinstance(payload, dict):
            tid = payload.get("task_id")
            if tid is None:
                t = payload.get("task")
                if isinstance(t, dict):
                    tid = t.get("id")
                elif isinstance(t, str):
                    tid = t
        if tid == task_id:
            ev_with_seq = {"seq": int(row["rowid"]), **ev}
            out.append(ev_with_seq)
    return out
