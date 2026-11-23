from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

from src.runner import run_task
from src.sdlc_cli.audit_task import run_audit

ROOT = Path(__file__).resolve().parents[1]


def _run_cli(args: list[str], cwd: Path = ROOT) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-m", "sdlc_cli", *args],
        cwd=cwd,
        capture_output=True,
        text=True,
    )


def _assert_run_metrics_shape(metrics: dict, *, expected_status: str, dedup: bool) -> None:
    assert isinstance(metrics, dict)
    assert isinstance(metrics.get("started_at"), str) and metrics["started_at"]
    assert isinstance(metrics.get("finished_at"), str) and metrics["finished_at"]
    assert isinstance(metrics.get("duration_ms"), int)
    assert metrics["duration_ms"] >= 0
    assert metrics.get("outcome") == expected_status
    assert metrics.get("status") == expected_status
    assert metrics.get("deduplicated_task") is dedup
    assert isinstance(metrics.get("reexecution"), bool)
    # sem PII/segredo: chaves esperadas apenas
    allowed = {
        "started_at", "finished_at", "duration_ms", "outcome", "status",
        "deduplicated_task", "reexecution", "task_idempotency_key",
    }
    assert set(metrics.keys()).issubset(allowed)


def test_run_task_returns_metrics(tmp_path: Path) -> None:
    db_path = tmp_path / "run.db"
    result = run_task(description="kpi smoke", db_path=str(db_path), autonomy_class="A")
    assert result["status"] == "done"
    _assert_run_metrics_shape(result["metrics"], expected_status="done", dedup=False)
    assert result["metrics"]["reexecution"] is False


def test_run_task_dedup_returns_metrics(tmp_path: Path) -> None:
    db_path = tmp_path / "run.db"
    key = "kpi-dedup-001"
    r1 = run_task(
        description="kpi dedup", db_path=str(db_path), autonomy_class="A",
        task_idempotency_key=key,
    )
    r2 = run_task(
        description="kpi dedup", db_path=str(db_path), autonomy_class="A",
        task_idempotency_key=key,
    )
    assert r1["deduplicated_task"] is False
    assert r2["deduplicated_task"] is True
    _assert_run_metrics_shape(r2["metrics"], expected_status="done", dedup=True)


def test_run_task_conflict_returns_metrics(tmp_path: Path) -> None:
    db_path = tmp_path / "run.db"
    key = "kpi-conflict-001"
    run_task(
        description="kpi conflict", db_path=str(db_path), autonomy_class="A",
        task_id="00000000-0000-0000-0000-000000000001",
        task_idempotency_key=key,
    )
    r2 = run_task(
        description="kpi conflict", db_path=str(db_path), autonomy_class="A",
        task_id="00000000-0000-0000-0000-000000000002",
        task_idempotency_key=key,
    )
    assert r2["status"] == "blocked"
    _assert_run_metrics_shape(r2["metrics"], expected_status="blocked", dedup=False)
    assert r2["metrics"]["task_idempotency_key"] == key


def test_cli_run_task_json_has_metrics(tmp_path: Path) -> None:
    db_path = tmp_path / "run.db"
    r = _run_cli([
        "run-task", "--description", "cli kpi", "--db", str(db_path),
        "--autonomy-class", "A", "--json",
    ])
    assert r.returncode == 0, r.stdout + r.stderr
    data = json.loads(r.stdout)
    _assert_run_metrics_shape(data["metrics"], expected_status="done", dedup=False)


def test_audit_task_json_has_audit_duration(tmp_path: Path) -> None:
    db_path = tmp_path / "run.db"
    run = run_task(description="audit kpi", db_path=str(db_path), autonomy_class="A")
    result, code = run_audit(task_id=run["task_id"], db_path=str(db_path))
    assert code == 0
    assert isinstance(result.get("audit_duration_ms"), int)
    assert result["audit_duration_ms"] >= 0
    assert isinstance(result.get("metrics"), dict)
    assert isinstance(result["metrics"].get("audit_duration_ms"), int)
    assert result["metrics"]["audit_duration_ms"] >= 0


