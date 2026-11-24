"""Registro e schemas das ferramentas Model Context Protocol (MCP) do SDLC Agêntico.

Fase PROD-01a (DEC-040): 4 ferramentas estritamente read-only:
- sdlc_get_task_status
- sdlc_list_tasks
- sdlc_audit_task
- sdlc_get_metrics
"""

from __future__ import annotations

from typing import Any

READONLY_TOOLS_SCHEMAS: list[dict[str, Any]] = [
    {
        "name": "sdlc_get_task_status",
        "description": (
            "Consulta o status detalhado de uma tarefa no SDLC Agêntico. "
            "Se a tarefa estiver bloqueada (Classe C), anexa o bloco human_action_required "
            "com o comando canônico de aprovação operacional (DEC-039)."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "task_id": {
                    "type": "string",
                    "description": "ID ou UUID da tarefa a consultar.",
                },
                "db": {
                    "type": "string",
                    "description": "Caminho do banco SQLite do SDLC (opcional).",
                },
            },
            "required": ["task_id"],
        },
    },
    {
        "name": "sdlc_list_tasks",
        "description": "Lista tarefas persistidas no SQLite com filtros opcionais.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "status": {
                    "type": "string",
                    "enum": ["ready", "running", "completed", "blocked"],
                    "description": "Filtrar por status da tarefa.",
                },
                "limit": {
                    "type": "integer",
                    "default": 50,
                    "description": "Limite máximo de tarefas retornadas.",
                },
                "db": {
                    "type": "string",
                    "description": "Caminho do banco SQLite do SDLC (opcional).",
                },
            },
        },
    },
    {
        "name": "sdlc_audit_task",
        "description": (
            "Executa auditoria de 8 quality checks em uma tarefa "
            "(integridade SHA-256, rastreabilidade, aprovação operacional DEC-039)."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "task_id": {
                    "type": "string",
                    "description": "ID ou UUID da tarefa a auditar.",
                },
                "db": {
                    "type": "string",
                    "description": "Caminho do banco SQLite do SDLC (opcional).",
                },
            },
            "required": ["task_id"],
        },
    },
    {
        "name": "sdlc_get_metrics",
        "description": (
            "Retorna KPIs e métricas operacionais agregadas do sistema "
            "(total de tarefas, runs concluídos, deduplicações e lead time)."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "db": {
                    "type": "string",
                    "description": "Caminho do banco SQLite do SDLC (opcional).",
                },
            },
        },
    },
]


def get_tools_list() -> list[dict[str, Any]]:
    """Retorna a lista completa de ferramentas MCP read-only."""
    return READONLY_TOOLS_SCHEMAS
