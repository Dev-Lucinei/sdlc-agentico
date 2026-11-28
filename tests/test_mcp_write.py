"""Testes de contrato e segurança (Threat Model DEC-043) para PROD-04."""

from __future__ import annotations

import json
from io import StringIO
from pathlib import Path

from src.sdlc_mcp.server import MCPServer


def _call_tool(server: MCPServer, out: StringIO, req_id: int, name: str, args: dict) -> dict:
    before = len(out.getvalue())
    server.handle_message(
        json.dumps({
            "jsonrpc": "2.0",
            "id": req_id,
            "method": "tools/call",
            "params": {"name": name, "arguments": args},
        })
    )
    raw = out.getvalue()[before:].strip()
    return json.loads(raw)


def test_run_task_class_a_completes_and_replay_works(tmp_path: Path) -> None:
    db_path = str(tmp_path / "prod04.db")
    out = StringIO()
    server = MCPServer(db_path=db_path, stdout_stream=out)

    resp = _call_tool(
        server,
        out,
        1,
        "sdlc_run_task",
        {
            "description": "Executar rotina local Classe A",
            "autonomy_class": "A",
            "task_idempotency_key": "run-a-001",
            "correlation_id": "cid-a-001",
        },
    )
    res = resp["result"]
    assert res.get("isError", False) is False
    payload = json.loads(res["content"][0]["text"])
    assert payload["task_status"] == "completed"
    assert "human_action_required" not in payload
    task_id = payload["task_id"]

    # Paridade: sdlc_replay_task retorna a trilha de eventos
    rep = _call_tool(server, out, 2, "sdlc_replay_task", {"task_id": task_id})
    rep_res = rep["result"]
    assert rep_res.get("isError", False) is False
    rep_payload = json.loads(rep_res["content"][0]["text"])
    assert rep_payload["read_only"] is True
    assert rep_payload["reexecution"] is False
    assert rep_payload["count"] >= 1


def test_run_task_class_c_blocks_with_hitl_payload(tmp_path: Path) -> None:
    db_path = str(tmp_path / "prod04_c.db")
    out = StringIO()
    server = MCPServer(db_path=db_path, stdout_stream=out)

    resp = _call_tool(
        server,
        out,
        1,
        "sdlc_run_task",
        {
            "description": "Operacao sensivel Classe C",
            "autonomy_class": "C",
            "correlation_id": "cid-c-001",
        },
    )
    res = resp["result"]
    assert res.get("isError", False) is False
    payload = json.loads(res["content"][0]["text"])
    assert payload["task_status"] == "blocked"
    hitl = payload["human_action_required"]
    assert hitl["approval_command"].startswith("python3 -m src.sdlc_cli approve-task")
    assert hitl["note"] == "Operational approval != PO value acceptance (DEC-039)"


def test_run_task_blocks_command_executor_and_bad_db_paths(tmp_path: Path) -> None:
    db_path = str(tmp_path / "prod04_sec.db")
    out = StringIO()
    server = MCPServer(db_path=db_path, stdout_stream=out)

    # 1. executor="command" bloqueado pelo Threat Model DEC-043
    r_cmd = _call_tool(
        server,
        out,
        1,
        "sdlc_run_task",
        {"description": "Tentativa command", "executor": "command", "correlation_id": "cid-sec-1"},
    )
    assert r_cmd["result"]["isError"] is True
    assert "bloqueado" in r_cmd["result"]["content"][0]["text"].lower()

    # 2. Path traversal '..' bloqueado
    r_trav = _call_tool(
        server,
        out,
        2,
        "sdlc_run_task",
        {"description": "Traversal", "db": "../escape.db", "correlation_id": "cid-sec-2"},
    )
    assert r_trav["result"]["isError"] is True
    assert "traversal" in r_trav["result"]["content"][0]["text"].lower()

    # 3. Extensão != .db bloqueada
    r_ext = _call_tool(
        server,
        out,
        3,
        "sdlc_run_task",
        {
            "description": "Extensao invalida",
            "db": str(tmp_path / "bad.txt"),
            "correlation_id": "cid-sec-3",
        },
    )
    assert r_ext["result"]["isError"] is True
    assert ".db" in r_ext["result"]["content"][0]["text"]

    # 4. Descrição vazia rejeitada
    r_desc = _call_tool(
        server, out, 4, "sdlc_run_task", {"description": "  ", "correlation_id": "cid-sec-4"}
    )
    assert r_desc["result"]["isError"] is True


def test_replay_task_not_found_and_missing_args(tmp_path: Path) -> None:
    db_path = str(tmp_path / "prod04_rep.db")
    out = StringIO()
    server = MCPServer(db_path=db_path, stdout_stream=out)

    r_missing = _call_tool(server, out, 1, "sdlc_replay_task", {})
    assert r_missing["result"]["isError"] is True

    r_not_found = _call_tool(server, out, 2, "sdlc_replay_task", {"task_id": "nao-existe"})
    assert r_not_found["result"]["isError"] is True
