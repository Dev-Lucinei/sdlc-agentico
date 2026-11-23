from __future__ import annotations

from pathlib import Path

from src.persistence import PersistenceDB
from src.runner import run_task


def _events_for_task(db: PersistenceDB, task_id: str) -> list[dict]:
    events = db.list_events()
    out = []
    for ev in events:
        payload = ev.get("payload") if isinstance(ev.get("payload"), dict) else {}
        if payload.get("task_id") == task_id:
            out.append(ev)
    return out


def test_run_task_creates_db_task_and_events(tmp_path: Path) -> None:
    db_path = tmp_path / "run.db"
    result = run_task(description="smoke", db_path=str(db_path), autonomy_class="A")

    assert db_path.exists()
    assert result["task_id"]
    assert result["correlation_id"]
    assert result["status"] == "done"
    assert result["evidence"]
    assert result["db_path"] == str(db_path)

    emitted_types = [e["event_type"] for e in result["events_emitted"]]
    assert "run.started" in emitted_types
    assert "run.emitted" in emitted_types
    assert "run.done" in emitted_types

    with PersistenceDB(str(db_path)) as db:
        task = db.get_task(result["task_id"])
        assert task is not None
        events = _events_for_task(db, result["task_id"])
        types = {e.get("event_type") for e in events}
        assert "run.started" in types
        assert "run.emitted" in types
        assert "run.done" in types


def test_run_task_correlation_consistent(tmp_path: Path) -> None:
    db_path = tmp_path / "run.db"
    result = run_task(description="corr", db_path=str(db_path), autonomy_class="A")
    cid = result["correlation_id"]
    assert cid

    with PersistenceDB(str(db_path)) as db:
        events = _events_for_task(db, result["task_id"])
        for ev in events:
            payload = ev.get("payload") if isinstance(ev.get("payload"), dict) else {}
            if "correlation_id" in payload:
                assert payload["correlation_id"] == cid


def test_run_task_summary_fields(tmp_path: Path) -> None:
    db_path = tmp_path / "run.db"
    result = run_task(description="summary check", db_path=str(db_path), autonomy_class="A")
    summary = result["summary"]
    assert summary["schema_name"] == "sdlc.subagent.summary"
    assert summary["schema_version"] == "1.0.0"
    assert summary["status"] in ("done", "blocked", "partial")
    assert summary["evidencia"]
    assert summary["objetivo"] == "summary check"
    assert isinstance(summary["machine_readable"], dict)
    assert summary["machine_readable"]["decision_id"]
    assert summary["machine_readable"]["evidencia"]


def test_run_task_blocked_for_c_no_approved(tmp_path: Path) -> None:
    db_path = tmp_path / "run.db"
    result = run_task(description="classe c", db_path=str(db_path), autonomy_class="C")

    assert result["status"] == "blocked"
    assert result["evidence"]
    assert result["summary"]["status"] == "blocked"
    assert result["summary"]["decisao_pendente"]

    with PersistenceDB(str(db_path)) as db:
        task = db.get_task(result["task_id"])
        assert task is not None
        assert task["status"] != "approved"
        events = _events_for_task(db, result["task_id"])
        assert not any(e.get("event_type") == "approval.granted" for e in events)
        # não deve haver transição para approved/completed indevida
        for ev in events:
            payload = ev.get("payload") if isinstance(ev.get("payload"), dict) else {}
            assert payload.get("to_status") != "approved"
            assert payload.get("to_status") != "completed"
