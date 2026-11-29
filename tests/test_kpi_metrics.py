from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

from src.persistence import PersistenceDB
from src.runner import run_task
from src.sdlc_cli import metrics as metrics_mod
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


def test_parse_iso_variants() -> None:
    assert metrics_mod._parse_iso(None) is None
    assert metrics_mod._parse_iso("") is None
    assert metrics_mod._parse_iso("   ") is None
    assert metrics_mod._parse_iso(123) is None
    assert metrics_mod._parse_iso("not-a-date") is None

    z = metrics_mod._parse_iso("2026-01-01T10:00:00Z")
    assert z is not None
    assert z.utcoffset() is not None
    assert z.isoformat().startswith("2026-01-01T10:00:00+00:00")

    tz = metrics_mod._parse_iso("2026-01-01T10:00:00+00:00")
    assert tz is not None
    assert tz == z


def test_duration_ms_variants() -> None:
    assert metrics_mod._duration_ms(None, "2026-01-01T00:00:01Z") is None
    assert metrics_mod._duration_ms("2026-01-01T00:00:00Z", None) is None
    assert metrics_mod._duration_ms("bad", "2026-01-01T00:00:01Z") is None
    assert metrics_mod._duration_ms("2026-01-01T00:00:02Z", "2026-01-01T00:00:01Z") is None
    assert metrics_mod._duration_ms("2026-01-01T00:00:00Z", "2026-01-01T00:00:01Z") == 1000


def test_open_db_validation(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="obrigatório"):
        metrics_mod._open_db(None)
    with pytest.raises(ValueError, match="obrigatório"):
        metrics_mod._open_db("")

    missing = tmp_path / "missing.db"
    with pytest.raises(FileNotFoundError, match="DB não encontrado"):
        metrics_mod._open_db(str(missing))


def test_open_db_valid_context_manager(tmp_path: Path) -> None:
    db_path = tmp_path / "ok.db"
    with PersistenceDB(path=db_path) as db:
        db.insert_task(title="t1")

    with metrics_mod._open_db(str(db_path)) as db:
        rows = db.list_tasks()
        assert len(rows) == 1
        assert rows[0]["title"] == "t1"


def test_collect_metrics_empty_db(tmp_path: Path) -> None:
    db_path = tmp_path / "empty.db"
    with PersistenceDB(path=db_path) as db:
        result = metrics_mod.collect_metrics(db=db)

    assert result["schema_name"] == "sdlc.metrics.local"
    assert result["schema_version"] == "1.0.0"
    assert result["totals"] == {
        "tasks": 0,
        "runs_started": 0,
        "runs_done": 0,
        "runs_with_outcome": 0,
        "deduplicated_runs": 0,
        "reexecution_runs": 0,
        "reexecuted_tasks": 0,
    }
    assert result["outcomes"] == {"done": 0, "blocked": 0, "partial": 0, "failed": 0}
    assert result["task_status_counts"] == {}
    assert result["lead_time_ms"] is None


