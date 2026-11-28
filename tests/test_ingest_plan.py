"""Testes de contrato e integração da ingestão em lote PROD-03 (DEC-042)."""

from __future__ import annotations

import json
import subprocess
import sys
from io import StringIO
from pathlib import Path

import pytest

from src.ingest import MAX_PLAN_TASKS, ingest_plan, parse_plan_file, validate_ingest_plan
from src.persistence import PersistenceDB
from src.sdlc_cli.__main__ import main as cli_main
from src.sdlc_mcp.server import MCPServer


def test_schema_rejects_non_dict() -> None:
    with pytest.raises(ValueError, match="objeto"):
        validate_ingest_plan(["not-a-dict"])


def test_schema_rejects_missing_schema_version() -> None:
    with pytest.raises(ValueError, match="schema_version"):
        validate_ingest_plan({"tasks": [{"title": "T1"}]})


def test_schema_rejects_empty_tasks() -> None:
    with pytest.raises(ValueError, match="tasks"):
        validate_ingest_plan({"schema_version": "1", "tasks": []})


def test_schema_rejects_over_limit() -> None:
    tasks = [{"title": f"T{i}"} for i in range(MAX_PLAN_TASKS + 1)]
    with pytest.raises(ValueError, match=str(MAX_PLAN_TASKS)):
        validate_ingest_plan({"schema_version": "1", "tasks": tasks})


def test_schema_rejects_missing_title() -> None:
    with pytest.raises(ValueError, match="title"):
        validate_ingest_plan({"schema_version": "1", "tasks": [{}]})


def test_schema_rejects_invalid_autonomy_class() -> None:
    with pytest.raises(ValueError, match="autonomy_class"):
        validate_ingest_plan({
            "schema_version": "1",
            "tasks": [{"title": "T1", "autonomy_class": "Z"}],
        })


def test_parse_plan_file_json_and_md_toml_and_md_json(tmp_path: Path) -> None:
    json_file = tmp_path / "plan.json"
    json_file.write_text(
        json.dumps({"schema_version": "1", "tasks": [{"title": "T1"}]}),
        encoding="utf-8",
    )
    assert parse_plan_file(json_file)["schema_version"] == "1"

    md_toml = tmp_path / "plan.md"
    md_toml.write_text(
        '+++\nschema_version = "1"\n[[tasks]]\ntitle = "T2"\n+++\nCorpo\n',
        encoding="utf-8",
    )
    assert parse_plan_file(md_toml)["tasks"][0]["title"] == "T2"

    md_json = tmp_path / "plan_json.md"
    md_json.write_text(
        '---json\n{"schema_version": "1", "tasks": [{"title": "T3"}]}\n---\n',
        encoding="utf-8",
    )
    assert parse_plan_file(md_json)["tasks"][0]["title"] == "T3"


def test_ingest_plan_inserts_and_deduplicates(tmp_path: Path) -> None:
    db_path = str(tmp_path / "sdlc.db")
    tasks = [
        {"title": "T1", "task_idempotency_key": "k-1", "autonomy_class": "B"},
        {"title": "T2", "task_idempotency_key": "k-2"},
    ]
    res1 = ingest_plan(tasks, db_path=db_path)
    assert res1["total"] == 2
    assert res1["inserted"] == 2
    assert res1["deduplicated"] == 0
    assert res1["rolled_back"] is False

    res2 = ingest_plan(tasks, db_path=db_path)
    assert res2["inserted"] == 0
    assert res2["deduplicated"] == 2
    assert res2["tasks"][0]["task_id"] == res1["tasks"][0]["task_id"]


