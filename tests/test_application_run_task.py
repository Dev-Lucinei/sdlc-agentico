from __future__ import annotations

from pathlib import Path

import pytest

from src.application import RunTaskRequest, RunTaskResult, run_task_service
from src.application.run_task import run_task_service as run_task_service_direct


def test_run_task_service_done_returns_payload(tmp_path: Path) -> None:
    db_path = tmp_path / "run.db"
    result = run_task_service(
        RunTaskRequest(
            description="smoke app",
            db_path=str(db_path),
            autonomy_class="A",
            source="test",
        )
    )

    assert isinstance(result, RunTaskResult)
    assert result.ok is True
    assert result.error is None
    assert result.error_kind is None
    payload = result.payload
    assert payload["status"] == "done"
    assert payload["task_id"]
    assert payload["correlation_id"]
    assert payload["run_id"]
    assert payload["db_path"] == str(db_path)
    assert payload["events_emitted"]
    assert "event_ids_by_type" in payload
    assert "summary" in payload
    assert "summary_validation" in payload
    assert payload["deduplicated_task"] is False
    assert "metrics" in payload


def test_run_task_service_blocked_class_c(tmp_path: Path) -> None:
    db_path = tmp_path / "run.db"
    result = run_task_service(
        RunTaskRequest(
            description="classe c",
            db_path=str(db_path),
            autonomy_class="C",
        )
    )

    assert result.ok is False
    assert result.payload["status"] == "blocked"
    assert result.error_kind == "blocked"
    assert isinstance(result.error, str) and result.error


def test_run_task_service_dry_run_does_not_persist_db(tmp_path: Path) -> None:
    # dry_run deve usar DB temporário e reportar db_path None
    result = run_task_service(
        RunTaskRequest(
            description="dry",
            autonomy_class="A",
            dry_run=True,
            source="test",
        )
    )

    assert result.ok is True
    assert result.payload["status"] == "done"
    assert result.payload["dry_run"] is True
    assert result.payload["db_path"] is None
    # Nenhum arquivo .db residual esperado no tmp_path usado pelo teste
    assert list(tmp_path.glob("*.db")) == []


def test_run_task_service_dedup_by_task_idempotency_key(tmp_path: Path) -> None:
    db_path = tmp_path / "run.db"
    req = RunTaskRequest(
        description="same",
        db_path=str(db_path),
        autonomy_class="A",
        task_idempotency_key="APP-K1",
    )
    r1 = run_task_service(req)
    r2 = run_task_service(req)

    assert r1.payload["deduplicated_task"] is False
    assert r2.payload["deduplicated_task"] is True
    assert r2.ok is True
    assert r2.payload["task_id"] == r1.payload["task_id"]
    assert r2.payload["original_task_id"] == r1.payload["task_id"]
    assert r2.payload["task_idempotency_key"] == "APP-K1"


def test_run_task_service_conflict_returns_blocked_conflict(tmp_path: Path) -> None:
    db_path = tmp_path / "run.db"
    r1 = run_task_service(
        RunTaskRequest(
            description="a",
            db_path=str(db_path),
            autonomy_class="A",
            task_id="TASK-A",
            task_idempotency_key="K-CONFLICT",
        )
    )
    assert r1.ok is True

    r2 = run_task_service(
        RunTaskRequest(
            description="b",
            db_path=str(db_path),
            autonomy_class="A",
            task_id="TASK-B",
            task_idempotency_key="K-CONFLICT",
        )
    )
    assert r2.ok is False
    assert r2.payload["status"] == "blocked"
    assert r2.error_kind == "conflict"
    blocked_reason = str(r2.payload.get("blocked_reason") or "")
    assert "K-CONFLICT" in blocked_reason
    assert any("task_idempotency_conflict" in str(ev) for ev in r2.payload.get("evidence", []))
    assert r2.payload["deduplicated_task"] is False


def test_run_task_service_invalid_autonomy_raises() -> None:
    with pytest.raises(ValueError, match="autonomy_class inválida"):
        run_task_service(
            RunTaskRequest(
                description="x",
                autonomy_class="Z",  # type: ignore[arg-type]
            )
        )


def test_run_task_service_empty_description_raises() -> None:
    with pytest.raises(ValueError, match="description é obrigatória"):
        run_task_service(RunTaskRequest(description="  "))


def test_run_task_service_exports_from_application_package() -> None:
    # contrato de exportação da camada de aplicação
    assert run_task_service is run_task_service_direct


def test_run_task_service_command_executor(tmp_path: Path) -> None:
    db_path = tmp_path / "run.db"
    result = run_task_service(
        RunTaskRequest(
            description="command smoke",
            db_path=str(db_path),
            autonomy_class="A",
            executor_name="command",
            executor_kwargs={
                "whitelist": [["python3", "--version"]],
                "command": ["python3", "--version"],
                "dry_run": False,
            },
        )
    )

    assert result.ok is True
    assert result.payload["status"] == "done"


def test_run_task_service_dry_run_ignores_db_path(tmp_path: Path) -> None:
    db_path = tmp_path / "should-not-be-used.db"
    result = run_task_service(
        RunTaskRequest(
            description="dry ignore db",
            db_path=str(db_path),
            autonomy_class="A",
            dry_run=True,
        )
    )

    assert result.ok is True
    assert result.payload["dry_run"] is True
    assert result.payload["db_path"] is None
    assert not db_path.exists()
