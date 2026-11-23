from __future__ import annotations

import json
import sqlite3
import subprocess
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path

from src.persistence import (
    PersistenceDB,
    PersistenceIntegrityError,
    compute_hash,
    create_persistence_db,
    dedupe_events_by_key,
)
from src.sdlc_cli.audit_task import _events_for_task, run_audit

ROOT = Path(__file__).resolve().parents[1]
ENV = json.loads((ROOT / ".agents/examples/envelope-valid.json").read_text())
SUM = json.loads((ROOT / ".agents/examples/subagent-summary-valid.json").read_text())

TASK_ID = "01K8Z3Q7M2N4P6R8T0V1W2X3B1"
CID = "01K8Z3Q7M2N4P6R8T0V1W2X3A0"


def _seed_valid(db):
    db.insert_task(task_id=TASK_ID, title="t", status="done")
    db.insert_event(
        "run.started",
        {"task_id": TASK_ID, "correlation_id": CID, "envelope": ENV},
        idempotency_key="k-start",
    )
    db.insert_event(
        "run.emitted",
        {"task_id": TASK_ID, "correlation_id": CID, "summary": SUM},
        idempotency_key="k-emit",
    )
    db.insert_event(
        "run.done",
        {"task_id": TASK_ID, "correlation_id": CID, "evidencia": ["path/x"]},
        idempotency_key="k-done",
    )
    db.insert_event(
        "approval.granted",
        {
            "task_id": TASK_ID,
            "correlation_id": CID,
            "decided_by": "Lucinei",
            "decided_at": "2026-11-19T00:00:00Z",
            "evidence": ["ev"],
        },
        idempotency_key="k-app",
    )
    db.insert_event(
        "state.transition",
        {
            "task_id": TASK_ID,
            "correlation_id": CID,
            "from_status": "done",
            "to_status": "completed",
            "autonomy_class": "A",
        },
        idempotency_key="k-tr",
    )


def _insert_raw_duplicate(db_path: Path, *, task_id: str, idempotency_key: str) -> str:
    """Insere duplicata keyed raw (mesma idempotency_key, event_id/payload distintos).

    Mantém hash chain válida. Simula reentrega lida: remove o índice UNIQUE
    parcial de idempotency_key para permitir a duplicata física defensiva.
    """
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute("DROP INDEX IF EXISTS ux_events_idempotency_key")
    row = conn.execute(
        "SELECT timestamp, hash_integrity FROM events ORDER BY rowid DESC LIMIT 1"
    ).fetchone()
    prev_ts = row["timestamp"] if row is not None else ""
    prev_hash = row["hash_integrity"] if row is not None else ""
    eid = str(uuid.uuid4())
    ts = datetime.now(timezone.utc).isoformat()
    payload = {
        "task_id": task_id,
        "correlation_id": CID,
        "evidencia": ["reentrega-lida"],
        "note": "duplicate-payload",
    }
    payload_text = json.dumps(payload, ensure_ascii=False, separators=(",", ":"), sort_keys=True)
    h = compute_hash(payload, prev_ts, prev_hash)
    conn.execute(
        "INSERT INTO events "
        "(event_id, timestamp, event_type, payload, idempotency_key, hash_integrity) "
        "VALUES (?,?,?,?,?,?)",
        (eid, ts, "run.done", payload_text, idempotency_key, h),
    )
    conn.commit()
    conn.close()
    return eid


def _open_db_tolerant_duplicates(db_path: Path) -> PersistenceDB:
    """Abre DB permitindo cenário defensivo com duplicatas keyed pré-existentes."""
    db = PersistenceDB(path=db_path)
    orig_ensure = db._ensure_schema

    def _ensure(conn):
        try:
            orig_ensure(conn)
        except PersistenceIntegrityError:
            conn.commit()

    db._ensure_schema = _ensure  # type: ignore[method-assign]
    db.connect()
    return db

