"""Testes para correlation_scope() e propagação em entrypoints (T9, DEC-045 / P2)."""

from __future__ import annotations

import io
import json
from unittest.mock import patch

import pytest

from src.observability import (
    correlation_scope,
    get_correlation_id,
    set_correlation_id,
)


@pytest.fixture(autouse=True)
def _reset_correlation_id():
    set_correlation_id(None)
    yield
    set_correlation_id(None)


def test_correlation_scope_generates_new_id() -> None:
    """Sem argumento, correlation_scope gera um novo correlation_id."""
    assert get_correlation_id() is None
    with correlation_scope() as cid:
        assert isinstance(cid, str)
        assert len(cid) > 0
        assert get_correlation_id() == cid


def test_correlation_scope_uses_provided_id() -> None:
    """Com correlation_id fornecido, usa exatamente esse valor."""
    custom_id = "my-custom-correlation-id"
    with correlation_scope(custom_id) as cid:
        assert cid == custom_id
        assert get_correlation_id() == custom_id


def test_correlation_scope_restores_previous_id_on_exit() -> None:
    """Ao sair do scope, o correlation_id anterior é restaurado."""
    set_correlation_id("outer-id")
    with correlation_scope("inner-id") as cid:
        assert cid == "inner-id"
        assert get_correlation_id() == "inner-id"
    assert get_correlation_id() == "outer-id"


def test_correlation_scope_restores_none_on_exit() -> None:
    """Se não havia correlation_id antes, deve restaurar para None."""
    assert get_correlation_id() is None
    with correlation_scope("temp-id"):
        assert get_correlation_id() == "temp-id"
    assert get_correlation_id() is None


def test_correlation_scope_restores_on_exception() -> None:
    """O correlation_id é restaurado mesmo se uma exceção ocorrer dentro do scope."""
    set_correlation_id("before")
    with pytest.raises(RuntimeError, match="boom"):
        with correlation_scope("during"):
            assert get_correlation_id() == "during"
            raise RuntimeError("boom")
    assert get_correlation_id() == "before"


def test_correlation_scope_nested() -> None:
    """Scopes aninhados funcionam corretamente (cada um restaura o anterior)."""
    with correlation_scope("outer") as outer_cid:
        assert get_correlation_id() == "outer"
        with correlation_scope("inner") as inner_cid:
            assert get_correlation_id() == "inner"
            assert inner_cid == "inner"
        assert get_correlation_id() == "outer"
        assert outer_cid == "outer"


def test_correlation_scope_exported_in_all() -> None:
    """correlation_scope deve estar em __all__ de observability."""
    from src import observability
    assert "correlation_scope" in observability.__all__


def test_mcp_tools_call_propagates_correlation_id_from_args(tmp_path) -> None:
    """tools/call deve setar correlation_id do argumento no contexto durante execução."""
    from src.sdlc_mcp.server import MCPServer

    server = MCPServer(db_path=str(tmp_path / "corr.db"))
    seen: list[str | None] = []

    def fake_execute(name, arguments, default_db=None):
        seen.append(get_correlation_id())
        return json.dumps({"ok": True}), False

    out = io.StringIO()
    req = json.dumps({
        "jsonrpc": "2.0",
        "id": 1,
        "method": "tools/call",
        "params": {
            "name": "sdlc_get_metrics",
            "arguments": {"correlation_id": "cid-mcp-123"},
        },
    })
    with patch("sys.stdout", out), patch(
        "src.sdlc_mcp.server.execute_tool", side_effect=fake_execute
    ):
        server.handle_message(req)

    assert seen == ["cid-mcp-123"]
    resp = json.loads(out.getvalue().strip())
    assert resp["id"] == 1
    assert "result" in resp
    assert get_correlation_id() is None


def test_mcp_tools_call_generates_correlation_id_when_absent(tmp_path) -> None:
    """tools/call sem correlation_id deve gerar cid e expor no contexto."""
    from src.sdlc_mcp.server import MCPServer

    server = MCPServer(db_path=str(tmp_path / "corr.db"))
    seen: list[str | None] = []

    def fake_execute(name, arguments, default_db=None):
        seen.append(get_correlation_id())
        return json.dumps({"ok": True}), False

    out = io.StringIO()
    req = json.dumps({
        "jsonrpc": "2.0",
        "id": 2,
        "method": "tools/call",
        "params": {"name": "sdlc_get_metrics", "arguments": {}},
    })
    with patch("sys.stdout", out), patch(
        "src.sdlc_mcp.server.execute_tool", side_effect=fake_execute
    ):
        server.handle_message(req)

    assert len(seen) == 1
    assert isinstance(seen[0], str) and seen[0].strip()
    assert get_correlation_id() is None


def test_mcp_tools_call_stdout_purity_with_correlation(tmp_path) -> None:
    """Stdout MCP deve conter apenas JSON-RPC, mesmo com correlation_scope ativo."""
    from src.persistence import create_persistence_db
    from src.sdlc_mcp.server import MCPServer

    db_path = str(tmp_path / "corr.db")
    create_persistence_db(db_path)

    stdout_buf = io.StringIO()
    stderr_buf = io.StringIO()
    server = MCPServer(db_path=db_path, stdout_stream=stdout_buf, stderr_stream=stderr_buf)

    req = json.dumps({
        "jsonrpc": "2.0",
        "id": 10,
        "method": "tools/call",
        "params": {
            "name": "sdlc_get_metrics",
            "arguments": {"db": db_path, "correlation_id": "cid-purity"},
        },
    })
    server.handle_message(req)

    raw = stdout_buf.getvalue()
    lines = [line for line in raw.splitlines() if line.strip()]
    assert len(lines) == 1
    parsed = json.loads(lines[0])
    assert parsed["jsonrpc"] == "2.0"
    assert parsed["id"] == 10
    assert "result" in parsed
    assert "cid-purity" not in raw
