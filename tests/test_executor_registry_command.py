from __future__ import annotations

import subprocess
from typing import Any
from unittest.mock import patch

import pytest

from src.executor import (
    CommandExecutor,
    ExecutionContext,
    LocalDeterministicExecutor,
    available_executors,
    resolve_executor,
)
from src.exit_codes import classify_exit_code
from src.runner import run_task
from src.state import new_state


def _ctx(autonomy_class: str = "A") -> ExecutionContext:
    return ExecutionContext(
        task_id="task-1",
        correlation_id="corr-1",
        db_path=None,
        autonomy_class=autonomy_class,  # type: ignore[typeddict-item]
    )


def _completed(
    returncode: int, stdout: str = "", stderr: str = ""
) -> subprocess.CompletedProcess[str]:
    return subprocess.CompletedProcess(
        args=["cmd"], returncode=returncode, stdout=stdout, stderr=stderr
    )


def test_registry_has_default_executors() -> None:
    names = available_executors()
    assert "local" in names
    assert "command" in names


def test_resolve_local_executor_backward_compatible() -> None:
    ex = resolve_executor("local")
    assert isinstance(ex, LocalDeterministicExecutor)
    state = new_state(task_id="task-1", autonomy_class="A")
    result = ex.execute({"task_id": "task-1", "title": "t"}, state, _ctx("A"))
    assert result["status"] == "done"
    assert result["blocked_reason"] is None


def test_resolve_unknown_executor_deterministic() -> None:
    with pytest.raises(ValueError, match="executor desconhecido"):
        resolve_executor("unknown-executor")


def test_command_executor_requires_explicit_whitelist() -> None:
    with pytest.raises(ValueError, match="whitelist explícita"):
        CommandExecutor()  # type: ignore[call-arg]


def test_command_executor_whitelist_deny_blocks_without_execution() -> None:
    ex = CommandExecutor(whitelist=[["echo", "ok"]])
    state = new_state(task_id="task-1", autonomy_class="A")
    with patch("src.executor.subprocess.run") as mock_run:
        result = ex.execute({"command": ["echo", "nope"]}, state, _ctx("A"))
    mock_run.assert_not_called()
    assert result["status"] == "blocked"
    assert result["blocked_reason"] == "Comando não permitido pela whitelist."
    assert any("whitelist=denied" in e for e in result["evidence"])
    assert any("executed=false" not in e for e in result["evidence"])


def test_command_executor_whitelist_allow_uses_shell_false() -> None:
    ex = CommandExecutor(whitelist=[["echo", "ok"]])
    state = new_state(task_id="task-1", autonomy_class="A")
    with patch("src.executor.subprocess.run", return_value=_completed(0, stdout="ok")) as mock_run:
        result = ex.execute({"command": ["echo", "ok"]}, state, _ctx("A"))
    assert result["status"] == "done"
    mock_run.assert_called_once()
    _, kwargs = mock_run.call_args
    assert kwargs["shell"] is False
    assert kwargs["capture_output"] is True
    assert kwargs["text"] is True
    assert kwargs["check"] is False
    assert mock_run.call_args.args[0] == ["echo", "ok"]


def test_command_executor_dry_run_validates_and_does_not_execute() -> None:
    ex = CommandExecutor(whitelist=[["echo", "ok"]], dry_run=True)
    state = new_state(task_id="task-1", autonomy_class="A")
    with patch("src.executor.subprocess.run") as mock_run:
        result = ex.execute({"command": ["echo", "ok"]}, state, _ctx("A"))
    mock_run.assert_not_called()
    assert result["status"] == "done"
    assert result["blocked_reason"] is None
    assert any("dry_run=true" in e for e in result["evidence"])
    assert any("whitelist=allowed" in e for e in result["evidence"])
    assert any("executed=false" in e for e in result["evidence"])
    assert "nenhuma execução realizada" in result["notes"].lower()


def test_command_executor_dry_run_denies_non_whitelisted() -> None:
    ex = CommandExecutor(whitelist=[["echo", "ok"]], dry_run=True)
    state = new_state(task_id="task-1", autonomy_class="A")
    with patch("src.executor.subprocess.run") as mock_run:
        result = ex.execute({"command": ["rm", "-rf", "/"]}, state, _ctx("A"))
    mock_run.assert_not_called()
    assert result["status"] == "blocked"
    assert any("whitelist=denied" in e for e in result["evidence"])


