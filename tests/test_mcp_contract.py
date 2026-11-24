"""Testes de contrato e protocolo básico para o servidor MCP (src.sdlc_mcp)."""

from __future__ import annotations

import io
import json
import unittest
from unittest.mock import patch

from src.sdlc_mcp.protocol import (
    INVALID_PARAMS,
    METHOD_NOT_FOUND,
    PARSE_ERROR,
    format_tool_content,
    parse_jsonrpc_message,
)
from src.sdlc_mcp.server import MCPServer, main


class TestMCPProtocol(unittest.TestCase):
    def test_parse_valid_message(self) -> None:
        raw = '{"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}}'
        data = parse_jsonrpc_message(raw)
        self.assertEqual(data["jsonrpc"], "2.0")
        self.assertEqual(data["id"], 1)
        self.assertEqual(data["method"], "initialize")

    def test_parse_invalid_json(self) -> None:
        with self.assertRaises(ValueError) as ctx:
            parse_jsonrpc_message("not-json")
        self.assertIn("Parse error", str(ctx.exception))

    def test_parse_missing_jsonrpc(self) -> None:
        with self.assertRaises(ValueError) as ctx:
            parse_jsonrpc_message('{"id": 1, "method": "foo"}')
        self.assertIn("Campo jsonrpc deve ser '2.0'", str(ctx.exception))

    def test_parse_empty_line(self) -> None:
        with self.assertRaises(ValueError) as ctx:
            parse_jsonrpc_message("   ")
        self.assertIn("Linha vazia", str(ctx.exception))

    def test_format_tool_content(self) -> None:
        normal = format_tool_content("hello")
        self.assertEqual(normal, {"content": [{"type": "text", "text": "hello"}]})
        err = format_tool_content("falha", is_error=True)
        self.assertTrue(err.get("isError"))


class TestMCPServer(unittest.TestCase):
    def setUp(self) -> None:
        self.server = MCPServer(db_path="/tmp/sdlc_test.db")

    def test_initialize_handshake(self) -> None:
        stdout_buf = io.StringIO()
        req = json.dumps({
            "jsonrpc": "2.0",
            "id": "init-1",
            "method": "initialize",
            "params": {"protocolVersion": "2024-11-05"},
        })
        with patch("sys.stdout", stdout_buf):
            self.server.handle_message(req)
        output = stdout_buf.getvalue().strip()
        data = json.loads(output)
        self.assertEqual(data["id"], "init-1")
        self.assertEqual(data["result"]["protocolVersion"], "2024-11-05")
        self.assertEqual(data["result"]["serverInfo"]["name"], "sdlc-mcp")

    def test_initialize_missing_protocol_version(self) -> None:
        stdout_buf = io.StringIO()
        req = json.dumps({
            "jsonrpc": "2.0",
            "id": "init-err",
            "method": "initialize",
            "params": {"clientInfo": {"name": "test-agent"}},
        })
        with patch("sys.stdout", stdout_buf):
            self.server.handle_message(req)
        output = stdout_buf.getvalue().strip()
        data = json.loads(output)
        self.assertEqual(data["id"], "init-err")
        self.assertIn("error", data)
        self.assertEqual(data["error"]["code"], INVALID_PARAMS)

    def test_initialized_notification(self) -> None:
        stdout_buf = io.StringIO()
        with patch("sys.stdout", stdout_buf):
            self.server.handle_message('{"jsonrpc": "2.0", "method": "notifications/initialized"}')
        self.assertEqual(stdout_buf.getvalue(), "")
        self.assertTrue(self.server._initialized)

    def test_invalid_json_handling(self) -> None:
        stdout_buf = io.StringIO()
        with patch("sys.stdout", stdout_buf):
            self.server.handle_message("invalid json content")
        data = json.loads(stdout_buf.getvalue().strip())
        self.assertIn("error", data)
        self.assertEqual(data["error"]["code"], PARSE_ERROR)

    def test_method_not_found(self) -> None:
        stdout_buf = io.StringIO()
        with patch("sys.stdout", stdout_buf):
            self.server.handle_message('{"jsonrpc": "2.0", "id": 99, "method": "unknown_action"}')
        data = json.loads(stdout_buf.getvalue().strip())
        self.assertEqual(data["error"]["code"], METHOD_NOT_FOUND)

    def test_tools_list_endpoint(self) -> None:
        stdout_buf = io.StringIO()
        req = json.dumps({
            "jsonrpc": "2.0",
            "id": "tools-1",
            "method": "tools/list",
            "params": {},
        })
        with patch("sys.stdout", stdout_buf):
            self.server.handle_message(req)
        output = stdout_buf.getvalue().strip()
        data = json.loads(output)
        self.assertEqual(data["id"], "tools-1")
        tools = data["result"]["tools"]
        self.assertEqual(len(tools), 4)

        names = {t["name"] for t in tools}
        expected_names = {
            "sdlc_get_task_status",
            "sdlc_list_tasks",
            "sdlc_audit_task",
            "sdlc_get_metrics",
        }
        self.assertEqual(names, expected_names)

        # Valida que todos os schemas possuem 'type': 'object'
        for tool in tools:
            self.assertIn("description", tool)
            schema = tool["inputSchema"]
            self.assertEqual(schema["type"], "object")
            self.assertIn("properties", schema)

    def test_empty_line_handling(self) -> None:
        stdout_buf = io.StringIO()
        with patch("sys.stdout", stdout_buf):
            self.server.handle_message("   \n")
        self.assertEqual(stdout_buf.getvalue(), "")

    def test_main_cli_help_or_run(self) -> None:
        # Testa chamada com stdin fechado
        with patch("sys.stdin", io.StringIO("")), patch("sys.stdout", io.StringIO()):
            ret = main(["--db", "/tmp/sdlc_test.db"])
            self.assertEqual(ret, 0)
