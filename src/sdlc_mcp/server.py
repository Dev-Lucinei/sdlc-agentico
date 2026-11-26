"""Servidor MCP sobre stdio.

Separação estrita:
- sys.stdout: exclusivamente JSON-RPC 2.0 (mensagens do protocolo)
- sys.stderr: logs estruturados e mensagens de diagnóstico
"""

from __future__ import annotations

import argparse
import json
import logging
import sys
from typing import Any

from ..observability import correlation_scope, new_correlation_id
from . import __version__
from .protocol import (
    INTERNAL_ERROR,
    INVALID_PARAMS,
    INVALID_REQUEST,
    METHOD_NOT_FOUND,
    PARSE_ERROR,
    format_error_response,
    format_success_response,
    format_tool_content,
    parse_jsonrpc_message,
)
from .tools import execute_tool, get_tools_list

# Logger configurado estritamente para stderr
logger = logging.getLogger("sdlc_mcp")
logger.setLevel(logging.INFO)
if not logger.handlers:
    stderr_handler = logging.StreamHandler(sys.stderr)
    stderr_handler.setFormatter(
        logging.Formatter('{"time":"%(asctime)s","level":"%(levelname)s","msg":"%(message)s"}')
    )
    logger.addHandler(stderr_handler)


class MCPServer:
    """Instância do servidor Model Context Protocol sobre transporte stdio."""

    def __init__(
        self,
        db_path: str | None = None,
        stdout_stream: Any = None,
        stderr_stream: Any = None,
    ) -> None:
        self.db_path = db_path
        self.protocol_version = "2024-11-05"
        self.server_name = "sdlc-mcp"
        self.server_version = __version__
        self._initialized = False
        self._stdout = stdout_stream
        self._stderr = stderr_stream

    def emit_response(self, response: dict[str, Any]) -> None:
        """Serializa e envia mensagem JSON-RPC exclusivamente para o stream stdout."""
        target = self._stdout if self._stdout is not None else sys.stdout
        raw = json.dumps(response, ensure_ascii=False)
        target.write(raw + "\n")
        target.flush()

    def handle_initialize(
        self,
        request_id: str | int | None,
        params: dict[str, Any],
    ) -> dict[str, Any]:
        """Processa handshake de inicialização validando parâmetros e versão."""
        c_ver = params.get("protocolVersion")
        c_info = params.get("clientInfo")

        if not c_ver or not isinstance(c_ver, str):
            logger.warning(f"Initialize com protocolVersion ausente ou invalido: {c_ver}")
            return format_error_response(
                request_id,
                INVALID_PARAMS,
                "Campo 'protocolVersion' e obrigatorio no initialize",
            )

        logger.info(f"Handshake initialize recebido (cliente={c_info}, versao={c_ver})")
        self._initialized = False

        result = {
            "protocolVersion": self.protocol_version,
            "capabilities": {
                "tools": {},
            },
            "serverInfo": {
                "name": self.server_name,
                "version": self.server_version,
            },
        }
        return format_success_response(request_id, result)

    def handle_message(self, line: str) -> None:
        """Processa uma linha de entrada de stdin."""
        stripped = line.strip()
        if not stripped:
            return

        try:
            msg = parse_jsonrpc_message(stripped)
        except ValueError as exc:
            logger.warning(f"Erro ao parsear mensagem JSON-RPC: {exc}")
            err_code = PARSE_ERROR if "Parse error" in str(exc) else INVALID_REQUEST
            self.emit_response(format_error_response(None, err_code, str(exc)))
            return

        req_id = msg.get("id")
        method = msg.get("method")
        params = msg.get("params") or {}

        if not isinstance(method, str):
            err = format_error_response(req_id, INVALID_REQUEST, "Method deve ser string")
            self.emit_response(err)
            return

        logger.debug(f"Processando metodo={method} id={req_id}")

        try:
            if method == "initialize":
                res = self.handle_initialize(req_id, params)
                self.emit_response(res)
            elif method in ("notifications/initialized", "initialized"):
                self._initialized = True
                logger.info("Cliente confirmou inicializacao (notifications/initialized)")
            elif method == "tools/list":
                res = format_success_response(req_id, {"tools": get_tools_list()})
                self.emit_response(res)
            elif method == "tools/call":
                tool_name = params.get("name")
                tool_args = params.get("arguments") or {}
                if not tool_name or not isinstance(tool_name, str):
                    err = format_error_response(
                        req_id, INVALID_PARAMS, "Campo 'name' e obrigatorio em tools/call"
                    )
                    self.emit_response(err)
                    return

                raw_cid = tool_args.get("correlation_id")
                cid = (
                    raw_cid
                    if isinstance(raw_cid, str) and raw_cid.strip()
                    else new_correlation_id()
                )
                try:
                    with correlation_scope(cid):
                        payload_str, is_error = execute_tool(
                            tool_name, tool_args, default_db=self.db_path
                        )
                        tool_result = format_tool_content(payload_str, is_error=is_error)
                        self.emit_response(format_success_response(req_id, tool_result))
                except KeyError:
                    err = format_error_response(
                        req_id, METHOD_NOT_FOUND, f"Ferramenta desconhecida: {tool_name}"
                    )
                    self.emit_response(err)
            else:
                err = format_error_response(
                    req_id, METHOD_NOT_FOUND, f"Metodo nao suportado: {method}"
                )
                self.emit_response(err)
        except Exception as exc:
            logger.exception(f"Erro interno no processamento do metodo {method}: {exc}")
            err = format_error_response(req_id, INTERNAL_ERROR, f"Erro interno: {exc}")
            self.emit_response(err)

    def run(self) -> int:
        """Loop principal síncrono sobre stdin."""
        logger.info(f"Iniciando {self.server_name} v{self.server_version} (db={self.db_path})")
        try:
            for line in sys.stdin:
                self.handle_message(line)
        except KeyboardInterrupt:
            logger.info("Encerrando servidor MCP por sinal de interrupcao")
        except Exception as exc:
            logger.exception(f"Falha fatal no loop do servidor MCP: {exc}")
            return 1
        return 0


def main(argv: list[str] | None = None) -> int:
    """Entry point da CLI para o servidor MCP."""
    parser = argparse.ArgumentParser(
        prog="sdlc_mcp",
        description="Servidor Model Context Protocol (MCP) local para o SDLC Agentico",
    )
    parser.add_argument(
        "--db",
        dest="db",
        default=None,
        help="Caminho do banco SQLite do SDLC (opcional)",
    )
    args = parser.parse_args(argv)
    server = MCPServer(db_path=args.db)
    return server.run()
