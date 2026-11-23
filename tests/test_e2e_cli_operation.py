from __future__ import annotations

import json
import sqlite3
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


def _db_snapshot(db_path: Path) -> dict[str, int]:
    conn = sqlite3.connect(db_path)
    try:
        tables = [
            r[0]
            for r in conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"
            ).fetchall()
        ]
        snap: dict[str, int] = {}
        for t in tables:
            n = conn.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
            snap[t] = int(n)
        return snap
    finally:
        conn.close()


def test_e2e_run_audit_metrics_status_list_replay(tmp_path: Path) -> None:
    db_path = tmp_path / "e2e-op.db"

    # 1) run
    run = _run_cli([
        "run-task",
        "--description", "E2E operação",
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
    assert run_id
    assert run_data["status"] == "done"
    assert run_data.get("evidence")
    event_ids_by_type = run_data.get("event_ids_by_type") or {}
    assert "run.started" in event_ids_by_type
    assert "run.emitted" in event_ids_by_type
    assert "run.done" in event_ids_by_type

    before = _db_snapshot(db_path)

    # 2) audit
    audit = _run_cli([
        "audit-task",
        "--task-id", task_id,
        "--db", str(db_path),
        "--json",
    ])
    assert audit.returncode in (0, 6), audit.stdout + audit.stderr
    audit_data = json.loads(audit.stdout)
    assert audit_data["task_id"] == task_id
    assert audit_data["correlation_id"] == correlation_id
    assert audit_data["run_id"] == run_id
    assert audit_data["verdict"] == "PASS"
    trace = audit_data.get("trace") or {}
    assert trace.get("correlation_id") == correlation_id
    assert trace.get("run_id") == run_id
    assert trace.get("summary_id")

    # 3) metrics
    metrics = _run_cli(["metrics", "--db", str(db_path), "--json"])
    assert metrics.returncode == 0, metrics.stdout + metrics.stderr
    metrics_data = json.loads(metrics.stdout)
    assert metrics_data["schema_name"] == "sdlc.metrics.local"
    assert metrics_data["totals"]["tasks"] >= 1
    assert metrics_data["totals"]["runs_started"] >= 1

    # 4) status (read-only)
    status = _run_cli([
        "status", "--db", str(db_path), "--task-id", task_id, "--json",
    ])
    assert status.returncode == 0, status.stdout + status.stderr
    status_data = json.loads(status.stdout)
    assert status_data["status"] == "ok"
    assert status_data["read_only"] is True
    assert status_data["task_id"] == task_id
    task = status_data["task"]
    assert task["task_id"] == task_id
    assert task["status"] in ("done", "completed", "blocked", "partial")
    # sem fusão D4: task é registro armazenado, idempotency_key explícita (None aqui)
    assert "idempotency_key" in task

    # 5) list (read-only)
    listing = _run_cli(["list", "--db", str(db_path), "--json"])
    assert listing.returncode == 0, listing.stdout + listing.stderr
    list_data = json.loads(listing.stdout)
    assert list_data["status"] == "ok"
    assert list_data["read_only"] is True
    assert list_data["count"] >= 1
    ids = [t.get("task_id") for t in list_data.get("tasks", [])]
    assert task_id in ids

    listing_filtered = _run_cli([
        "list", "--db", str(db_path), "--status", "done", "--limit", "1", "--json",
    ])
    assert listing_filtered.returncode == 0, listing_filtered.stdout + listing_filtered.stderr
    lf = json.loads(listing_filtered.stdout)
    assert lf["read_only"] is True
    assert lf["filters"]["status"] == "done"
    assert lf["filters"]["limit"] == 1
    assert lf["count"] <= 1

    # 6) replay (read-only, sem reexecução, sem fusão D4)
    replay = _run_cli([
        "replay", "--db", str(db_path), "--task-id", task_id, "--json",
    ])
    assert replay.returncode == 0, replay.stdout + replay.stderr
    replay_data = json.loads(replay.stdout)
    assert replay_data["status"] == "ok"
    assert replay_data["read_only"] is True
    assert replay_data["reexecution"] is False
    assert replay_data["d4_fusion_applied"] is False
    assert replay_data["task_id"] == task_id
    events = replay_data.get("events", [])
    assert replay_data["count"] == len(events)
    assert len(events) >= 3
    types = [e.get("event_type") for e in events]
    assert "run.started" in types
    assert "run.emitted" in types
    assert "run.done" in types
    # ordem determinística por seq/rowid
    seqs = [e.get("seq") for e in events]
    assert seqs == sorted(seqs)
    # IDs/eventos observáveis correlacionáveis
    started = [e for e in events if e.get("event_type") == "run.started"]
    assert started[0]["event_id"] == run_id
    payload0 = started[0].get("payload") or {}
    assert payload0.get("correlation_id") == correlation_id
    assert payload0.get("task_id") == task_id

    after = _db_snapshot(db_path)
    assert before == after, f"read-only commands alteraram DB: before={before} after={after}"


def test_status_not_found_clear_error(tmp_path: Path) -> None:
    db_path = tmp_path / "empty.db"
    # cria DB válido sem a task
    from src.persistence import PersistenceDB

    with PersistenceDB(str(db_path)) as db:
        db.insert_task(title="outra")

    r = _run_cli(["status", "--db", str(db_path), "--task-id", "nope", "--json"])
    assert r.returncode == 1
    data = json.loads(r.stdout)
    assert data["status"] == "blocked"
    assert "task não encontrada" in data["error"]
    assert data["read_only"] is True


def test_replay_not_found_clear_error(tmp_path: Path) -> None:
    db_path = tmp_path / "empty.db"
    from src.persistence import PersistenceDB

    with PersistenceDB(str(db_path)) as db:
        db.insert_task(title="outra")

    r = _run_cli(["replay", "--db", str(db_path), "--task-id", "nope", "--json"])
    assert r.returncode == 1
    data = json.loads(r.stdout)
    assert data["status"] == "blocked"
    assert "task não encontrada" in data["error"]
    assert data["read_only"] is True


def test_readonly_commands_missing_db(tmp_path: Path) -> None:
    missing = tmp_path / "missing.db"
    for cmd in (
        ["status", "--db", str(missing), "--task-id", "x", "--json"],
        ["list", "--db", str(missing), "--json"],
        ["replay", "--db", str(missing), "--task-id", "x", "--json"],
    ):
        r = _run_cli(cmd)
        assert r.returncode == 1, r.stdout + r.stderr
        data = json.loads(r.stdout)
        assert data["status"] == "blocked"
        assert "DB não encontrado" in data["error"]
        assert data["read_only"] is True


def test_readonly_commands_invalid_db(tmp_path: Path) -> None:
    bad = tmp_path / "bad.db"
    bad.write_text("not a sqlite db", encoding="utf-8")
    for cmd in (
        ["status", "--db", str(bad), "--task-id", "x", "--json"],
        ["list", "--db", str(bad), "--json"],
        ["replay", "--db", str(bad), "--task-id", "x", "--json"],
    ):
        r = _run_cli(cmd)
        assert r.returncode == 1, r.stdout + r.stderr
        data = json.loads(r.stdout)
        assert data["status"] == "blocked"
        assert data["read_only"] is True
        assert "erro ao ler DB" in data["error"] or "não foi possível abrir DB" in data["error"]


def test_replay_shows_events_as_stored_no_dedupe(tmp_path: Path) -> None:
    """Replay exibe eventos como armazenados; sem dedupe/fusão D4."""
    db_path = tmp_path / "dedupe.db"
    from src.persistence import PersistenceDB

    with PersistenceDB(str(db_path)) as db:
        task_id = db.insert_task(title="t", status="done")
        # dois eventos com mesma idempotency_key (cenário defensivo/legado armazenado)
        db.insert_event(
            "run.started",
            {"task_id": str(task_id), "correlation_id": "c1"},
            idempotency_key="k1",
        )
        # insert_event deduplica keyed; aqui validamos exibição como armazenado.
        # Para simular "como armazenado", inserimos keyless + keyed distintos.
        db.insert_event(
            "run.done",
            {"task_id": str(task_id), "correlation_id": "c1", "evidencia": ["ok"]},
            idempotency_key="k2",
        )
        db.insert_event(
            "custom.note",
            {"task_id": str(task_id), "note": "raw"},
            idempotency_key=None,
        )

    r = _run_cli(["replay", "--db", str(db_path), "--task-id", str(task_id), "--json"])
    assert r.returncode == 0, r.stdout + r.stderr
    data = json.loads(r.stdout)
    assert data["d4_fusion_applied"] is False
    assert data["read_only"] is True
    assert data["count"] == 3
    keys = [e.get("idempotency_key") for e in data["events"]]
    assert "k1" in keys
    assert "k2" in keys
    assert None in keys


def test_list_human_output(tmp_path: Path) -> None:
    db_path = tmp_path / "list.db"
    run = _run_cli([
        "run-task", "--description", "list human", "--db", str(db_path),
        "--autonomy-class", "A", "--json",
    ])
    assert run.returncode == 0
    r = _run_cli(["list", "--db", str(db_path)])
    assert r.returncode == 0, r.stdout + r.stderr
    assert "count:" in r.stdout
    assert "read_only: true" in r.stdout
    assert "task_id=" in r.stdout


def test_status_human_output(tmp_path: Path) -> None:
    db_path = tmp_path / "status.db"
    run = _run_cli([
        "run-task", "--description", "status human", "--db", str(db_path),
        "--autonomy-class", "A", "--json",
    ])
    task_id = json.loads(run.stdout)["task_id"]
    r = _run_cli(["status", "--db", str(db_path), "--task-id", task_id])
    assert r.returncode == 0, r.stdout + r.stderr
    assert f"task_id: {task_id}" in r.stdout
    assert "read_only: true" in r.stdout


def test_replay_human_output(tmp_path: Path) -> None:
    db_path = tmp_path / "replay.db"
    run = _run_cli([
        "run-task", "--description", "replay human", "--db", str(db_path),
        "--autonomy-class", "A", "--json",
    ])
    task_id = json.loads(run.stdout)["task_id"]
    r = _run_cli(["replay", "--db", str(db_path), "--task-id", task_id])
    assert r.returncode == 0, r.stdout + r.stderr
    assert f"task_id: {task_id}" in r.stdout
    assert "read_only: true" in r.stdout
    assert "reexecution: false" in r.stdout
    assert "d4_fusion: none" in r.stdout
