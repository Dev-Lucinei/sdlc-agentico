from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _run_cli(args: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-m", "sdlc_cli", *args],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )


def test_e4_trace_ponta_a_ponta_cli(tmp_path: Path) -> None:
    db_path = tmp_path / "e4-trace.db"

    # 1) cria run via CLI
    run = _run_cli([
        "run-task",
        "--description", "E4 trace ponta-a-ponta",
        "--db", str(db_path),
        "--autonomy-class", "A",
        "--json",
    ])
    assert run.returncode == 0, run.stdout + run.stderr
    run_data = json.loads(run.stdout)

    task_id = run_data["task_id"]
    correlation_id = run_data["correlation_id"]
    run_id = run_data.get("run_id")

    assert task_id
    assert correlation_id
    assert run_id, f"run_id ausente em run-task: {run_data.keys()}"
    assert run_data["status"] == "done"

    events = run_data.get("events_emitted") or []
    event_ids_by_type = run_data.get("event_ids_by_type") or {}
    assert any(e.get("event_type") == "run.started" for e in events)
    assert any(e.get("event_type") == "run.emitted" for e in events)
    assert any(e.get("event_type") == "run.done" for e in events)
    assert "run.started" in event_ids_by_type
    assert run_id in event_ids_by_type["run.started"]

    # 2) audita a task
    audit = _run_cli([
        "audit-task",
        "--task-id", task_id,
        "--db", str(db_path),
        "--json",
    ])
    assert audit.returncode in (0, 6), audit.stdout + audit.stderr
    audit_data = json.loads(audit.stdout)

    # 3) correlação ponta-a-ponta
    assert audit_data["task_id"] == task_id
    assert audit_data.get("correlation_id") == correlation_id
    assert audit_data.get("run_id") == run_id

    trace = audit_data.get("trace") or {}
    assert trace.get("task_id") == task_id
    assert trace.get("correlation_id") == correlation_id
    assert trace.get("run_id") == run_id

    trace_event_ids = trace.get("event_ids_by_type") or {}
    for etype in ("run.started", "run.emitted", "run.done"):
        assert etype in trace_event_ids, f"{etype} ausente no trace: {trace_event_ids}"
        assert trace_event_ids[etype], f"{etype} sem event_id no trace"

    # IDs de eventos batem com run-task
    for etype, ids in event_ids_by_type.items():
        for eid in ids:
            assert eid in trace_event_ids.get(etype, []), (
                f"event_id {eid} ({etype}) não encontrado no audit trace"
            )

    # summary validado/auditável
    assert trace.get("summary_id"), f"summary_id ausente no trace: {trace}"
    assert audit_data["verdict"] in ("PASS", "INCOMPLETE", "FAIL")
    # se PASS, summary validity check deve estar PASS/SKIP coerente; em caso normal PASS
    checks = {c["name"]: c["status"] for c in audit_data.get("checks", [])}
    assert checks.get("Summary validity") == "PASS", checks
    assert checks.get("Evidence presence") == "PASS", checks
    assert checks.get("Correlation chain") == "PASS", checks
    assert audit_data["verdict"] == "PASS", audit_data


def test_e4_trace_runner_and_audit_inprocess(tmp_path: Path) -> None:
    from src.persistence import PersistenceDB
    from src.runner import run_task
    from src.sdlc_cli.audit_task import run_audit

    db_path = tmp_path / "e4-inproc.db"
    run_data = run_task(
        description="E4 inproc trace",
        db_path=str(db_path),
        autonomy_class="A",
    )

    task_id = run_data["task_id"]
    correlation_id = run_data["correlation_id"]
    run_id = run_data["run_id"]
    assert task_id and correlation_id and run_id

    audit_data, code = run_audit(task_id=task_id, db_path=str(db_path))
    assert code == 0, audit_data
    assert audit_data["verdict"] == "PASS"
    assert audit_data["correlation_id"] == correlation_id
    assert audit_data["run_id"] == run_id
    trace = audit_data["trace"]
    assert trace["task_id"] == task_id
    assert trace["correlation_id"] == correlation_id
    assert trace["run_id"] == run_id
    assert trace["summary_id"]
    assert "run.started" in trace["event_ids_by_type"]
    assert "run.emitted" in trace["event_ids_by_type"]
    assert "run.done" in trace["event_ids_by_type"]

    # confirmação direta no DB: run.started event_id == run_id
    with PersistenceDB(str(db_path)) as db:
        events = [e for e in db.list_events() if (e.get("payload") or {}).get("task_id") == task_id]
    started = [e for e in events if e.get("event_type") == "run.started"]
    assert started and started[0]["event_id"] == run_id
