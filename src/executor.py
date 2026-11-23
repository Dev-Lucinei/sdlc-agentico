"""Executor determinístico para runs agenticos (Fatia 1, Classe B).

Sem rede, sem side-effects externos não declarados. Para autonomia C,
retorna blocked aguardando aprovação humana explícita.
"""

from __future__ import annotations

from typing import Any, Literal, Protocol, TypedDict

from .state import AgentState

AutonomyClass = Literal["A", "B", "C"]
ExecutionStatus = Literal["done", "blocked", "partial"]


class ExecutionContext(TypedDict):
    task_id: str
    correlation_id: str
    db_path: str | None
    autonomy_class: AutonomyClass


class ExecutionResult(TypedDict):
    status: ExecutionStatus
    evidence: list[str]
    artifacts: list[str]
    notes: str
    blocked_reason: str | None


class Executor(Protocol):
    def execute(
        self, task: dict[str, Any], state: AgentState, ctx: ExecutionContext
    ) -> ExecutionResult: ...


class LocalDeterministicExecutor:
    """Executor local, determinístico e sem rede."""

    def execute(
        self, task: dict[str, Any], state: AgentState, ctx: ExecutionContext
    ) -> ExecutionResult:
        task_id = ctx["task_id"]
        autonomy_class = ctx["autonomy_class"]

        if autonomy_class == "C":
            return ExecutionResult(
                status="blocked",
                evidence=[
                    f"task_id={task_id}",
                    f"autonomy_class={autonomy_class}",
                    "guardrail=human_approval_required",
                ],
                artifacts=[],
                notes="Classe C exige aprovação humana explícita antes de promoção.",
                blocked_reason="Aguardando aprovação humana explícita (Classe C)",
            )

        evidence = [
            f"task_id={task_id}",
            f"autonomy_class={autonomy_class}",
            "graph=completed",
        ]
        task_title = task.get("title")
        if isinstance(task_title, str) and task_title.strip():
            evidence.append(f"title={task_title.strip()}")

        return ExecutionResult(
            status="done",
            evidence=evidence,
            artifacts=[],
            notes="Execução determinística local concluída.",
            blocked_reason=None,
        )
