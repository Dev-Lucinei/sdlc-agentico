from __future__ import annotations

import json
import sqlite3
import tempfile
import uuid
from datetime import datetime, timezone
from pathlib import Path

import pytest

from src.persistence import create_persistence_db, create_test_db
from src.sdlc_cli.audit_task import _render_text, _resolve_db, run_audit
from src.sdlc_cli.audit_task import main as audit_main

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
        {"task_id": TASK_ID, "correlation_id": CID,
         "decided_by": "Lucinei", "decided_at": "2026-11-19T00:00:00Z",
         "evidence": ["ev"]},
        idempotency_key="k-app",
    )
    db.insert_event(
        "state.transition",
        {"task_id": TASK_ID, "correlation_id": CID,
         "from_status": "done", "to_status": "completed",
         "autonomy_class": "A"},
        idempotency_key="k-tr",
    )


def test_valid_complete_pass() -> None:
    db = create_test_db()
    try:
        _seed_valid(db)
        result, code = run_audit(TASK_ID, db=db)
        assert result["verdict"] == "PASS", result
        assert code == 0
        assert all(c["status"] in ("PASS", "SKIP") for c in result["checks"])
    finally:
        db.close()


def test_nonexistent_no_task() -> None:
    db = create_test_db()
    try:
        result, code = run_audit("01ZZZZZZZZZZZZZZZZZZZZZZZZ", db=db)
        assert result["verdict"] == "NO_TASK"
        assert code == 0
    finally:
        db.close()


def test_broken_chain_fail() -> None:
    d = Path(tempfile.mkdtemp())
    f = d / "t.db"
    db2 = create_persistence_db(f)
    try:
        _seed_valid(db2)
        db2.close()
        conn = sqlite3.connect(f)
        cols = ("event_id, timestamp, event_type, payload, "
                "idempotency_key, hash_integrity")
        conn.execute(
            "INSERT INTO events (" + cols + ") VALUES (?,?,?,?,?,?)",
            (str(uuid.uuid4()),
             datetime.now(timezone.utc).isoformat(),
             "run.started",
             json.dumps({"task_id": TASK_ID}),
             "k-bad",
             "0" * 64),
        )
        conn.commit()
        conn.close()
        db3 = create_persistence_db(f)
        try:
            result, code = run_audit(TASK_ID, db=db3)
            assert result["verdict"] == "FAIL"
            assert code == 6
            assert any(
                c["n"] == 1 and c["status"] == "FAIL"
                for c in result["checks"]
            )
        finally:
            db3.close()
    finally:
        pass


def test_illegal_transition_fail() -> None:
    db = create_test_db()
    try:
        db.insert_task(task_id=TASK_ID, title="t", status="done")
        db.insert_event(
            "run.started",
            {"task_id": TASK_ID, "correlation_id": CID, "envelope": ENV},
            idempotency_key="k1",
        )
        db.insert_event(
            "run.done",
            {"task_id": TASK_ID, "correlation_id": CID, "evidencia": ["x"]},
            idempotency_key="k2",
        )
        db.insert_event(
            "state.transition",
            {"task_id": TASK_ID, "correlation_id": CID,
             "from_status": "done", "to_status": "approved"},
            idempotency_key="k3",
        )
        result, code = run_audit(TASK_ID, db=db)
        assert result["verdict"] == "FAIL"
        assert code == 6
        assert any(
            c["n"] == 5 and c["status"] == "FAIL"
            for c in result["checks"]
        )
    finally:
        db.close()


def test_run_done_no_evidence_fail() -> None:
    db = create_test_db()
    try:
        db.insert_task(task_id=TASK_ID, title="t", status="done")
        db.insert_event(
            "run.started",
            {"task_id": TASK_ID, "correlation_id": CID, "envelope": ENV},
            idempotency_key="k1",
        )
        db.insert_event(
            "run.done",
            {"task_id": TASK_ID, "correlation_id": CID},
            idempotency_key="k2",
        )
        result, code = run_audit(TASK_ID, db=db)
        assert result["verdict"] == "FAIL"
        assert code == 6
        assert any(
            c["n"] == 6 and c["status"] == "FAIL"
            for c in result["checks"]
        )
    finally:
        db.close()


def test_approval_no_decided_by_fail() -> None:
    db = create_test_db()
    try:
        db.insert_task(task_id=TASK_ID, title="t", status="done")
        db.insert_event(
            "run.started",
            {"task_id": TASK_ID, "correlation_id": CID, "envelope": ENV},
            idempotency_key="k1",
        )
        db.insert_event(
            "run.done",
            {"task_id": TASK_ID, "correlation_id": CID, "evidencia": ["x"]},
            idempotency_key="k2",
        )
        db.insert_event(
            "approval.granted",
            {"task_id": TASK_ID, "correlation_id": CID,
             "decided_at": "2026-11-19T00:00:00Z", "evidence": ["ev"]},
            idempotency_key="k3",
        )
        result, code = run_audit(TASK_ID, db=db)
        assert result["verdict"] == "FAIL"
        assert code == 6
        assert any(
            c["n"] == 7 and c["status"] == "FAIL"
            for c in result["checks"]
        )
    finally:
        db.close()