@pytest.mark.parametrize(
    ("exit_code", "expected_status"),
    [
        (0, "done"),
        (1, "blocked"),
        (2, "blocked"),
        (3, "blocked"),
        (4, "blocked"),
        (5, "blocked"),
        (6, "blocked"),
        (10, "blocked"),
        (64, "blocked"),
        (130, "blocked"),
    ],
)
def test_command_executor_maps_exit_codes_deterministically(
    exit_code: int, expected_status: str
) -> None:
    ex = CommandExecutor(whitelist=[["cmd"]])
    state = new_state(task_id="task-1", autonomy_class="A")
    with patch("src.executor.subprocess.run", return_value=_completed(exit_code)):
        result = ex.execute({"command": ["cmd"]}, state, _ctx("A"))
    assert result["status"] == expected_status
    assert any(f"exit_code={exit_code}" in e for e in result["evidence"])
    assert any(f"exit_action={classify_exit_code(exit_code)}" in e for e in result["evidence"])
    if exit_code == 0:
        assert result["blocked_reason"] is None
    else:
        assert result["blocked_reason"] is not None
        assert str(exit_code) in str(result["blocked_reason"])


def test_command_executor_invalid_command_blocks() -> None:
    ex = CommandExecutor(whitelist=[["echo", "ok"]])
    state = new_state(task_id="task-1", autonomy_class="A")
    with patch("src.executor.subprocess.run") as mock_run:
        result = ex.execute({"command": "echo ok"}, state, _ctx("A"))  # type: ignore[dict-item]
    mock_run.assert_not_called()
    assert result["status"] == "blocked"
    assert result["blocked_reason"] == "Comando inválido ou ausente."


def test_command_executor_class_c_blocked_without_execution() -> None:
    ex = CommandExecutor(whitelist=[["echo", "ok"]])
    state = new_state(task_id="task-1", autonomy_class="C")
    with patch("src.executor.subprocess.run") as mock_run:
        result = ex.execute({"command": ["echo", "ok"]}, state, _ctx("C"))
    mock_run.assert_not_called()
    assert result["status"] == "blocked"
    assert result["blocked_reason"] == "Aguardando aprovação humana explícita (Classe C)"


def test_resolve_command_executor_factory() -> None:
    ex = resolve_executor("command", whitelist=[["echo", "ok"]], dry_run=True)
    assert isinstance(ex, CommandExecutor)
    state = new_state(task_id="task-1", autonomy_class="A")
    with patch("src.executor.subprocess.run") as mock_run:
        result = ex.execute({"command": ["echo", "ok"]}, state, _ctx("A"))
    mock_run.assert_not_called()
    assert result["status"] == "done"
    assert any("dry_run=true" in e for e in result["evidence"])


def test_runner_integration_with_executor_name(tmp_path: Any) -> None:
    db_path = tmp_path / "run.db"
    result = run_task(
        description="runner command dry-run",
        db_path=str(db_path),
        autonomy_class="A",
        executor_name="command",
        executor_kwargs={
            "whitelist": [["echo", "ok"]],
            "command": ["echo", "ok"],
            "dry_run": True,
        },
    )
    assert result["status"] == "done"
    assert result["db_path"] == str(db_path)
    assert result["summary"]["schema_version"] == "1.0.0"
    assert any("dry_run=true" in e for e in result["evidence"])


def test_runner_rejects_executor_and_executor_name_together(tmp_path: Any) -> None:
    db_path = tmp_path / "run.db"
    with pytest.raises(ValueError, match="executor ou executor_name"):
        run_task(
            description="ambiguous",
            db_path=str(db_path),
            executor=LocalDeterministicExecutor(),
            executor_name="local",
        )

def test_command_executor_timeout_blocks_deterministically() -> None:
    ex = CommandExecutor(whitelist=[["sleep", "10"]], timeout_s=0.01)
    state = new_state(task_id="task-1", autonomy_class="A")
    with patch(
        "src.executor.subprocess.run",
        side_effect=subprocess.TimeoutExpired(
            cmd=["sleep", "10"], timeout=0.01, output="out", stderr="err"
        ),
    ) as mock_run:
        result = ex.execute({"command": ["sleep", "10"]}, state, _ctx("A"))
    mock_run.assert_called_once()
    assert result["status"] == "blocked"
    assert result["blocked_reason"] == "Timeout na execução do comando."
    assert any("error=timeout" in e for e in result["evidence"])
    assert any("executed=true" in e for e in result["evidence"])


def test_registry_invalid_names_and_local_kwargs() -> None:
    with pytest.raises(ValueError, match="nome de executor inválido"):
        resolve_executor("")
    from src.executor import register_executor

    with pytest.raises(ValueError, match="nome de executor inválido"):
        register_executor("  ", lambda: LocalDeterministicExecutor())
    with pytest.raises(ValueError, match="argumentos inesperados"):
        resolve_executor("local", unexpected=True)
