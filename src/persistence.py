"""Camada de persistência SQLite — SoT + Event Log append-only (Fase 1).

- Tabelas: events (imutável), tasks, decisions.
- Event Log: INSERT only; keyless events permanecem append-only; eventos COM idempotency_key
  passam por dedupe atômico (DEC-033: UNIQUE parcial + INSERT ... ON CONFLICT DO NOTHING).
- Hash de integridade: SHA-256 do payload + timestamp/hash anterior (chain hash).
- Banco descartável para testes (path None => :memory: ou tempfile).

DEC-033: dedupe atômico para eventos com idempotency_key (UNIQUE parcial);
keyless permanece append-only.

Hardening (DEC-032 F2.2-téc): conexões aplicam PRAGMA journal_mode=WAL (arquivo),
busy_timeout=5000 e foreign_keys=ON. verify_chain() retorna ChainVerificationResult
estruturado (ok/eventos_verificados/primeiro_elo_invalido) — API pública alterada de
bool para resultado; use `.ok` para o veredito booleano. Backup via backup_to();
restore via restore_backup() (valida integridade antes de copiar).
"""

from __future__ import annotations

import hashlib
import json
import shutil
import sqlite3
import uuid
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .observability import get_logger

logger = get_logger(__name__)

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


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _canonical(value: Any) -> str:
    return json.dumps(value, sort_keys=True, ensure_ascii=False, default=str)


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


def compute_hash(
    payload: Any,
    previous_timestamp: str = "",
    previous_hash: str = "",
) -> str:
    """SHA-256 do payload (canônico) + timestamp anterior + hash anterior."""
    data = f"{_canonical(payload)}|{previous_timestamp or ''}|{previous_hash or ''}"
    return hashlib.sha256(data.encode("utf-8")).hexdigest()


