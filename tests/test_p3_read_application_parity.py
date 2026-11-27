from __future__ import annotations

import json
from pathlib import Path

from src.application.list_tasks import list_tasks_service
from src.application.metrics import get_metrics_service
from src.application.replay import replay_task_service
from src.application.status import get_task_status_service
from src.application.types import (
    ListTasksRequest,
    MetricsRequest,
    ReplayTaskRequest,
    TaskStatusRequest,
)
from src.persistence import PersistenceDB
from src.sdlc_cli.list_tasks import main as list_main
from src.sdlc_cli.metrics import main as metrics_main
from src.sdlc_cli.replay import main as replay_main
from src.sdlc_cli.status import main as status_main
from src.sdlc_mcp.tools.list_tasks import handle_list_tasks
from src.sdlc_mcp.tools.metrics import handle_get_metrics
from src.sdlc_mcp.tools.replay import handle_replay_task
from src.sdlc_mcp.tools.status import handle_get_task_status


def _mk_db(tmp_path: Path) -> Path:
    db_path = tmp_path / "t.db"
    with PersistenceDB(str(db_path)) as db:
        db.insert_task(task_id="t1", title="Task 1", status="done", domain="d")
        db.insert_task(task_id="t2", title="Task 2", status="blocked", domain="d")
        db.insert_event(
            "run.started", {"task_id": "t1", "correlation_id": "c1"}, event_id="e1"
        )
        db.insert_event(
            "run.done",
            {"task_id": "t1", "correlation_id": "c1", "evidencia": ["ok"]},
            event_id="e2",
        )
    return db_path


def test_status_service_and_adapters_parity(tmp_path: Path, capsys) -> None:
    db_path = str(_mk_db(tmp_path))

    svc = get_task_status_service(TaskStatusRequest(db_path=db_path, task_id="t1"))
    assert svc.ok is True
    assert svc.payload["task"]["task_id"] == "t1"

    cli_code = status_main(["--db", db_path, "--task-id", "t1", "--json"])
    cli_payload = json.loads(capsys.readouterr().out)
    assert cli_code == 0
    assert cli_payload["status"] == "ok"
    assert cli_payload["task"] == svc.payload["task"]
    assert cli_payload["read_only"] is True

    mcp_text, is_error = handle_get_task_status({"task_id": "t1", "db": db_path})
    mcp_payload = json.loads(mcp_text)
    assert is_error is False
    assert mcp_payload["schema_version"] == "1.0"
    assert mcp_payload["task_id"] == "t1"
    assert mcp_payload["status"] == "done"


def test_list_service_and_adapters_parity(tmp_path: Path, capsys) -> None:
    db_path = str(_mk_db(tmp_path))

    svc = list_tasks_service(ListTasksRequest(db_path=db_path, status="done", limit=10))
    assert svc.ok is True
    assert svc.payload["count"] == 1

    cli_code = list_main(["--db", db_path, "--status", "done", "--limit", "10", "--json"])
    cli_payload = json.loads(capsys.readouterr().out)
    assert cli_code == 0
    assert cli_payload["tasks"] == svc.payload["tasks"]
    assert cli_payload["filters"] == {"status": "done", "limit": 10}

    mcp_text, is_error = handle_list_tasks(
        {"db": db_path, "status": "done", "limit": 10}
    )
    mcp_payload = json.loads(mcp_text)
    assert is_error is False
    assert mcp_payload["schema_version"] == "1.0"
    assert mcp_payload["count"] == 1
    assert mcp_payload["tasks"] == svc.payload["tasks"]


def test_replay_service_and_adapters_parity(tmp_path: Path, capsys) -> None:
    db_path = str(_mk_db(tmp_path))

    svc = replay_task_service(ReplayTaskRequest(db_path=db_path, task_id="t1"))
    assert svc.ok is True
    assert svc.payload["count"] == 2

    cli_code = replay_main(["--db", db_path, "--task-id", "t1", "--json"])
    cli_payload = json.loads(capsys.readouterr().out)
    assert cli_code == 0
    assert cli_payload["events"] == svc.payload["events"]
    assert cli_payload["reexecution"] is False
    assert cli_payload["d4_fusion_applied"] is False

    mcp_text, is_error = handle_replay_task({"task_id": "t1", "db": db_path})
    mcp_payload = json.loads(mcp_text)
    assert is_error is False
    assert mcp_payload["schema_version"] == "1.0"
    assert mcp_payload["events"] == svc.payload["events"]
    assert mcp_payload["read_only"] is True


def test_metrics_service_and_adapters_parity(tmp_path: Path, capsys) -> None:
    db_path = str(_mk_db(tmp_path))

    svc = get_metrics_service(MetricsRequest(db_path=db_path))
    assert svc.ok is True
    assert svc.payload["schema_name"] == "sdlc.metrics.local"

    cli_code = metrics_main(["--db", db_path, "--json"])
    cli_payload = json.loads(capsys.readouterr().out)
    assert cli_code == 0
    assert cli_payload == svc.payload

    mcp_text, is_error = handle_get_metrics({"db": db_path})
    mcp_payload = json.loads(mcp_text)
    assert is_error is False
    assert mcp_payload["schema_version"] == "1.0"
    mcp_payload.pop("schema_version")
    expected = dict(svc.payload)
    expected.pop("schema_version", None)
    assert mcp_payload == expected


def test_status_not_found_parity(tmp_path: Path, capsys) -> None:
    db_path = str(_mk_db(tmp_path))

    svc = get_task_status_service(
        TaskStatusRequest(db_path=db_path, task_id="missing")
    )
    assert svc.ok is False
    assert svc.error_kind == "not_found"

    cli_code = status_main(["--db", db_path, "--task-id", "missing", "--json"])
    cli_payload = json.loads(capsys.readouterr().out)
    assert cli_code == 1
    assert cli_payload["status"] == "blocked"

    mcp_text, is_error = handle_get_task_status({"task_id": "missing", "db": db_path})
    mcp_payload = json.loads(mcp_text)
    assert is_error is True
    assert mcp_payload["status"] == "blocked"
    assert "Tarefa nao encontrada" in mcp_payload["error"]
