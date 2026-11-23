from __future__ import annotations

from src.executor import ExecutionContext, LocalDeterministicExecutor
from src.state import new_state


def _ctx(autonomy_class: str = "A") -> ExecutionContext:
    return ExecutionContext(
        task_id="task-1",
        correlation_id="corr-1",
        db_path=None,
        autonomy_class=autonomy_class,  # type: ignore[typeddict-item]
    )


def test_executor_done_for_a() -> None:
    ex = LocalDeterministicExecutor()
    state = new_state(task_id="task-1", autonomy_class="A")
    result = ex.execute({"task_id": "task-1", "title": "t"}, state, _ctx("A"))
    assert result["status"] == "done"
    assert result["evidence"]
    assert any("task_id=task-1" in e for e in result["evidence"])
    assert any("autonomy_class=A" in e for e in result["evidence"])
    assert result["blocked_reason"] is None


def test_executor_done_for_b() -> None:
    ex = LocalDeterministicExecutor()
    state = new_state(task_id="task-1", autonomy_class="B")
    result = ex.execute({"task_id": "task-1", "title": "t"}, state, _ctx("B"))
    assert result["status"] == "done"
    assert result["evidence"]
    assert result["blocked_reason"] is None


def test_executor_blocked_for_c() -> None:
    ex = LocalDeterministicExecutor()
    state = new_state(task_id="task-1", autonomy_class="C")
    result = ex.execute({"task_id": "task-1", "title": "t"}, state, _ctx("C"))
    assert result["status"] == "blocked"
    assert result["evidence"]
    assert result["blocked_reason"] == "Aguardando aprovação humana explícita (Classe C)"
