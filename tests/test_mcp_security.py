"""Testes de segurança centralizada MCP (DEC-045 / T3)."""

from __future__ import annotations

import json
from pathlib import Path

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
        (
            "sdlc_ingest_plan",
            {"tasks": [{"id": "t-1", "title": "T1"}], "correlation_id": "cid-sec-1"},
        ),
        ("sdlc_run_task", {"description": "Run", "correlation_id": "cid-sec-1"}),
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

def test_validate_db_path_rejects_symlink(tmp_path: Path) -> None:
    target = tmp_path / "real.db"
    target.write_text("", encoding="utf-8")
    link = tmp_path / "link.db"
    link.symlink_to(target)
    err = validate_db_path(str(link))
    assert err is not None
    assert "symlink" in err.lower()


@pytest.mark.parametrize(
    "tool_name,extra_args",
    [
        ("sdlc_get_task_status", {"task_id": "t-1"}),
        ("sdlc_list_tasks", {}),
        ("sdlc_audit_task", {"task_id": "t-1"}),
        ("sdlc_get_metrics", {}),
        (
            "sdlc_ingest_plan",
            {"tasks": [{"id": "t-1", "title": "T1"}], "correlation_id": "cid-symlink"},
        ),
        ("sdlc_run_task", {"description": "Run", "correlation_id": "cid-symlink"}),
        ("sdlc_replay_task", {"task_id": "t-1"}),
    ],
)
def test_all_7_mcp_tools_reject_symlink_db_path(
    tool_name: str, extra_args: dict[str, object], tmp_path: Path
) -> None:
    target = tmp_path / "real.db"
    target.write_text("", encoding="utf-8")
    link = tmp_path / "escape.db"
    link.symlink_to(target)
    args = {**extra_args, "db": str(link)}
    text, is_err = execute_tool(tool_name, args)
    assert is_err is True
    payload = json.loads(text)
    assert "symlink" in payload["error"].lower()


@pytest.mark.parametrize(
    "tool_name,extra_args",
    [
        ("sdlc_get_task_status", {"task_id": "t-1"}),
        ("sdlc_list_tasks", {}),
        ("sdlc_audit_task", {"task_id": "t-1"}),
        ("sdlc_get_metrics", {}),
        (
            "sdlc_ingest_plan",
            {"tasks": [{"id": "t-1", "title": "T1"}], "correlation_id": "cid-trav2"},
        ),
        ("sdlc_run_task", {"description": "Run", "correlation_id": "cid-trav2"}),
        ("sdlc_replay_task", {"task_id": "t-1"}),
    ],
)
def test_all_7_mcp_tools_reject_disguised_traversal_db_path(
    tool_name: str, extra_args: dict[str, object], tmp_path: Path
) -> None:
    # Traversal disfarçado via caminho com segmento interno .. (literal já bloqueado)
    # e variação com ./../
    args = {**extra_args, "db": str(tmp_path / "sub/../../escape.db")}
    text, is_err = execute_tool(tool_name, args)
    assert is_err is True
    payload = json.loads(text)
    err = payload["error"].lower()
    assert "traversal" in err or ".." in err or "symlink" in err or "invalido" in err


def test_mutable_tools_require_correlation_id(tmp_path: Path) -> None:
    db_path = str(tmp_path / "sec.db")
    # ingest sem correlation_id
    text_i, err_i = execute_tool(
        "sdlc_ingest_plan",
        {"tasks": [{"title": "X"}], "db": db_path},
    )
    assert err_i is True
    assert "correlation_id" in json.loads(text_i)["error"]

    # run_task sem correlation_id
    text_r, err_r = execute_tool(
        "sdlc_run_task",
        {"description": "X", "db": db_path},
    )
    assert err_r is True
    assert "correlation_id" in json.loads(text_r)["error"]
