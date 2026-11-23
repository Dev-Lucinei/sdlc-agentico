"""Executor determinístico para runs agenticos (Fatia 1, Classe B).

Sem rede, sem side-effects externos não declarados. Para autonomia C,
retorna blocked aguardando aprovação humana explícita.

F2: registry/adapter plugável por interface, executor command (whitelist,
shell=False, dry-run) e mapeamento determinístico de exit codes.
"""

from __future__ import annotations

import subprocess
from collections.abc import Callable, Sequence
from typing import Any, Literal, Protocol, TypedDict

from .exit_codes import classify_exit_code
from .state import AgentState

AutonomyClass = Literal["A", "B", "C"]
ExecutionStatus = Literal["done", "blocked", "partial"]

_MAX_OUTPUT_CHARS = 2000
_DEFAULT_TIMEOUT_S = 30.0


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


def _normalize_argv(value: Any) -> list[str] | None:
    if isinstance(value, (list, tuple)):
        if not value:
            return None
        if not all(isinstance(item, str) and item for item in value):
            return None
        return list(value)
    return None


def _truncate_output(text: str | None, limit: int = _MAX_OUTPUT_CHARS) -> str:
    if not text:
        return ""
    if len(text) <= limit:
        return text
    return text[:limit] + f"...[truncated,{len(text)} chars]"


def _safe_cmd_repr(argv: Sequence[str]) -> str:
    # Representação determinística e limitada; não inclui ambiente.
    joined = " ".join(argv)
    return _truncate_output(joined, 300)


def _exit_action_to_result(
    *,
    exit_code: int,
    task_id: str,
    autonomy_class: AutonomyClass,
    argv: Sequence[str],
    stdout: str,
    stderr: str,
    dry_run: bool = False,
) -> ExecutionResult:
    action = classify_exit_code(exit_code)
    evidence = [
        f"task_id={task_id}",
        f"autonomy_class={autonomy_class}",
        "executor=command",
        f"dry_run={str(dry_run).lower()}",
        f"command={_safe_cmd_repr(argv)}",
        f"exit_code={exit_code}",
        f"exit_action={action}",
    ]
    if stdout:
        evidence.append(f"stdout={_truncate_output(stdout, 500)}")
    if stderr:
        evidence.append(f"stderr={_truncate_output(stderr, 500)}")

    if exit_code == 0:
        return ExecutionResult(
            status="done",
            evidence=evidence,
            artifacts=[],
            notes="Comando executado com sucesso (exit 0).",
            blocked_reason=None,
        )

    blocked_reason = f"Comando falhou/bloqueado (exit_code={exit_code}, action={action})."
    return ExecutionResult(
        status="blocked",
        evidence=evidence,
        artifacts=[],
        notes="Execução de comando mapeada deterministicamente por exit code.",
        blocked_reason=blocked_reason,
    )


