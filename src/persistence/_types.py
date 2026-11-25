"""Tipos, exceções e dataclasses do subsistema de persistência (DEC-045/T11).

Contém:
- ``PersistenceIntegrityError``: erro de cadeia ou backup corrompido
- ``TaskIdempotencyConflict``: conflito de idempotência de task (D4)
- ``ChainVerificationResult``: resultado da verificação SHA-256
- ``InsertResult``: resultado de insert_event
- ``InsertTaskResult``: resultado de insert_task (compat str)
"""

from __future__ import annotations

import sqlite3
from dataclasses import dataclass


class PersistenceIntegrityError(RuntimeError):
    """Cadeia de integridade do event log inválida (modo estrito) ou backup corrompido."""


class TaskIdempotencyConflict(PersistenceIntegrityError):
    """Conflito/ambiguidade de idempotência de task (LAC-IDEMP-02/D4).

    Levantado quando a mesma idempotency_key já existe para uma task com
    identidade conflitante (ex.: caller fornece task_id diferente do original).
    Nunca ocorre fusão silenciosa.
    """


@dataclass(frozen=True)
class ChainVerificationResult:
    """Resultado estruturado da verificação da cadeia SHA-256 do event log."""

    ok: bool
    eventos_verificados: int
    primeiro_elo_invalido: int | None  # rowid do primeiro evento com hash inválido


@dataclass(frozen=True)
class InsertResult:
    """Resultado de insert_event (DEC-033).

    event_id: id do evento persistido — ou, quando deduplicated=True, o event_id
    do registro ORIGINAL já existente para a mesma idempotency_key.
    deduplicated: True quando a reentrega foi no-op deduplicado (nada inserido,
    chain hash preservado, sem exceção).
    """

    event_id: str
    deduplicated: bool


@dataclass(frozen=True)
class InsertTaskResult:
    """Resultado de insert_task (LAC-IDEMP-02/D4).

    task_id: id da task persistida — ou, quando deduplicated=True, o task_id
    do registro ORIGINAL já existente para a mesma idempotency_key.
    deduplicated: True quando a reentrega foi no-op deduplicado (sem fusão).

    Compatibilidade retroativa: comporta-se como str do task_id em __str__,
    __eq__ (comparável com str) e __hash__ (coerente com str). Callers legados
    que tratam o retorno como str continuam funcionando.
    """

    task_id: str
    deduplicated: bool

    def __str__(self) -> str:
        return self.task_id

    def __eq__(self, other: object) -> bool:
        if isinstance(other, (InsertTaskResult, str)):
            other_id = other.task_id if isinstance(other, InsertTaskResult) else other
            return self.task_id == other_id
        return NotImplemented

    def __hash__(self) -> int:
        return hash(self.task_id)


# sqlite3: permite bind direto de InsertTaskResult como parâmetro.
sqlite3.register_adapter(InsertTaskResult, str)
