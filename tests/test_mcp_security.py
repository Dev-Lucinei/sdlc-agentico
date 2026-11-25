"""Testes de segurança centralizada MCP (DEC-045 / T3)."""

from __future__ import annotations

import json

import pytest

from src.sdlc_mcp.security import validate_db_path
from src.sdlc_mcp.tools import execute_tool


@pytest.mark.parametrize(
    "bad_path,expected_substr",
    [
        (None, "nao informado"),
        ("", "nao informado"),
        ("   ", "nao informado"),
        ("../escape.db", "traversal"),
        ("/tmp/../escape.db", "traversal"),
        ("/tmp/not_a_db.txt", ".db"),
    ],
)
def test_validate_db_path_rejects_invalid_inputs(
    bad_path: object,
    expected_substr: str,
) -> None:
    err = validate_db_path(bad_path)
    assert err is not None
    assert expected_substr in err.lower()


def test_validate_db_path_accepts_valid_db() -> None:
    assert validate_db_path("/tmp/sdlc_valid.db") is None


@pytest.mark.parametrize(
    "tool_name,extra_args",
    [
        ("sdlc_get_task_status", {"task_id": "t-1"}),
        ("sdlc_list_tasks", {}),
        ("sdlc_audit_task", {"task_id": "t-1"}),
        ("sdlc_get_metrics", {}),
        ("sdlc_ingest_plan", {"tasks": [{"id": "t-1", "title": "T1"}]}),
        ("sdlc_run_task", {"description": "Run"}),
        ("sdlc_replay_task", {"task_id": "t-1"}),
    ],
)
def test_all_7_mcp_tools_enforce_db_path_security(
    tool_name: str,
    extra_args: dict[str, object],
) -> None:
    # Traversal '..' deve ser bloqueado em todas as 7 tools
    args_trav = {**extra_args, "db": "../escape.db"}
    text_trav, is_err_trav = execute_tool(tool_name, args_trav)
    assert is_err_trav is True
    payload_trav = json.loads(text_trav)
    assert "traversal" in payload_trav["error"].lower()

    # Extensão != .db deve ser bloqueada em todas as 7 tools
    args_ext = {**extra_args, "db": "/tmp/invalid.txt"}
    text_ext, is_err_ext = execute_tool(tool_name, args_ext)
    assert is_err_ext is True
    payload_ext = json.loads(text_ext)
    assert ".db" in payload_ext["error"].lower()