def test_d2_audit_task_dedupes_keyed_duplicates_in_consumer() -> None:
    """D2: DB com duplicata keyed (reentrega lida) -> consumidor deduplica defensivamente."""
    d = Path(__import__("tempfile").mkdtemp())
    db_path = d / "d2.db"
    db = create_persistence_db(db_path)
    try:
        _seed_valid(db)
        db.close()

        dup_id = _insert_raw_duplicate(db_path, task_id=TASK_ID, idempotency_key="k-done")

        db2 = _open_db_tolerant_duplicates(db_path)
        try:
            result, code = run_audit(TASK_ID, db=db2)
            assert code == 0, result
            assert result["verdict"] == "PASS", result
            # visão deduplicada: primeira ocorrência vence, duplicata colapsada
            assert result["chain_summary"]["events_raw"] > result["chain_summary"]["events"]
            assert result["chain_summary"]["dedupe_applied"] is True
            c8 = next(c for c in result["checks"] if c["n"] == 8)
            assert c8["status"] == "PASS"
            assert "colapsada(s) por dedupe defensivo" in c8["details"]
            # duplicata não aparece na timeline/visão
            ev_ids = [e.get("event_id") for e in db2.list_events() if e.get("event_id")]
            assert dup_id in ev_ids  # está no DB bruto
            deduped = _events_for_task(db2, TASK_ID)
            deduped_ids = {e.get("event_id") for e in deduped}
            assert dup_id not in deduped_ids
        finally:
            db2.close()
    finally:
        pass


def test_d2_audit_task_dedupe_is_idempotent() -> None:
    """D2: reexecutar mesma leitura/fluxo => mesmo resultado (prova de idempotência)."""
    d = Path(__import__("tempfile").mkdtemp())
    db_path = d / "d2-idem.db"
    db = create_persistence_db(db_path)
    try:
        _seed_valid(db)
        db.close()
        _insert_raw_duplicate(db_path, task_id=TASK_ID, idempotency_key="k-done")

        db2 = _open_db_tolerant_duplicates(db_path)
        try:
            r1, c1 = run_audit(TASK_ID, db=db2, replay=True)
            r2, c2 = run_audit(TASK_ID, db=db2, replay=True)
            assert c1 == c2 == 0
            # audit_duration_ms/metrics.audit_duration_ms são aditivos e voláteis;
            # idempotência semântica do audit é validada sobre o restante.
            v1, v2 = dict(r1), dict(r2)
            for v in (v1, v2):
                v.pop("audit_duration_ms", None)
                v.pop("metrics", None)
            assert v1 == v2
        finally:
            db2.close()
    finally:
        pass


def test_d2_keyless_events_not_collapsed() -> None:
    """Contrato D2: keyless (idempotency_key None) passam todos, sem colapsar entre si."""
    events = [
        {"event_id": "e1", "event_type": "run.note", "idempotency_key": None, "payload": {}},
        {"event_id": "e2", "event_type": "run.note", "idempotency_key": None, "payload": {}},
    ]
    out = dedupe_events_by_key(events)
    assert len(out) == 2
    assert out is not events


def test_d2_cli_e2e_audit_task_reports_deduped_consumer(tmp_path: Path) -> None:
    """D2 E2E CLI: wiring real via subprocess; saída reporta dedupe defensivo."""
    db_path = tmp_path / "d2-cli.db"
    db = create_persistence_db(db_path)
    try:
        _seed_valid(db)
        db.close()
        _insert_raw_duplicate(db_path, task_id=TASK_ID, idempotency_key="k-done")

        cmd = [
            sys.executable,
            "-m",
            "sdlc_cli",
            "audit-task",
            "--task-id",
            TASK_ID,
            "--db",
            str(db_path),
            "--json",
        ]
        p1 = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, check=False)
        p2 = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, check=False)
        assert p1.returncode == 0, p1.stdout + p1.stderr
        assert p2.returncode == 0, p2.stdout + p2.stderr
        r1 = json.loads(p1.stdout)
        r2 = json.loads(p2.stdout)
        assert r1["verdict"] == "PASS"
        assert r1["chain_summary"]["dedupe_applied"] is True
        assert r1["chain_summary"]["events_raw"] > r1["chain_summary"]["events"]
        c8 = next(c for c in r1["checks"] if c["n"] == 8)
        assert "colapsada(s) por dedupe defensivo" in c8["details"]
        # prova de idempotência CLI (campos de timing são aditivos/voláteis)
        v1, v2 = dict(r1), dict(r2)
        for v in (v1, v2):
            v.pop("audit_duration_ms", None)
            v.pop("metrics", None)
        assert v1 == v2
    finally:
        pass
