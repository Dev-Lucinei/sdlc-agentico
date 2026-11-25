"""Testes de contrato e protocolo básico para o servidor MCP (src.sdlc_mcp)."""

from __future__ import annotations

import io
import json
import unittest
from unittest.mock import patch

from src.persistence import create_persistence_db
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
        self.assertEqual(len(tools), 7)

        names = {t["name"] for t in tools}
        expected_names = {
            "sdlc_get_task_status",
            "sdlc_list_tasks",
            "sdlc_audit_task",
            "sdlc_get_metrics",
            "sdlc_ingest_plan",
            "sdlc_run_task",
            "sdlc_replay_task",
        }
        self.assertEqual(names, expected_names)
        self.assertNotIn("sdlc_approve_task", names)

        # Valida que todos os schemas possuem 'type': 'object'
        for tool in tools:
            self.assertIn("description", tool)
            schema = tool["inputSchema"]
            self.assertEqual(schema["type"], "object")
            self.assertIn("properties", schema)

    def test_tools_call_unknown_tool(self) -> None:
        stdout_buf = io.StringIO()
        req = json.dumps({
            "jsonrpc": "2.0",
            "id": "call-unknown",
            "method": "tools/call",
            "params": {"name": "ferramenta_inexistente"},
        })
        with patch("sys.stdout", stdout_buf):
            self.server.handle_message(req)
        data = json.loads(stdout_buf.getvalue().strip())
        self.assertEqual(data["error"]["code"], METHOD_NOT_FOUND)

    def test_tools_call_missing_name(self) -> None:
        stdout_buf = io.StringIO()
        req = json.dumps({
            "jsonrpc": "2.0",
            "id": "call-noname",
            "method": "tools/call",
            "params": {},
        })
        with patch("sys.stdout", stdout_buf):
            self.server.handle_message(req)
        data = json.loads(stdout_buf.getvalue().strip())
        self.assertEqual(data["error"]["code"], INVALID_PARAMS)

    def test_tools_call_get_task_status_existing_and_hitl(self) -> None:
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = str(Path(tmpdir) / "test.db")
            db = create_persistence_db(db_path)
            db.insert_task(
                task_id="task-blocked-c",
                title="Tarefa Classe C para teste HITL",
                status="blocked",
            )

            # Consulta status via tool call
            stdout_buf = io.StringIO()
            req = json.dumps({
                "jsonrpc": "2.0",
                "id": "call-status",
                "method": "tools/call",
                "params": {
                    "name": "sdlc_get_task_status",
                    "arguments": {"task_id": "task-blocked-c", "db": db_path},
                },
            })
            with patch("sys.stdout", stdout_buf):
                self.server.handle_message(req)

            data = json.loads(stdout_buf.getvalue().strip())
            content_text = data["result"]["content"][0]["text"]
            task_info = json.loads(content_text)
            self.assertEqual(task_info["status"], "blocked")
            self.assertIn("human_action_required", task_info)
            self.assertIn("approve-task", task_info["human_action_required"]["approval_command"])

    def test_tools_call_get_task_status_not_found(self) -> None:
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = str(Path(tmpdir) / "test.db")
            _ = create_persistence_db(db_path)

            stdout_buf = io.StringIO()
            req = json.dumps({
                "jsonrpc": "2.0",
                "id": "call-notfound",
                "method": "tools/call",
                "params": {
                    "name": "sdlc_get_task_status",
                    "arguments": {"task_id": "task-inexistente", "db": db_path},
                },
            })
            with patch("sys.stdout", stdout_buf):
                self.server.handle_message(req)

            data = json.loads(stdout_buf.getvalue().strip())
            self.assertTrue(data["result"].get("isError"))
            content_text = data["result"]["content"][0]["text"]
            self.assertIn("Tarefa nao encontrada", content_text)

    def test_tools_call_list_tasks_and_metrics(self) -> None:
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = str(Path(tmpdir) / "test.db")
            db = create_persistence_db(db_path)
            db.insert_task(task_id="t1", title="t1", status="ready")

            # 1. List tasks
            stdout_buf = io.StringIO()
            req = json.dumps({
                "jsonrpc": "2.0",
                "id": "call-list",
                "method": "tools/call",
                "params": {
                    "name": "sdlc_list_tasks",
                    "arguments": {"db": db_path, "limit": 10},
                },
            })
            with patch("sys.stdout", stdout_buf):
                self.server.handle_message(req)
            data = json.loads(stdout_buf.getvalue().strip())
            list_res = json.loads(data["result"]["content"][0]["text"])
            self.assertEqual(list_res["count"], 1)

            # 2. Metrics
            stdout_buf = io.StringIO()
            req = json.dumps({
                "jsonrpc": "2.0",
                "id": "call-metrics",
                "method": "tools/call",
                "params": {
                    "name": "sdlc_get_metrics",
                    "arguments": {"db": db_path},
                },
            })
            with patch("sys.stdout", stdout_buf):
                self.server.handle_message(req)
            data = json.loads(stdout_buf.getvalue().strip())
            metrics_res = json.loads(data["result"]["content"][0]["text"])
            self.assertEqual(metrics_res["totals"]["tasks"], 1)

    def test_stdout_stderr_purity_separation(self) -> None:
        """Valida que stdout contem estritamente JSON puro linha a linha."""
        stdout_buf = io.StringIO()
        stderr_buf = io.StringIO()
        server = MCPServer(
            db_path="/tmp/sdlc_test.db",
            stdout_stream=stdout_buf,
            stderr_stream=stderr_buf,
        )

        req1 = json.dumps({
            "jsonrpc": "2.0",
            "id": 1,
            "method": "initialize",
            "params": {"protocolVersion": "2024-11-05"},
        })
        req2 = json.dumps({
            "jsonrpc": "2.0",
            "id": 2,
            "method": "tools/list",
            "params": {},
        })

        server.handle_message(req1)
        server.handle_message(req2)

        raw_stdout = stdout_buf.getvalue().strip()
        lines = [line for line in raw_stdout.split("\n") if line.strip()]
        self.assertEqual(len(lines), 2)
        # Cada linha no stdout deve ser estritamente decodificável como JSON
        for line in lines:
            parsed = json.loads(line)
            self.assertEqual(parsed.get("jsonrpc"), "2.0")
            self.assertIn("result", parsed)

    def test_audit_task_tool_call(self) -> None:
        """Testa invocação da tool sdlc_audit_task via tools/call."""
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = str(Path(tmpdir) / "test.db")
            db = create_persistence_db(db_path)
            db.insert_task(task_id="t-audit", title="Task para auditoria", status="ready")

            stdout_buf = io.StringIO()
            req = json.dumps({
                "jsonrpc": "2.0",
                "id": "call-audit",
                "method": "tools/call",
                "params": {
                    "name": "sdlc_audit_task",
                    "arguments": {"task_id": "t-audit", "db": db_path},
                },
            })
            with patch("sys.stdout", stdout_buf):
                self.server.handle_message(req)
            data = json.loads(stdout_buf.getvalue().strip())
            self.assertEqual(data["id"], "call-audit")
            content_text = data["result"]["content"][0]["text"]
            audit_res = json.loads(content_text)
            self.assertIn("verdict", audit_res)
            self.assertIn("checks", audit_res)

    def test_subprocess_real_mcp_session(self) -> None:
        """Testa sessão MCP real em processo separado via subprocess (stdio)."""
        import subprocess
        import sys

        p = subprocess.Popen(
            [sys.executable, "-m", "src.sdlc_mcp"],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )

        init_req = json.dumps({
            "jsonrpc": "2.0",
            "id": "sub-1",
            "method": "initialize",
            "params": {"protocolVersion": "2024-11-05"},
        })
        list_req = json.dumps({
            "jsonrpc": "2.0",
            "id": "sub-2",
            "method": "tools/list",
            "params": {},
        })

        input_data = f"{init_req}\n{list_req}\n"
        stdout_data, stderr_data = p.communicate(input=input_data, timeout=5)

        self.assertEqual(p.returncode, 0)
        lines = [line for line in stdout_data.strip().split("\n") if line.strip()]
        self.assertEqual(len(lines), 2)

        resp1 = json.loads(lines[0])
        self.assertEqual(resp1["id"], "sub-1")
        self.assertEqual(resp1["result"]["protocolVersion"], "2024-11-05")

        resp2 = json.loads(lines[1])
        self.assertEqual(resp2["id"], "sub-2")
        self.assertEqual(len(resp2["result"]["tools"]), 7)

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