def test_cli_audit_task_json_has_audit_duration(tmp_path: Path) -> None:
    db_path = tmp_path / "run.db"
    run = _run_cli([
        "run-task", "--description", "audit cli", "--db", str(db_path),
        "--autonomy-class", "A", "--json",
    ])
    assert run.returncode == 0, run.stdout + run.stderr
    task_id = json.loads(run.stdout)["task_id"]
    audit = _run_cli([
        "audit-task", "--task-id", task_id, "--db", str(db_path), "--json",
    ])
    assert audit.returncode == 0, audit.stdout + audit.stderr
    data = json.loads(audit.stdout)
    assert isinstance(data.get("audit_duration_ms"), int)
    assert data["audit_duration_ms"] >= 0
    assert data["metrics"]["audit_duration_ms"] == data["audit_duration_ms"]


def test_metrics_subcommand_aggregates(tmp_path: Path) -> None:
    db_path = tmp_path / "run.db"
    # duas runs concluídas
    run_task(description="m1", db_path=str(db_path), autonomy_class="A")
    run_task(description="m2", db_path=str(db_path), autonomy_class="A")
    # uma bloqueada (classe C)
    run_task(description="m3", db_path=str(db_path), autonomy_class="C")
    # dedupe/reexecução observável
    key = "kpi-metrics-dedup"
    run_task(description="m4", db_path=str(db_path), autonomy_class="A", task_idempotency_key=key)
    run_task(description="m4", db_path=str(db_path), autonomy_class="A", task_idempotency_key=key)
    # reexecução: mesmo task_id, correlation_id diferente
    tid = "00000000-0000-0000-0000-0000000000aa"
    run_task(
        description="m5",
        db_path=str(db_path),
        autonomy_class="A",
        task_id=tid,
        correlation_id="01K8Z3Q7M2N4P6R8T0V1W2X3A1",
    )
    run_task(
        description="m5",
        db_path=str(db_path),
        autonomy_class="A",
        task_id=tid,
        correlation_id="01K8Z3Q7M2N4P6R8T0V1W2X3A2",
    )

    r = _run_cli(["metrics", "--db", str(db_path), "--json"])
    assert r.returncode == 0, r.stdout + r.stderr
    data = json.loads(r.stdout)
    assert data["schema_name"] == "sdlc.metrics.local"
    assert data["scope"] == "local_observability_non_approved"
    totals = data["totals"]
    assert totals["tasks"] >= 5
    assert totals["runs_started"] >= 6  # inclui as duas execuções de tid
    assert totals["deduplicated_runs"] >= 1
    assert totals["reexecution_runs"] >= 1
    assert totals["reexecuted_tasks"] >= 1
    outcomes = data["outcomes"]
    assert outcomes["done"] >= 3
    assert outcomes["blocked"] >= 1
    assert set(outcomes.keys()) == {"done", "blocked", "partial", "failed"}
    lt = data["lead_time_ms"]
    assert isinstance(lt, dict)
    assert lt["count"] >= 1
    assert lt["avg_ms"] >= 0
    assert lt["min_ms"] >= 0
    assert lt["max_ms"] >= lt["min_ms"]
    # sem PII/segredo - campos de nível superior esperados
    assert "notes" in data


def test_metrics_subcommand_text_output(tmp_path: Path) -> None:
    db_path = tmp_path / "run.db"
    run_task(description="txt", db_path=str(db_path), autonomy_class="A")
    r = _run_cli(["metrics", "--db", str(db_path)])
    assert r.returncode == 0, r.stdout + r.stderr
    assert "runs_started" in r.stdout
    assert "outcomes" in r.stdout
    assert "lead_time_ms" in r.stdout


def test_metrics_subcommand_missing_db() -> None:
    r = _run_cli(["metrics", "--db", "/tmp/does-not-exist-kpi.db", "--json"])
    assert r.returncode == 1
    data = json.loads(r.stdout)
    assert data["status"] == "blocked"
