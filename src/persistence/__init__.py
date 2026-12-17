"""Persistência SQLite — API pública estável (DEC-045/T11).

Re-exporta todos os símbolos públicos dos submódulos internos para manter
compatibilidade total com todos os importadores existentes em src/ e tests/.

Submódulos internos (não importar diretamente em código fora de src/persistence/):
- ``_types``: exceções e dataclasses
- ``_hash``: compute_hash, _canonical, _now
- ``_db``: PersistenceDB (classe principal)
- ``_utils``: dedupe_events_by_key, restore_backup, factories

Tabelas: events (imutável/append-only), tasks, decisions.
Event Log: INSERT only; keyless events append-only; eventos com idempotency_key
passam por dedupe atômico (DEC-033: UNIQUE parcial + ON CONFLICT DO NOTHING).
Hash: SHA-256 do payload + timestamp/hash anterior (chain hash).
Banco descartável para testes (path None → :memory: ou tempfile).
"""

from ._db import PersistenceDB
from ._hash import compute_hash
from ._types import (
    ChainVerificationResult,
    InsertResult,
    InsertTaskResult,
    PersistenceIntegrityError,
    TaskIdempotencyConflict,
)
from ._utils import (
    create_db,
    create_persistence_db,
    create_test_db,
    dedupe_events_by_key,
    restore_backup,
)

# Aliases mantidos por backward compat (não remover sem DEC Classe C)
PersistenceStore = PersistenceDB
SqlitePersistence = PersistenceDB
Persistence = PersistenceDB
SQLiteStore = PersistenceDB
EventLog = PersistenceDB
SQLitePersistence = PersistenceDB

__all__ = [
    "ChainVerificationResult",
    "InsertResult",
    "InsertTaskResult",
    "TaskIdempotencyConflict",
    "PersistenceIntegrityError",
    "restore_backup",
    "PersistenceDB",
    "PersistenceStore",
    "SqlitePersistence",
    "compute_hash",
    "dedupe_events_by_key",
    "create_persistence_db",
    "create_db",
    "create_test_db",
    "Persistence",
    "SQLiteStore",
    "EventLog",
    "SQLitePersistence",
]