class CommandExecutor:
    """Executor de comando com whitelist explícita, shell=False e dry-run."""

    name = "command"

    def __init__(
        self,
        whitelist: Sequence[Sequence[str]] | None = None,
        *,
        command: Sequence[str] | None = None,
        dry_run: bool = False,
        timeout_s: float = _DEFAULT_TIMEOUT_S,
        max_output_chars: int = _MAX_OUTPUT_CHARS,
    ) -> None:
        if whitelist is None:
            raise ValueError("whitelist explícita é obrigatória")
        normalized: list[tuple[str, ...]] = []
        for entry in whitelist:
            argv = _normalize_argv(entry)
            if argv is None:
                raise ValueError("entrada de whitelist inválida: esperada sequência de strings")
            normalized.append(tuple(argv))
        # dedupe determinístico preservando ordem
        seen: set[tuple[str, ...]] = set()
        deduped: list[tuple[str, ...]] = []
        for item in normalized:
            if item not in seen:
                seen.add(item)
                deduped.append(item)
        self.whitelist: tuple[tuple[str, ...], ...] = tuple(deduped)
        default_cmd = _normalize_argv(command) if command is not None else None
        if command is not None and default_cmd is None:
            raise ValueError("command padrão inválido: esperado sequência de strings")
        self.default_command: tuple[str, ...] | None = (
            tuple(default_cmd) if default_cmd is not None else None
        )
        self.dry_run = bool(dry_run)
        self.timeout_s = float(timeout_s)
        self.max_output_chars = int(max_output_chars)

    def _is_whitelisted(self, argv: Sequence[str]) -> bool:
        return tuple(argv) in self.whitelist

    def execute(
        self, task: dict[str, Any], state: AgentState, ctx: ExecutionContext
    ) -> ExecutionResult:
        task_id = ctx["task_id"]
        autonomy_class = ctx["autonomy_class"]
        raw_cmd = task.get("command", task.get("argv"))
        argv = _normalize_argv(raw_cmd)
        if argv is None and self.default_command is not None:
            argv = list(self.default_command)

        base_evidence = [
            f"task_id={task_id}",
            f"autonomy_class={autonomy_class}",
            "executor=command",
            f"dry_run={str(self.dry_run).lower()}",
        ]

        if autonomy_class == "C":
            return ExecutionResult(
                status="blocked",
                evidence=base_evidence + ["guardrail=human_approval_required"],
                artifacts=[],
                notes="Classe C exige aprovação humana explícita antes de promoção.",
                blocked_reason="Aguardando aprovação humana explícita (Classe C)",
            )

        if argv is None:
            return ExecutionResult(
                status="blocked",
                evidence=base_evidence + ["error=invalid_command"],
                artifacts=[],
                notes="Comando inválido: esperado task['command'] como lista de strings.",
                blocked_reason="Comando inválido ou ausente.",
            )

        cmd_repr = _safe_cmd_repr(argv)
        evidence_with_cmd = base_evidence + [f"command={cmd_repr}"]

        if not self._is_whitelisted(argv):
            return ExecutionResult(
                status="blocked",
                evidence=evidence_with_cmd + ["whitelist=denied"],
                artifacts=[],
                notes="Comando fora da whitelist explícita; execução não realizada.",
                blocked_reason="Comando não permitido pela whitelist.",
            )

        if self.dry_run:
            return ExecutionResult(
                status="done",
                evidence=evidence_with_cmd + ["whitelist=allowed", "executed=false"],
                artifacts=[],
                notes="Dry-run: comando validado pela whitelist; nenhuma execução realizada.",
                blocked_reason=None,
            )

        try:
            completed = subprocess.run(  # noqa: S603 - whitelist explícita; shell=False; argv validado
                list(argv),
                shell=False,
                capture_output=True,
                text=True,
                timeout=self.timeout_s,
                check=False,
            )
        except subprocess.TimeoutExpired as exc:
            stdout_raw = exc.stdout if isinstance(exc.stdout, str) else ""
            stderr_raw = exc.stderr if isinstance(exc.stderr, str) else ""
            stdout = _truncate_output(stdout_raw, self.max_output_chars)
            stderr = _truncate_output(stderr_raw, self.max_output_chars)
            return ExecutionResult(
                status="blocked",
                evidence=evidence_with_cmd
                + [
                    "whitelist=allowed",
                    "executed=true",
                    "error=timeout",
                    f"timeout_s={self.timeout_s}",
                ]
                + ([f"stdout={_truncate_output(stdout, 500)}"] if stdout else [])
                + ([f"stderr={_truncate_output(stderr, 500)}"] if stderr else []),
                artifacts=[],
                notes="Comando excedeu timeout; execução bloqueada deterministicamente.",
                blocked_reason="Timeout na execução do comando.",
            )
        except Exception as exc:  # pragma: no cover - defensive
            return ExecutionResult(
                status="blocked",
                evidence=evidence_with_cmd
                + ["whitelist=allowed", "executed=true", f"error={type(exc).__name__}"],
                artifacts=[],
                notes="Falha ao executar comando.",
                blocked_reason=f"Erro ao executar comando: {type(exc).__name__}",
            )

        stdout = _truncate_output(completed.stdout or "", self.max_output_chars)
        stderr = _truncate_output(completed.stderr or "", self.max_output_chars)
        return _exit_action_to_result(
            exit_code=int(completed.returncode),
            task_id=task_id,
            autonomy_class=autonomy_class,
            argv=argv,
            stdout=stdout,
            stderr=stderr,
            dry_run=False,
        )


ExecutorFactory = Callable[..., Executor]

_EXECUTOR_REGISTRY: dict[str, ExecutorFactory] = {}


def register_executor(name: str, factory: ExecutorFactory) -> None:
    if not isinstance(name, str) or not name.strip():
        raise ValueError("nome de executor inválido")
    _EXECUTOR_REGISTRY[name.strip()] = factory


def available_executors() -> list[str]:
    return sorted(_EXECUTOR_REGISTRY.keys())


def resolve_executor(name: str, **kwargs: Any) -> Executor:
    if not isinstance(name, str) or not name.strip():
        raise ValueError("nome de executor inválido")
    key = name.strip()
    factory = _EXECUTOR_REGISTRY.get(key)
    if factory is None:
        known = ", ".join(available_executors())
        raise ValueError(f"executor desconhecido: {key}. conhecidos: {known}")
    executor = factory(**kwargs)
    return executor


def _factory_local(**kwargs: Any) -> Executor:
    if kwargs:
        unexpected = ", ".join(sorted(kwargs.keys()))
        raise ValueError(f"argumentos inesperados para executor local: {unexpected}")
    return LocalDeterministicExecutor()


def _factory_command(**kwargs: Any) -> Executor:
    return CommandExecutor(**kwargs)


register_executor("local", _factory_local)
register_executor("command", _factory_command)