def test_ingest_plan_conflict_on_divergent_title_and_task_id(tmp_path: Path) -> None:
    db_path = str(tmp_path / "sdlc.db")
    ingest_plan(
        [{"title": "Original", "task_id": "id-orig", "task_idempotency_key": "k-conf"}],
        db_path=db_path,
    )

    # Mesmo key, title diferente -> conflict
    res_title = ingest_plan(
        [{"title": "Outro titulo", "task_idempotency_key": "k-conf"}],
        db_path=db_path,
    )
    assert res_title["conflict"] == 1
    assert res_title["tasks"][0]["status"] == "conflict"

    # Mesmo key, task_id diferente -> TaskIdempotencyConflict -> conflict
    res_id = ingest_plan(
        [{"title": "Original", "task_id": "id-outro", "task_idempotency_key": "k-conf"}],
        db_path=db_path,
    )
    assert res_id["conflict"] == 1
    assert res_id["tasks"][0]["status"] == "conflict"


def test_ingest_plan_atomic_rollback(tmp_path: Path) -> None:
    db_path = str(tmp_path / "sdlc.db")
    res = ingest_plan([{"title": "T1"}, {"title": ""}], db_path=db_path)
    assert res["error"] >= 1
    assert res["rolled_back"] is True
    assert res["inserted"] == 0

    db = PersistenceDB(path=Path(db_path))
    conn = db.connect()
    try:
        rows = conn.execute("SELECT COUNT(*) AS cnt FROM tasks").fetchone()
        assert rows["cnt"] == 0
    finally:
        db.close()


def test_cli_ingest_plan_json_and_invalid_schema(tmp_path: Path) -> None:
    db_path = tmp_path / "sdlc.db"
    plan_ok = tmp_path / "plan.json"
    plan_ok.write_text(
        json.dumps({"schema_version": "1", "tasks": [{"title": "CLI Task"}]}),
        encoding="utf-8",
    )
    proc = subprocess.run(
        [
            sys.executable,
            "-m",
            "src.sdlc_cli",
            "ingest-plan",
            "--plan-file",
            str(plan_ok),
            "--db",
            str(db_path),
            "--json",
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 0
    payload = json.loads(proc.stdout)
    assert payload["inserted"] == 1

    plan_bad = tmp_path / "bad.json"
    plan_bad.write_text('{"tasks": []}', encoding="utf-8")
    rc_bad = cli_main([
        "ingest-plan",
        "--plan-file",
        str(plan_bad),
        "--db",
        str(db_path),
    ])
    assert rc_bad == 10


def test_mcp_ingest_plan_tool_success_and_error(tmp_path: Path) -> None:
    db_path = str(tmp_path / "sdlc.db")
    out = StringIO()
    server = MCPServer(db_path=db_path, stdout_stream=out)

    # Sucesso
    server.handle_message(
        json.dumps({
            "jsonrpc": "2.0",
            "id": 10,
            "method": "tools/call",
            "params": {
                "name": "sdlc_ingest_plan",
                "arguments": {
                    "tasks": [
                        {"title": "MCP Task 1", "task_idempotency_key": "mcp-k1"},
                    ],
                    "correlation_id": "cid-mcp-1",
                },
            },
        })
    )
    # Erro de validação (tasks vazio)
    server.handle_message(
        json.dumps({
            "jsonrpc": "2.0",
            "id": 11,
            "method": "tools/call",
            "params": {
                "name": "sdlc_ingest_plan",
                "arguments": {"tasks": []},
            },
        })
    )

    lines = [json.loads(line) for line in out.getvalue().strip().splitlines()]
    assert len(lines) == 2

    res_ok = lines[0]["result"]
    assert res_ok.get("isError", False) is False
    data_ok = json.loads(res_ok["content"][0]["text"])
    assert data_ok["inserted"] == 1

    res_err = lines[1]["result"]
    assert res_err["isError"] is True


def test_cli_ingest_plan_text_output(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    db_path = tmp_path / "sdlc.db"
    plan_ok = tmp_path / "plan.json"
    plan_ok.write_text(
        json.dumps({"schema_version": "1", "tasks": [{"title": "Text Task"}]}),
        encoding="utf-8",
    )
    rc = cli_main(["ingest-plan", "--plan-file", str(plan_ok), "--db", str(db_path)])
    assert rc == 0
    captured = capsys.readouterr()
    assert "inserted=1" in captured.out
