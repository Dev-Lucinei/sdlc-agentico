"""Utilitários de persistence: dedupe, backup/restore e factories (DEC-045/T11)."""

from __future__ import annotations

import shutil
import sqlite3
from pathlib import Path
from typing import Any

from ._db import PersistenceDB
from ._types import PersistenceIntegrityError


def dedupe_events_by_key(events: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Colapsa duplicatas de mesma idempotency_key não-nula, mantendo a primeira ocorrência.

    Eventos com idempotency_key None (keyless) passam todos sem colapsar entre si.
    Preserva a ordem de entrada, não muta a entrada e retorna uma nova lista.
    """
    seen: set[str] = set()
    result: list[dict[str, Any]] = []
    for ev in events:
        key = ev.get("idempotency_key")
        if key is not None:
            if key in seen:
                continue
            seen.add(key)
        result.append(ev)
    return result


def restore_backup(
    backup_path: str | Path,
    target_path: str | Path,
    *,
    overwrite: bool = False,
) -> Path:
    """Restaura um backup validado para `target_path`.

    Valida o backup (PRAGMA integrity_check == 'ok' e verify_chain ok) antes de
    copiar. O alvo NÃO deve estar aberto por outra conexão desta camada; se já
    existir, exige overwrite=True. Retorna o Path restaurado.
    """
    src = Path(backup_path)
    dest = Path(target_path)
    if not src.exists():
        raise FileNotFoundError(f"backup não encontrado: {src}")
    if dest.exists() and not overwrite:
        raise FileExistsError(f"alvo já existe (use overwrite=True): {dest}")
    raw = sqlite3.connect(f"file:{src}?mode=ro", uri=True)
    raw.row_factory = sqlite3.Row
    try:
        row = raw.execute("PRAGMA integrity_check").fetchone()
        if row is None or row[0] != "ok":
            raise PersistenceIntegrityError(
                f"integrity_check falhou no backup: {row[0] if row else 'sem resultado'}"
            )
        result = PersistenceDB._verify_connection(raw)
        if not result.ok:
            raise PersistenceIntegrityError(
                f"cadeia de integridade inválida no backup (rowid={result.primeiro_elo_invalido})"
            )
    finally:
        raw.close()
    shutil.copy2(src, dest)
    return dest


def create_persistence_db(path: str | Path | None = None) -> PersistenceDB:
    """Cria e conecta um PersistenceDB no path informado (None = :memory:)."""
    db = PersistenceDB(path=path)
    db.connect()
    return db


def create_db(path: str | Path | None = None) -> PersistenceDB:
    """Alias de create_persistence_db."""
    return create_persistence_db(path)


def create_test_db() -> PersistenceDB:
    """Cria banco descartável em :memory: para testes."""
    return create_persistence_db(None)