def test_collect_metrics_edge_cases(tmp_path: Path) -> None:
    db_path = tmp_path / "edge.db"
    with PersistenceDB(path=db_path) as db:
        db.insert_task(task_id="t1", title="t1", status="done")
        db.insert_task(task_id="t2", title="t2", status="running")
        db.insert_task(task_id="t3", title="t3", status="todo")
        # status não-string: força via SQL para cobrir branch defensiva
        conn = db.connect()
        conn.execute("UPDATE tasks SET status = NULL WHERE task_id = ?", ("t3",))
        conn.commit()

        # event_type não-string ignorado
        db.insert_event(123, {"task_id": "t1"})  # type: ignore[arg-type]

        # payload não-dict em run.started/run.done deve ser tolerado
        db.insert_event("run.started", "not-a-dict", timestamp="2026-01-01T00:00:00Z")
        db.insert_event("run.done", ["not", "dict"], timestamp="2026-01-01T00:00:01Z")

        # started sem cid/tid válido ignorado no pareamento
        db.insert_event(
            "run.started",
            {"task_id": "t1"},
            timestamp="2026-01-01T00:00:00Z",
        )

        # started/done pareados, outcome não-string -> runs_with_outcome não incrementa
        db.insert_event(
            "run.started",
            {"task_id": "t1", "correlation_id": "c1"},
            timestamp="2026-01-01T00:00:00Z",
        )
        db.insert_event(
            "run.done",
            {"task_id": "t1", "correlation_id": "c1", "status": 123},
            timestamp="2026-01-01T00:00:01Z",
        )

        # outcome desconhecido vai para failed
        db.insert_event(
            "run.started",
            {"task_id": "t1", "correlation_id": "c2"},
            timestamp="2026-01-01T00:01:00Z",
        )
        db.insert_event(
            "run.done",
            {"task_id": "t1", "correlation_id": "c2", "status": "weird"},
            timestamp="2026-01-01T00:01:02Z",
        )

        # duração negativa ignorada (lead_time não deve receber -)
        db.insert_event(
            "run.started",
            {"task_id": "t2", "correlation_id": "c3"},
            timestamp="2026-01-01T00:02:10Z",
        )
        db.insert_event(
            "run.done",
            {"task_id": "t2", "correlation_id": "c3", "status": "done"},
            timestamp="2026-01-01T00:02:00Z",
        )

        # c4: blocked via result -> conta blocked e duração válida
        db.insert_event(
            "run.started",
            {"task_id": "t2", "correlation_id": "c4"},
            timestamp="2026-01-01T00:03:00Z",
        )
        db.insert_event(
            "run.done",
            {"task_id": "t2", "correlation_id": "c4", "result": "blocked"},
            timestamp="2026-01-01T00:03:01Z",
        )

        # deduplicated
        db.insert_event("run.deduplicated", {"task_id": "t1"})

        result = metrics_mod.collect_metrics(db=db)

    assert result["totals"]["tasks"] == 3
    assert result["totals"]["runs_started"] >= 5
    assert result["totals"]["runs_done"] >= 5
    # c1: outcome não-string -> não conta em runs_with_outcome
    # c2: outcome desconhecido -> failed
    # c3: done com delta negativo -> duração ignorada, outcome conta
    # c4: blocked via result -> conta blocked
    assert result["totals"]["runs_with_outcome"] == 3
    assert result["outcomes"]["failed"] == 1
    assert result["outcomes"]["done"] == 1
    assert result["outcomes"]["blocked"] == 1
    assert result["totals"]["deduplicated_runs"] == 1
    assert result["totals"]["reexecuted_tasks"] >= 1
    assert result["totals"]["reexecution_runs"] >= 3
    # t3 tem status NULL (não-string) -> ignorado
    assert result["task_status_counts"] == {"done": 1, "running": 1}
    assert result["lead_time_ms"] is not None
    # c1=1000ms (outcome não-string, mas duração válida), c2=2000ms, c3 negativo ignorado, c4=1000ms
    assert result["lead_time_ms"]["count"] == 3
    assert result["lead_time_ms"]["min_ms"] == 1000
    assert result["lead_time_ms"]["max_ms"] == 2000
    assert result["lead_time_ms"]["avg_ms"] == 1333


def test_emit_json(capsys: pytest.CaptureFixture[str]) -> None:
    metrics_mod._emit({"a": 1}, as_json=True)
    out = capsys.readouterr().out
    assert json.loads(out) == {"a": 1}


def test_emit_human_with_and_without_lead_time(capsys: pytest.CaptureFixture[str]) -> None:
    metrics_mod._emit(
        {
            "totals": {
                "tasks": 1,
                "runs_started": 2,
                "runs_done": 2,
                "deduplicated_runs": 0,
                "reexecution_runs": 1,
                "reexecuted_tasks": 1,
            },
            "outcomes": {"done": 2, "blocked": 0, "partial": 0, "failed": 0},
            "lead_time_ms": {"count": 2, "avg_ms": 10, "min_ms": 5, "max_ms": 15},
        },
        as_json=False,
    )
    out = capsys.readouterr().out
    assert "metrics (local, non-approved):" in out
    assert "  tasks: 1" in out
    assert "  outcomes:" in out
    assert "    - done: 2" in out
    assert "  lead_time_ms:" in out
    assert "    - avg_ms: 10" in out

    metrics_mod._emit(
        {
            "totals": {},
            "outcomes": {},
            "lead_time_ms": None,
        },
        as_json=False,
    )
    out2 = capsys.readouterr().out
    assert "  lead_time_ms: null" in out2


def test_build_parser() -> None:
    parser = metrics_mod._build_parser()
    args = parser.parse_args(["--db", "x.db", "--json"])
    assert args.db == "x.db"
    assert args.json is True


