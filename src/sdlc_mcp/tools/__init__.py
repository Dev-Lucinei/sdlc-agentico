"""Registro e schemas das ferramentas Model Context Protocol (MCP) do SDLC Agêntico.

7 ferramentas registradas (DEC-040/041/042/043): 5 read-only/replay e 2 mutáveis.
Mutáveis (`sdlc_ingest_plan`, `sdlc_run_task`) exigem `correlation_id` explícito.
"""

from __future__ import annotations

from typing import Any, Callable

from .audit import handle_audit_task
from .ingest import handle_ingest_plan
from .list_tasks import handle_list_tasks
from .metrics import handle_get_metrics
from .replay import handle_replay_task
from .run_task import handle_run_task
from .status import handle_get_task_status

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
    {
        "name": "sdlc_ingest_plan",
        "description": (
            "Ingere um plano de tarefas atomicamente no SDLC (insert-only, DEC-042). "
            "Aceita array de tasks inline com deduplicação DEC-033."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "tasks": {
                    "type": "array",
                    "description": "Lista de tarefas a ingerir (1..500).",
                    "items": {
                        "type": "object",
                        "properties": {
                            "title": {"type": "string"},
                            "autonomy_class": {"type": "string", "enum": ["A", "B", "C"]},
                            "task_idempotency_key": {"type": "string"},
                            "description": {"type": "string"},
                            "domain": {"type": "string"},
                            "task_id": {"type": "string"},
                        },
                        "required": ["title"],
                    },
                },
                "db": {
                    "type": "string",
                    "description": "Caminho do banco SQLite do SDLC (opcional).",
                },
                "correlation_id": {
                    "type": "string",
                    "description": "ID de correlação obrigatório (tools mutáveis).",
                },
            },
            "required": ["tasks", "correlation_id"],
        },
    },
    {
        "name": "sdlc_run_task",
        "description": (
            "Executa uma tarefa deterministica local no SDLC (DEC-043). "
            "Restrito a executor='local'; tarefas Classe C retornam blocked com "
            "human_action_required (DEC-039)."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "description": {
                    "type": "string",
                    "description": "Descricao/objetivo da tarefa.",
                },
                "autonomy_class": {
                    "type": "string",
                    "enum": ["A", "B", "C"],
                    "default": "A",
                    "description": "Classe de autonomia (A/B/C).",
                },
                "db": {
                    "type": "string",
                    "description": "Caminho do banco SQLite (.db, sem '..').",
                },
                "task_id": {"type": "string"},
                "correlation_id": {
                    "type": "string",
                    "description": "ID de correlação obrigatório (tools mutáveis).",
                },
                "task_idempotency_key": {"type": "string"},
                "executor": {
                    "type": "string",
                    "enum": ["local"],
                    "default": "local",
                },
            },
            "required": ["description", "correlation_id"],
        },
    },
    {
        "name": "sdlc_replay_task",
        "description": (
            "Retorna a timeline cronologica de eventos de uma tarefa (read-only, sem reexecucao)."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "task_id": {
                    "type": "string",
                    "description": "ID ou UUID da tarefa.",
                },
                "db": {
                    "type": "string",
                    "description": "Caminho do banco SQLite do SDLC (opcional).",
                },
            },
            "required": ["task_id"],
        },
    },
]

# Tabela de despacho de handlers para tools/call
TOOL_HANDLERS: dict[str, Callable[[dict[str, Any], str | None], tuple[str, bool]]] = {
    "sdlc_get_task_status": handle_get_task_status,
    "sdlc_list_tasks": handle_list_tasks,
    "sdlc_audit_task": handle_audit_task,
    "sdlc_get_metrics": handle_get_metrics,
    "sdlc_ingest_plan": handle_ingest_plan,
    "sdlc_run_task": handle_run_task,
    "sdlc_replay_task": handle_replay_task,
}


def get_tools_list() -> list[dict[str, Any]]:
    """Retorna a lista completa de ferramentas MCP read-only."""
    return READONLY_TOOLS_SCHEMAS


def execute_tool(
    name: str,
    arguments: dict[str, Any],
    default_db: str | None = None,
) -> tuple[str, bool]:
    """Despacha a execução da ferramenta para seu handler dedicado.

    Raises:
        KeyError: se a ferramenta for desconhecida.
    """
    handler = TOOL_HANDLERS.get(name)
    if handler is None:
        raise KeyError(f"Ferramenta desconhecida: {name}")
    return handler(arguments, default_db)
