"""Testes da camada application para ingestão (Fatia 0-1, P3)."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from src.application import IngestPlanRequest, IngestPlanResult, ingest_plan_service
from src.ingest import ingest_plan


def test_ingest_plan_service_with_tasks_matches_domain(tmp_path: Path) -> None:
    db_path = str(tmp_path / "app.db")
    tasks = [
        {"title": "T1", "task_idempotency_key": "k1", "autonomy_class": "A"},
        {"title": "T2", "description": "desc"},
    ]

    expected = ingest_plan(tasks, db_path=str(tmp_path / "domain.db"))
    result = ingest_plan_service(
        IngestPlanRequest(tasks=tasks, db_path=db_path, source="test")
    )

    assert isinstance(result, IngestPlanResult)
    assert result.ok is True
    assert result.error is None
    assert result.error_kind is None
    assert result.payload["total"] == expected["total"]
    assert result.payload["inserted"] == expected["inserted"]
    assert result.payload["deduplicated"] == expected["deduplicated"]
    assert result.payload["conflict"] == expected["conflict"]
    assert result.payload["error"] == expected["error"]
    assert result.payload["rolled_back"] == expected["rolled_back"]
    assert [t["status"] for t in result.payload["tasks"]] == [
        t["status"] for t in expected["tasks"]
    ]


def test_ingest_plan_service_with_raw_plan(tmp_path: Path) -> None:
    db_path = str(tmp_path / "raw.db")
    raw_plan = {"schema_version": "1", "tasks": [{"title": "Raw"}]}
    result = ingest_plan_service(IngestPlanRequest(raw_plan=raw_plan, db_path=db_path))

    assert result.ok is True
    assert result.payload["inserted"] == 1


def test_ingest_plan_service_with_plan_file(tmp_path: Path) -> None:
    db_path = str(tmp_path / "file.db")
    plan_file = tmp_path / "plan.json"
    plan_file.write_text(
        json.dumps({"schema_version": "1", "tasks": [{"title": "From file"}]}),
        encoding="utf-8",
    )

    result = ingest_plan_service(
        IngestPlanRequest(plan_file=plan_file, db_path=db_path)
    )

    assert result.ok is True
    assert result.payload["inserted"] == 1
    assert result.payload["tasks"][0]["title"] == "From file"


def test_ingest_plan_service_validation_error(tmp_path: Path) -> None:
    db_path = str(tmp_path / "bad.db")
    result = ingest_plan_service(
        IngestPlanRequest(raw_plan={"tasks": []}, db_path=db_path)
    )

    assert result.ok is False
    assert result.error_kind == "validation"
    assert result.payload["status"] == "error"
    assert "schema_version" in (result.error or "")


def test_ingest_plan_service_io_error(tmp_path: Path) -> None:
    db_path = str(tmp_path / "io.db")
    missing = tmp_path / "missing.json"
    result = ingest_plan_service(IngestPlanRequest(plan_file=missing, db_path=db_path))

    assert result.ok is False
    assert result.error_kind == "io"
    assert result.payload["status"] == "error"
    assert "não encontrado" in (result.error or "").lower() or "nao encontrado" in (
        result.error or ""
    ).lower()


@pytest.mark.parametrize(
    "req",
    [
        IngestPlanRequest(db_path="x.db"),
        IngestPlanRequest(tasks=[], raw_plan={"schema_version": "1", "tasks": []}, db_path="x.db"),
    ],
)
def test_ingest_plan_service_requires_exactly_one_input(req: IngestPlanRequest) -> None:
    result = ingest_plan_service(req)
    assert result.ok is False
    assert result.error_kind == "validation"
    assert "exatamente um" in (result.error or "")


def test_ingest_plan_service_missing_db_path(tmp_path: Path) -> None:
    result = ingest_plan_service(IngestPlanRequest(tasks=[{"title": "T"}], db_path=""))
    assert result.ok is False
    assert result.error_kind == "validation"


def test_application_ingest_has_no_transport_imports() -> None:
    import inspect

    import src.application.ingest as app_ingest

    source = inspect.getsource(app_ingest)
    assert "sdlc_cli" not in source
    assert "sdlc_mcp" not in source
    assert "argparse" not in source
    assert "jsonrpc" not in source


def test_ingest_plan_service_rolled_back_is_not_ok(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import src.ingest as ingest_mod

    original_insert = ingest_mod.PersistenceDB.insert_task
    calls = {"n": 0}

    def flaky_insert(self, **kwargs):  # type: ignore[no-untyped-def]
        calls["n"] += 1
        if calls["n"] == 2:
            raise RuntimeError("falha simulada")
        return original_insert(self, **kwargs)

    monkeypatch.setattr(ingest_mod.PersistenceDB, "insert_task", flaky_insert)

    db_path = str(tmp_path / "rb.db")
    result = ingest_plan_service(
        IngestPlanRequest(tasks=[{"title": "T1"}, {"title": "T2"}], db_path=db_path)
    )

    assert result.ok is False
    assert result.error_kind is None
    assert result.payload["rolled_back"] is True
    assert result.payload["error"] >= 1


def test_mcp_ingest_is_error_on_rolled_back(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import src.ingest as ingest_mod
    from src.sdlc_mcp.tools.ingest import handle_ingest_plan

    original_insert = ingest_mod.PersistenceDB.insert_task
    calls = {"n": 0}

    def flaky_insert(self, **kwargs):  # type: ignore[no-untyped-def]
        calls["n"] += 1
        if calls["n"] == 2:
            raise RuntimeError("falha simulada")
        return original_insert(self, **kwargs)

    monkeypatch.setattr(ingest_mod.PersistenceDB, "insert_task", flaky_insert)

    db_path = str(tmp_path / "rb.db")
    payload_str, is_error = handle_ingest_plan(
        {
            "tasks": [{"title": "T1"}, {"title": "T2"}],
            "db": db_path,
            "correlation_id": "cid-rb-1",
        },
        default_db=None,
    )
    payload = json.loads(payload_str)
    assert is_error is True
    assert payload["rolled_back"] is True
    assert payload["schema_version"] == "1.0"