def test_replay_and_text() -> None:
    db = create_test_db()
    try:
        _seed_valid(db)
        result, code = run_audit(TASK_ID, db=db, replay=True)
        assert "timeline" in result
        txt = _render_text(result, replay=True)
        assert "Timeline:" in txt
        assert "Verdict:" in txt
    finally:
        db.close()


def test_incomplete_no_run_done() -> None:
    db = create_test_db()
    try:
        db.insert_task(task_id=TASK_ID, title="t", status="todo")
        db.insert_event(
            "run.started",
            {"task_id": TASK_ID, "correlation_id": CID, "envelope": ENV},
            idempotency_key="k1",
        )
        result, code = run_audit(TASK_ID, db=db)
        assert result["verdict"] == "INCOMPLETE"
        assert code == 0
    finally:
        db.close()


def test_audit_task_check7_missing_action_or_hiref_fail() -> None:
    db = create_test_db()
    try:
        db.insert_task(task_id=TASK_ID, title="t", status="done")
        db.insert_event(
            "run.started",
            {"task_id": TASK_ID, "correlation_id": CID, "envelope": ENV},
            idempotency_key="k1",
        )
        db.insert_event(
            "run.done",
            {"task_id": TASK_ID, "correlation_id": CID, "evidencia": ["x"]},
            idempotency_key="k2",
        )
        # approval.granted emitindo action mas sem human_interaction_ref
        db.insert_event(
            "approval.granted",
            {
                "task_id": TASK_ID,
                "correlation_id": CID,
                "decided_by": "Lucinei",
                "decided_at": "2026-11-23T00:00:00Z",
                "evidence": ["ev"],
                "action": "complete",
                # human_interaction_ref ausente
            },
            idempotency_key="k3",
        )
        result, code = run_audit(TASK_ID, db=db)
        assert result["verdict"] == "FAIL"
        assert code == 6
        ch7 = [c for c in result["checks"] if c["n"] == 7][0]
        assert ch7["status"] == "FAIL"
        assert any("human_interaction_ref" in v.get("reason", "") for v in result["violations"])
    finally:
        db.close()


def test_audit_task_main_cli_text_and_json(capsys: pytest.CaptureFixture[str]) -> None:
    fd, path = tempfile.mkstemp(suffix=".db")
    import os
    os.close(fd)
    db = create_persistence_db(path)
    try:
        _seed_valid(db)
        db.close()
        # Executa CLI via main com --json e apontando para o arquivo db
        code_json = audit_main(["audit-task", "--task-id", TASK_ID, "--db", path, "--json"])
        assert code_json == 0
        captured = capsys.readouterr()
        data = json.loads(captured.out)
        assert data["verdict"] == "PASS"

        # Executa CLI via main em formato texto com --replay
        code_txt = audit_main(["audit-task", "--task-id", TASK_ID, "--db", path, "--replay"])
        assert code_txt == 0
        captured_txt = capsys.readouterr()
        assert "Verdict: PASS" in captured_txt.out
        assert "Timeline:" in captured_txt.out
    finally:
        if os.path.exists(path):
            os.remove(path)


def test_audit_task_resolve_db_and_unhandled_command() -> None:
    # 1. unhandled command chama parser.print_help e sai com SystemExit 2 (argparse)
    with pytest.raises(SystemExit):
        audit_main(["other-command"])

    # 2. _resolve_db com arquivo inexistente cai em fallback test db
    db = _resolve_db("/caminho/nao/existente/db.sqlite")
    assert db is not None
    db.close()


def test_audit_task_env_var_and_coverage_branches(monkeypatch: pytest.MonkeyPatch) -> None:
    fd, path = tempfile.mkstemp(suffix=".db")
    import os
    os.close(fd)
    db = create_persistence_db(path)
    try:
        _seed_valid(db)
        db.close()
        monkeypatch.setenv("SDLC_DB_PATH", path)
        res, code = run_audit(TASK_ID)
        assert code == 0
        assert res["verdict"] == "PASS"
    finally:
        if os.path.exists(path):
            os.remove(path)


def test_audit_task_check8_duplicate_keyed_fail() -> None:
    from src.sdlc_cli.audit_task import _check_idempotency
    db = create_test_db()
    try:
        events = [
            {"idempotency_key": "k1", "event_id": "e1"},
            {"idempotency_key": "k1", "event_id": "e2"},
        ]
        res = _check_idempotency(db, events)
        assert res["status"] == "FAIL"
        assert "duplicada(s)" in res["details"]
    finally:
        db.close()