def test_main_success_json_and_human(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    db_path = tmp_path / "run.db"
    run_task(description="m", db_path=str(db_path), autonomy_class="A")

    code = metrics_mod.main(["--db", str(db_path), "--json"])
    out = capsys.readouterr().out
    assert code == 0
    data = json.loads(out)
    assert data["schema_name"] == "sdlc.metrics.local"

    code2 = metrics_mod.main(["--db", str(db_path)])
    out2 = capsys.readouterr().out
    assert code2 == 0
    assert "runs_started" in out2
    assert "lead_time_ms" in out2


def test_main_error_json_and_human(capsys: pytest.CaptureFixture[str]) -> None:
    code = metrics_mod.main(["--db", "/tmp/does-not-exist-metrics.db", "--json"])
    out = capsys.readouterr().out
    assert code == 1
    data = json.loads(out)
    assert data["status"] == "blocked"
    assert "DB não encontrado" in data["error"]

    code2 = metrics_mod.main(["--db", "/tmp/does-not-exist-metrics.db"])
    out2 = capsys.readouterr().out
    assert code2 == 1
    # comportamento atual: _emit formata como métricas; erro humano perde detalhes
    assert "metrics (local, non-approved):" in out2
    assert "lead_time_ms: null" in out2


def test_main_dispatch_metrics_via_cli_main(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    from src.sdlc_cli.__main__ import main as cli_main

    db_path = tmp_path / "run.db"
    run_task(description="dispatch", db_path=str(db_path), autonomy_class="A")
    code = cli_main(["metrics", "--db", str(db_path), "--json"])
    out = capsys.readouterr().out
    assert code == 0
    data = json.loads(out)
    assert data["schema_name"] == "sdlc.metrics.local"


def test_collect_metrics_started_without_done_is_ignored(tmp_path: Path) -> None:
    db_path = tmp_path / "nodone.db"
    with PersistenceDB(path=db_path) as db:
        db.insert_event(
            "run.started",
            {"task_id": "t1", "correlation_id": "c-no-done"},
            timestamp="2026-01-01T00:00:00Z",
        )
        result = metrics_mod.collect_metrics(db=db)

    assert result["totals"]["runs_started"] == 1
    assert result["totals"]["runs_done"] == 0
    assert result["totals"]["runs_with_outcome"] == 0
    assert result["lead_time_ms"] is None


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


# ---------------------------------------------------------------------------
# DEC-046 KPI contract (plano v3.1, casos 141-143)
# ---------------------------------------------------------------------------


def test_kpi_contract_humanos_null_quando_sem_schema(tmp_path: Path) -> None:
    """Caso 141: KPIs humanos/valor null até schema/fonte estruturada existir."""
    db_path = tmp_path / "kpi.db"
    run_task(description="kpi", db_path=str(db_path), autonomy_class="A")
    with PersistenceDB(path=db_path) as db:
        result = metrics_mod.collect_metrics(db=db)

    contract = result.get("kpi_contract")
    assert isinstance(contract, dict)
    assert contract.get("human_review_min") is None
    assert contract.get("po_acceptance_rate") is None
    assert contract.get("lead_time_value_days") is None
    assert contract.get("rework_iterations_human") is None
    assert contract.get("decision_ref") == "DEC-046/ADR-009 (3A)"
    assert contract.get("status") == "approved_contract_only"


def test_lead_time_tecnico_separado_de_valor(tmp_path: Path) -> None:
    """Caso 142: lead_time técnico vem de collect_metrics; separado do valor."""
    db_path = tmp_path / "kpi.db"
    run_task(description="kpi", db_path=str(db_path), autonomy_class="A")
    with PersistenceDB(path=db_path) as db:
        result = metrics_mod.collect_metrics(db=db)

    assert "lead_time_technical_ms" in result
    assert result["lead_time_technical_ms"] == result["lead_time_ms"]
    contract = result["kpi_contract"]
    assert contract["lead_time_technical_ms"] == result["lead_time_ms"]
    assert contract["lead_time_value_days"] is None


def test_lead_time_tecnico_null_quando_timestamps_ausentes(tmp_path: Path) -> None:
    """Caso 142: ausência de timestamps => null; sem fallback sintético."""
    db_path = tmp_path / "kpi.db"
    with PersistenceDB(path=db_path) as db:
        db.insert_event(
            "run.started",
            {"task_id": "t1", "correlation_id": "c-no-done"},
            timestamp="2026-01-01T00:00:00Z",
        )
        result = metrics_mod.collect_metrics(db=db)

    assert result["lead_time_ms"] is None
    assert result["lead_time_technical_ms"] is None
    assert result["kpi_contract"]["lead_time_technical_ms"] is None
    assert result["kpi_contract"]["lead_time_value_days"] is None


def test_kpi_contract_denominador_zero_e_db_ausente(tmp_path: Path) -> None:
    """Caso 143: po_acceptance_rate null sem fonte; DB ausente => política definida."""
    db_path = tmp_path / "empty.db"
    with PersistenceDB(path=db_path) as db:
        result = metrics_mod.collect_metrics(db=db)

    assert result["kpi_contract"]["po_acceptance_rate"] is None
    assert result["kpi_contract"]["human_review_min"] is None
    assert result["kpi_contract"]["lead_time_value_days"] is None
    assert result["kpi_contract"]["rework_iterations_human"] is None
    assert result["kpi_contract"]["rework_iterations_technical"] == 0

    # DB ausente: CLI já retorna blocked/error; política explícita no contrato.
    r = _run_cli(["metrics", "--db", str(tmp_path / "missing.db"), "--json"])
    assert r.returncode == 1
    data = json.loads(r.stdout)
    assert data["status"] == "blocked"