class PersistenceDB:
    """Banco SQLite descartável para SoT + Event Log."""

    def __init__(self, path: str | Path | None = None) -> None:
        self.path = None if path is None else str(path)
        self._conn: sqlite3.Connection | None = None

    # ------------------------------------------------------------------ conn
    def connect(self) -> sqlite3.Connection:
        if self._conn is None:
            target = ":memory:" if self.path is None else self.path
            self._conn = sqlite3.connect(target, timeout=5.0)
            self._conn.row_factory = sqlite3.Row
            self._apply_pragmas(self._conn)
            self._ensure_schema(self._conn)
        return self._conn

    @property
    def connection(self) -> sqlite3.Connection:
        return self.connect()

    def close(self) -> None:
        if self._conn is not None:
            self._conn.close()
            self._conn = None

    def __enter__(self) -> "PersistenceDB":
        self.connect()
        return self

    def __exit__(self, *exc: object) -> None:
        self.close()

    # ------------------------------------------------------------------ pragmas
    @staticmethod
    def _apply_pragmas(conn: sqlite3.Connection) -> None:
        # journal_mode=WAL é inócuo em :memory: (retorna 'memory') e ativo em arquivo.
        conn.execute("PRAGMA journal_mode=WAL")
        conn.execute("PRAGMA busy_timeout=5000")
        conn.execute("PRAGMA foreign_keys=ON")

    @staticmethod
    def _verify_connection(conn: sqlite3.Connection) -> ChainVerificationResult:
        cur = conn.execute(
            "SELECT rowid AS seq, timestamp, payload, hash_integrity "
            "FROM events ORDER BY rowid ASC"
        )
        prev_ts = ""
        prev_hash = ""
        verified = 0
        for row in cur.fetchall():
            try:
                payload = json.loads(row["payload"])
            except (json.JSONDecodeError, TypeError):
                payload = row["payload"]
            expected = compute_hash(payload, prev_ts, prev_hash)
            if expected != row["hash_integrity"]:
                return ChainVerificationResult(
                    ok=False,
                    eventos_verificados=verified,
                    primeiro_elo_invalido=int(row["seq"]),
                )
            prev_ts = row["timestamp"]
            prev_hash = row["hash_integrity"]
            verified += 1
        return ChainVerificationResult(ok=True, eventos_verificados=verified,
                                       primeiro_elo_invalido=None)

    # ------------------------------------------------------------------ schema
    @staticmethod
    def _ensure_schema(conn: sqlite3.Connection) -> None:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS events (
                event_id TEXT PRIMARY KEY,
                timestamp TEXT NOT NULL,
                event_type TEXT NOT NULL,
                payload TEXT NOT NULL,
                idempotency_key TEXT,
                hash_integrity TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS tasks (
                task_id TEXT PRIMARY KEY,
                title TEXT,
                status TEXT,
                domain TEXT,
                estimates TEXT,
                input_data TEXT,
                output_log TEXT,
                result_path TEXT,
                idempotency_key TEXT,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS decisions (
                decision_id TEXT PRIMARY KEY,
                status TEXT,
                classe TEXT,
                evidencia TEXT,
                lacunas TEXT,
                created_at TEXT NOT NULL
            );
            CREATE TRIGGER IF NOT EXISTS events_no_update
            BEFORE UPDATE ON events
            BEGIN
                SELECT RAISE(ABORT, 'events is append-only');
            END;
            CREATE TRIGGER IF NOT EXISTS events_no_delete
            BEFORE DELETE ON events
            BEGIN
                SELECT RAISE(ABORT, 'events is append-only');
            END;
            """
        )
        # DEC-033: índice UNIQUE parcial — apenas eventos COM idempotency_key.
        # Falha aqui indica duplicatas pré-existentes no índice; erro claro, sem deletar dados.
        try:
            conn.execute(
                "CREATE UNIQUE INDEX IF NOT EXISTS ux_events_idempotency_key "
                "ON events(idempotency_key) WHERE idempotency_key IS NOT NULL"
            )
        except (sqlite3.OperationalError, sqlite3.IntegrityError) as exc:
            raise PersistenceIntegrityError(
                "não foi possível criar o índice UNIQUE parcial "
                f"ux_events_idempotency_key (duplicatas pré-existentes em "
                f"events.idempotency_key?): {exc}"
            ) from exc

        # LAC-IDEMP-02/D4: migração aditiva backward-compatible para tasks.
        # Adiciona coluna idempotency_key (NULL) se ausente; sem backfill destrutivo.
        task_cols = {
            row["name"] for row in conn.execute("PRAGMA table_info(tasks)").fetchall()
        }
        if "idempotency_key" not in task_cols:
            conn.execute("ALTER TABLE tasks ADD COLUMN idempotency_key TEXT")
        try:
            conn.execute(
                "CREATE UNIQUE INDEX IF NOT EXISTS ux_tasks_idempotency_key "
                "ON tasks(idempotency_key) WHERE idempotency_key IS NOT NULL"
            )
        except (sqlite3.OperationalError, sqlite3.IntegrityError) as exc:
            raise PersistenceIntegrityError(
                "não foi possível criar o índice UNIQUE parcial "
                f"ux_tasks_idempotency_key (duplicatas pré-existentes em "
                f"tasks.idempotency_key?): {exc}"
            ) from exc
        conn.commit()

    # ------------------------------------------------------------------ events
    def insert_event(
        self,
        event_type: str,
        payload: Any,
        *,
        idempotency_key: str | None = None,
        event_id: str | None = None,
        timestamp: str | None = None,
    ) -> InsertResult:
        """Insere evento no Event Log (append-only).

        DEC-033: eventos COM idempotency_key passam por dedupe atômico
        (UNIQUE parcial + INSERT ... ON CONFLICT DO NOTHING) dentro de uma
        transação BEGIN IMMEDIATE — reentrega da mesma key é no-op deduplicado
        (InsertResult(event_id=<id do registro original>, deduplicated=True)),
        sem exceção e sem quebrar o chain hash. Eventos SEM key permanecem
        append-only livre (deduplicated=False sempre). Falhas de INSERT são
        logadas (WARNING) e re-levantadas — nunca engolidas silenciosamente.
        """
        conn = self.connect()
        eid = event_id or str(uuid.uuid4())
        ts = timestamp or _now()
        try:
            conn.execute("BEGIN IMMEDIATE")
            cur = conn.execute(
                "SELECT timestamp, hash_integrity FROM events ORDER BY rowid DESC LIMIT 1"
            )
            row = cur.fetchone()
            prev_ts = row["timestamp"] if row is not None else ""
            prev_hash = row["hash_integrity"] if row is not None else ""
            payload_text = _canonical(payload)
            hash_integrity = compute_hash(payload, prev_ts, prev_hash)
            if idempotency_key is not None:
                cur = conn.execute(
                    "INSERT INTO events (event_id, timestamp, event_type, payload, "
                    "idempotency_key, hash_integrity) VALUES (?,?,?,?,?,?) "
                    "ON CONFLICT(idempotency_key) WHERE idempotency_key IS NOT NULL "
                    "DO NOTHING",
                    (eid, ts, event_type, payload_text, idempotency_key, hash_integrity),
                )
                if cur.rowcount == 0:
                    existing = conn.execute(
                        "SELECT event_id FROM events WHERE idempotency_key = ?",
                        (idempotency_key,),
                    ).fetchone()
                    conn.commit()
                    logger.info(
                        "insert_event deduplicado para idempotency_key=%s (event_id=%s)",
                        idempotency_key,
                        existing["event_id"] if existing else None,
                        extra={"event": "persistence.insert_event.deduplicated",
                               "idempotency_key": idempotency_key,
                               "event_id": existing["event_id"] if existing else None},
                    )
                    return InsertResult(
                        event_id=existing["event_id"] if existing else eid,
                        deduplicated=True,
                    )
            else:
                conn.execute(
                    "INSERT INTO events (event_id, timestamp, event_type, payload, "
                    "idempotency_key, hash_integrity) VALUES (?,?,?,?,?,?)",
                    (eid, ts, event_type, payload_text, idempotency_key, hash_integrity),
                )
            conn.commit()
        except Exception as exc:
            try:
                conn.rollback()
            except Exception as rollback_exc:  # noqa: BLE001 — rollback best-effort; erro original re-levantado
                logger.warning(
                    "rollback de insert_event falhou (ignorado): %s",
                    rollback_exc,
                    extra={"event": "persistence.insert_event.rollback_failed",
                           "error": str(rollback_exc)},
                )
            logger.warning(
                "insert_event falhou (event_type=%s): %s",
                event_type,
                exc,
                extra={"event": "persistence.insert_event.failed",
                       "event_type": event_type, "error": str(exc)},
            )
            raise
        return InsertResult(event_id=eid, deduplicated=False)

    def get_event(self, event_id: str) -> dict[str, Any] | None:
        conn = self.connect()
        cur = conn.execute("SELECT * FROM events WHERE event_id = ?", (event_id,))
        row = cur.fetchone()
        if row is None:
            return None
        return self._row_to_event(row)

    def list_events(
        self,
        *,
        event_type: str | None = None,
        idempotency_key: str | None = None,
        keyless_only: bool = False,
    ) -> list[dict[str, Any]]:
        """Lista eventos do Event Log (ordenados por rowid ASC).

        Contrato (LAC-IDEMP-03, compatível):
        - `idempotency_key=None` (default) significa "sem filtro por chave" e
          NÃO filtra apenas keyless; retorna todos os eventos (sujeito aos
          demais filtros).
        - `keyless_only=True` filtra apenas eventos com `idempotency_key IS NULL`.
        - `keyless_only=True` e `idempotency_key` não-nulo são mutuamente
          exclusivos (ValueError), pois o resultado seria sempre vazio.
        - `event_type` e `keyless_only` podem ser combinados (interseção).
        - Formato de retorno inalterado: `list[dict[str, Any]]` com campo
          `idempotency_key` em cada evento.
        """
        if keyless_only and idempotency_key is not None:
            raise ValueError(
                "keyless_only=True e idempotency_key não-nulo são mutuamente exclusivos"
            )
        conn = self.connect()
        query = "SELECT * FROM events"
        params: list[Any] = []
        clauses: list[str] = []
        if event_type is not None:
            clauses.append("event_type = ?")
            params.append(event_type)
        if idempotency_key is not None:
            clauses.append("idempotency_key = ?")
            params.append(idempotency_key)
        if keyless_only:
            clauses.append("idempotency_key IS NULL")
        if clauses:
            query += " WHERE " + " AND ".join(clauses)
        query += " ORDER BY rowid ASC"
        cur = conn.execute(query, params)
        return [self._row_to_event(r) for r in cur.fetchall()]

    @staticmethod
    def _row_to_event(row: sqlite3.Row) -> dict[str, Any]:
        try:
            payload = json.loads(row["payload"])
        except (json.JSONDecodeError, TypeError):
            payload = row["payload"]
        return {
            "event_id": row["event_id"],
            "timestamp": row["timestamp"],
            "event_type": row["event_type"],
            "payload": payload,
            "idempotency_key": row["idempotency_key"],
            "hash_integrity": row["hash_integrity"],
        }

    def verify_chain(self, *, strict: bool = False) -> ChainVerificationResult:
        """Verifica o encadeamento SHA-256 do event log (sem side-effects).

        Retorna ChainVerificationResult(ok, eventos_verificados, primeiro_elo_invalido).
        `eventos_verificados` conta os eventos válidos anteriores ao primeiro inválido
        (ou o total, quando íntegro). `primeiro_elo_invalido` é o rowid do elo quebrado.
        Com strict=True, levanta PersistenceIntegrityError em vez de retornar ok=False.
        """
        result = self._verify_connection(self.connect())
        if not result.ok:
            logger.warning(
                "verify_chain: cadeia de integridade inválida (rowid=%s, verificados=%s)",
                result.primeiro_elo_invalido,
                result.eventos_verificados,
                extra={"event": "persistence.verify_chain.invalid",
                       "primeiro_elo_invalido": result.primeiro_elo_invalido,
                       "eventos_verificados": result.eventos_verificados},
            )
        if strict and not result.ok:
            raise PersistenceIntegrityError(
                f"cadeia de integridade inválida no rowid={result.primeiro_elo_invalido}"
            )
        return result

    def backup_to(self, dest_path: str | Path) -> Path:
        """Backup consistente via SQLite backup API. Falha se o destino já existe."""
        dest = Path(dest_path)
        if dest.exists():
            raise FileExistsError(f"backup de destino já existe: {dest}")
        if not dest.parent.exists():
            raise FileNotFoundError(f"diretório de destino não existe: {dest.parent}")
        conn = self.connect()
        conn.commit()
        target = sqlite3.connect(dest)
        try:
            conn.backup(target)
        finally:
            target.close()
        return dest

    # ------------------------------------------------------------------ tasks
    @staticmethod
    def _task_id_arg(task_id: str | InsertTaskResult) -> str:
        if isinstance(task_id, InsertTaskResult):
            return task_id.task_id
        return str(task_id)

    def insert_task(
        self,
        *,
        task_id: str | None = None,
        title: str = "",
        status: str = "todo",
        domain: str | None = None,
        estimates: Any = None,
        input_data: Any = None,
        output_log: Any = None,
        result_path: str | None = None,
        created_at: str | None = None,
        updated_at: str | None = None,
        idempotency_key: str | None = None,
    ) -> InsertTaskResult:
        """Insere task em tasks.

        LAC-IDEMP-02/D4: tasks COM idempotency_key passam por dedupe atômico
        (UNIQUE parcial ux_tasks_idempotency_key + ON CONFLICT DO NOTHING).
        Reentrega da mesma key com identidade compatível retorna
        InsertTaskResult(task_id=<original>, deduplicated=True), sem fusão.
        Conflito/ambiguidade (mesma key, task_id diferente fornecido pelo
        caller) levanta TaskIdempotencyConflict — nunca fusão silenciosa.
        Tasks SEM key (keyless) preservam comportamento atual: insert novo.
        """
        conn = self.connect()
        caller_provided_task_id = task_id is not None
        tid = task_id or str(uuid.uuid4())
        now = _now()
        ca = created_at or now
        ua = updated_at or now
        estimates_text = None if estimates is None else (
            estimates if isinstance(estimates, str) else _canonical(estimates)
        )
        input_text = None if input_data is None else (
            input_data if isinstance(input_data, str) else _canonical(input_data)
        )
        output_text = None if output_log is None else (
            output_log if isinstance(output_log, str) else _canonical(output_log)
        )

        if idempotency_key is not None:
            try:
                conn.execute("BEGIN IMMEDIATE")
                cur = conn.execute(
                    "INSERT INTO tasks (task_id, title, status, domain, estimates, "
                    "input_data, output_log, result_path, created_at, updated_at, "
                    "idempotency_key) VALUES (?,?,?,?,?,?,?,?,?,?,?) "
                    "ON CONFLICT(idempotency_key) WHERE idempotency_key IS NOT NULL "
                    "DO NOTHING",
                    (tid, title, status, domain, estimates_text, input_text,
                     output_text, result_path, ca, ua, idempotency_key),
                )
                if cur.rowcount == 0:
                    existing = conn.execute(
                        "SELECT task_id, idempotency_key FROM tasks "
                        "WHERE idempotency_key = ?",
                        (idempotency_key,),
                    ).fetchone()
                    conn.commit()
                    original_id = existing["task_id"] if existing else tid
                    if caller_provided_task_id and original_id != tid:
                        logger.warning(
                            "insert_task conflito de idempotência: key=%s original=%s caller=%s",
                            idempotency_key,
                            original_id,
                            tid,
                            extra={
                                "event": "persistence.insert_task.conflict",
                                "idempotency_key": idempotency_key,
                                "original_task_id": original_id,
                                "caller_task_id": tid,
                            },
                        )
                        raise TaskIdempotencyConflict(
                            "conflito de idempotência de task: mesma idempotency_key "
                            f"({idempotency_key!r}) já associada à task "
                            f"{original_id!r}; caller forneceu task_id diferente "
                            f"{tid!r}. Fusão silenciosa proibida (LAC-IDEMP-02/D4)."
                        )
                    logger.info(
                        "insert_task deduplicado para idempotency_key=%s (task_id=%s)",
                        idempotency_key,
                        original_id,
                        extra={
                            "event": "persistence.insert_task.deduplicated",
                            "idempotency_key": idempotency_key,
                            "task_id": original_id,
                        },
                    )
                    return InsertTaskResult(task_id=original_id, deduplicated=True)
                conn.commit()
            except TaskIdempotencyConflict:
                raise
            except Exception as exc:
                try:
                    conn.rollback()
                except Exception as rollback_exc:  # noqa: BLE001
                    logger.warning(
                        "rollback de insert_task falhou (ignorado): %s",
                        rollback_exc,
                        extra={
                            "event": "persistence.insert_task.rollback_failed",
                            "error": str(rollback_exc),
                        },
                    )
                logger.warning(
                    "insert_task falhou (idempotency_key=%s): %s",
                    idempotency_key,
                    exc,
                    extra={
                        "event": "persistence.insert_task.failed",
                        "idempotency_key": idempotency_key,
                        "error": str(exc),
                    },
                )
                raise
            return InsertTaskResult(task_id=tid, deduplicated=False)

        conn.execute(
            "INSERT INTO tasks (task_id, title, status, domain, estimates, "
            "input_data, output_log, result_path, created_at, updated_at, "
            "idempotency_key) VALUES (?,?,?,?,?,?,?,?,?,?,?)",
            (tid, title, status, domain, estimates_text, input_text,
             output_text, result_path, ca, ua, None),
        )
        conn.commit()
        return InsertTaskResult(task_id=tid, deduplicated=False)

    def get_task(self, task_id: str | InsertTaskResult) -> dict[str, Any] | None:
        conn = self.connect()
        tid = self._task_id_arg(task_id)
        cur = conn.execute("SELECT * FROM tasks WHERE task_id = ?", (tid,))
        row = cur.fetchone()
        if row is None:
            return None
        return self._row_to_task(row)

    def list_tasks(
        self, *, status: str | None = None, domain: str | None = None
    ) -> list[dict[str, Any]]:
        conn = self.connect()
        query = "SELECT * FROM tasks"
        params: list[Any] = []
        clauses: list[str] = []
        if status is not None:
            clauses.append("status = ?")
            params.append(status)
        if domain is not None:
            clauses.append("domain = ?")
            params.append(domain)
        if clauses:
            query += " WHERE " + " AND ".join(clauses)
        query += " ORDER BY created_at ASC"
        cur = conn.execute(query, params)
        return [self._row_to_task(r) for r in cur.fetchall()]

    def update_task(self, task_id: str | InsertTaskResult, **fields: Any) -> bool:
        if "idempotency_key" in fields:
            raise ValueError(
                "update_task não permite alterar idempotency_key (LAC-IDEMP-02/D4): "
                "mudança silenciosa proibida para evitar ambiguidade."
            )
        allowed = {"title", "status", "domain", "estimates", "input_data",
                   "output_log", "result_path"}
        sets: list[str] = []
        params: list[Any] = []
        for key, value in fields.items():
            if key not in allowed:
                continue
            if (key in ("estimates", "input_data", "output_log") and value is not None
                    and not isinstance(value, str)):
                value = _canonical(value)
            sets.append(f"{key} = ?")
            params.append(value)
        if not sets:
            return False
        sets.append("updated_at = ?")
        params.append(_now())
        params.append(self._task_id_arg(task_id))
        conn = self.connect()
        cur = conn.execute(
            f"UPDATE tasks SET {', '.join(sets)} WHERE task_id = ?", params
        )
        conn.commit()
        return cur.rowcount > 0

    @staticmethod
    def _row_to_task(row: sqlite3.Row) -> dict[str, Any]:
        def _load(v: Any) -> Any:
            if v is None:
                return None
            try:
                return json.loads(v)
            except (json.JSONDecodeError, TypeError):
                return v

        idempotency_key = None
        try:
            idempotency_key = row["idempotency_key"]
        except (KeyError, IndexError):
            idempotency_key = None

        return {
            "task_id": row["task_id"],
            "title": row["title"],
            "status": row["status"],
            "domain": row["domain"],
            "estimates": _load(row["estimates"]),
            "input_data": _load(row["input_data"]),
            "output_log": _load(row["output_log"]),
            "result_path": row["result_path"],
            "idempotency_key": idempotency_key,
            "created_at": row["created_at"],
            "updated_at": row["updated_at"],
        }

    # ---------------------------------------------------------------- decisions
    def insert_decision(
        self,
        *,
        decision_id: str | None = None,
        status: str = "pending",
        classe: str | None = None,
        evidencia: Any = None,
        lacunas: Any = None,
        created_at: str | None = None,
    ) -> str:
        conn = self.connect()
        did = decision_id or str(uuid.uuid4())
        ca = created_at or _now()
        evidencia_text = None if evidencia is None else (
            evidencia if isinstance(evidencia, str) else _canonical(evidencia)
        )
        lacunas_text = None if lacunas is None else (
            lacunas if isinstance(lacunas, str) else _canonical(lacunas)
        )
        conn.execute(
            "INSERT INTO decisions (decision_id, status, classe, evidencia, "
            "lacunas, created_at) VALUES (?,?,?,?,?,?)",
            (did, status, classe, evidencia_text, lacunas_text, ca),
        )
        conn.commit()
        return did

    def get_decision(self, decision_id: str) -> dict[str, Any] | None:
        conn = self.connect()
        cur = conn.execute(
            "SELECT * FROM decisions WHERE decision_id = ?", (decision_id,)
        )
        row = cur.fetchone()
        if row is None:
            return None
        return self._row_to_decision(row)

    def list_decisions(self, *, status: str | None = None) -> list[dict[str, Any]]:
        conn = self.connect()
        query = "SELECT * FROM decisions"
        params: list[Any] = []
        if status is not None:
            query += " WHERE status = ?"
            params.append(status)
        query += " ORDER BY created_at ASC"
        cur = conn.execute(query, params)
        return [self._row_to_decision(r) for r in cur.fetchall()]

    def update_decision(self, decision_id: str, **fields: Any) -> bool:
        allowed = {"status", "classe", "evidencia", "lacunas"}
        sets: list[str] = []
        params: list[Any] = []
        for key, value in fields.items():
            if key not in allowed:
                continue
            if key in ("evidencia", "lacunas") and value is not None and not isinstance(value, str):
                value = _canonical(value)
            sets.append(f"{key} = ?")
            params.append(value)
        if not sets:
            return False
        params.append(decision_id)
        conn = self.connect()
        cur = conn.execute(
            f"UPDATE decisions SET {', '.join(sets)} WHERE decision_id = ?", params
        )
        conn.commit()
        return cur.rowcount > 0

    @staticmethod
    def _row_to_decision(row: sqlite3.Row) -> dict[str, Any]:
        def _load(v: Any) -> Any:
            if v is None:
                return None
            try:
                return json.loads(v)
            except (json.JSONDecodeError, TypeError):
                return v

        return {
            "decision_id": row["decision_id"],
            "status": row["status"],
            "classe": row["classe"],
            "evidencia": _load(row["evidencia"]),
            "lacunas": _load(row["lacunas"]),
            "created_at": row["created_at"],
        }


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


# Aliases
PersistenceStore = PersistenceDB
SqlitePersistence = PersistenceDB
Persistence = PersistenceDB
SQLiteStore = PersistenceDB
EventLog = PersistenceDB
SQLitePersistence = PersistenceDB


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
    db = PersistenceDB(path=path)
    db.connect()
    return db


def create_db(path: str | Path | None = None) -> PersistenceDB:
    return create_persistence_db(path)


def create_test_db() -> PersistenceDB:
    return create_persistence_db(None)

