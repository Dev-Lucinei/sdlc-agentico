"""Testes de unidade e integração para o subcomando `approve-task` (TECH-01)."""

from __future__ import annotations

import json
import os
import tempfile

import pytest

from src.persistence import PersistenceDB
from src.runner import run_task
from src.sdlc_cli.approve_task import (
    EXIT_CLI_ARGUMENT_ERROR,
    EXIT_CLI_IDEMPOTENCY_CONFLICT,
    EXIT_CLI_STATE_CONFLICT,
    EXIT_CLI_SUCCESS,
    EXIT_CLI_TASK_NOT_FOUND,
    run_approve_task,
)
from src.sdlc_cli.approve_task import (
    main as approve_main,
)
from src.sdlc_cli.audit_task import run_audit


def _create_db_with_blocked_task() -> tuple[str, str, str]:
    fd, path = tempfile.mkstemp(suffix=".db", prefix="test-approve-")
    os.close(fd)
    res = run_task(description="Tarefa sensível Classe C", db_path=path, autonomy_class="C")
    assert res["status"] == "blocked"
    assert res["task_status"] == "blocked"
    return path, res["task_id"], res["correlation_id"]


def test_approve_task_complete_success_and_audit_pass() -> None:
    db_path, task_id, _cid = _create_db_with_blocked_task()
    ret, code = run_approve_task(
        db_path=db_path,
        task_id=task_id,
        decided_by="Lucinei (Mantenedor)",
        interaction_ref="sessao terminal 2026-11-23",
        evidence="sha256:abcd1234ef5678",
        action="complete",
    )
    assert code == EXIT_CLI_SUCCESS
    assert ret["new_status"] == "completed"
    assert ret["action"] == "complete"
    assert ret["deduplicated"] is False

    # Verifica se a tabela tasks foi atualizada
    db = PersistenceDB(db_path)
    task = db.get_task(task_id)
    assert task is not None
    assert task["status"] == "completed"
    db.close()

    # Valida auditoria ponta a ponta
    audit_res, audit_code = run_audit(task_id, db_path=db_path)
    assert audit_code == 0
    assert audit_res["verdict"] == "PASS"

    checks_by_num = {c["n"]: c for c in audit_res["checks"]}
    assert checks_by_num[5]["status"] == "PASS"  # State transition legality
    assert checks_by_num[7]["status"] == "PASS"  # Approval traceability
    assert "1/1 rastreáveis" in checks_by_num[7]["details"]


def test_approve_task_unblock_success() -> None:
    db_path, task_id, _cid = _create_db_with_blocked_task()
    ret, code = run_approve_task(
        db_path=db_path,
        task_id=task_id,
        decided_by="Lucinei (Mantenedor)",
        interaction_ref="sessao terminal 2026-11-23",
        evidence="sha256:reconfig-ok",
        action="unblock",
    )
    assert code == EXIT_CLI_SUCCESS
    assert ret["new_status"] == "ready"
    assert ret["action"] == "unblock"

    db = PersistenceDB(db_path)
    task = db.get_task(task_id)
    assert task is not None
    assert task["status"] == "ready"
    db.close()


def test_approve_task_not_found() -> None:
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    db = PersistenceDB(path)
    db.close()

    ret, code = run_approve_task(
        db_path=path,
        task_id="00000000-0000-0000-0000-000000000000",
        decided_by="Lucinei",
        interaction_ref="ref",
        evidence="ev",
        action="complete",
    )
    assert code == EXIT_CLI_TASK_NOT_FOUND
    assert "não encontrada" in ret["error"]


def test_approve_task_state_conflict_when_not_blocked() -> None:
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    db = PersistenceDB(path)
    db.insert_task(task_id="t-done", title="T done", status="done")
    db.close()

    ret, code = run_approve_task(
        db_path=path,
        task_id="t-done",
        decided_by="Lucinei",
        interaction_ref="ref",
        evidence="ev",
        action="complete",
    )
    assert code == EXIT_CLI_STATE_CONFLICT
    assert "exige status 'blocked'" in ret["error"]


def test_approve_task_argument_validation() -> None:
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)

    _ret, code = run_approve_task(
        db_path=path,
        task_id="t1",
        decided_by="",
        interaction_ref="ref",
        evidence="ev",
        action="complete",
    )
    assert code == EXIT_CLI_ARGUMENT_ERROR

    _ret, code = run_approve_task(
        db_path=path,
        task_id="t1",
        decided_by="Lucinei",
        interaction_ref="",
        evidence="ev",
        action="complete",
    )
    assert code == EXIT_CLI_ARGUMENT_ERROR

    _ret, code = run_approve_task(
        db_path=path,
        task_id="t1",
        decided_by="Lucinei",
        interaction_ref="ref",
        evidence="   ",
        action="complete",
    )
    assert code == EXIT_CLI_ARGUMENT_ERROR

    _ret, code = run_approve_task(
        db_path=path,
        task_id="t1",
        decided_by="Lucinei",
        interaction_ref="ref",
        evidence="ev",
        action="invalid_action",
    )
    assert code == EXIT_CLI_ARGUMENT_ERROR


def test_approve_task_idempotency_dedupe_and_conflict() -> None:
    db_path, task_id, _cid = _create_db_with_blocked_task()

    # 1. Primeira aprovação
    ret1, code1 = run_approve_task(
        db_path=db_path,
        task_id=task_id,
        decided_by="Lucinei",
        interaction_ref="ref-1",
        evidence="ev-1",
        action="complete",
        idempotency_key="key-exact-1",
    )
    assert code1 == EXIT_CLI_SUCCESS
    assert ret1["deduplicated"] is False

    # 2. Reentrega idêntica com mesma chave -> dedupe seguro
    ret2, code2 = run_approve_task(
        db_path=db_path,
        task_id=task_id,
        decided_by="Lucinei",
        interaction_ref="ref-1",
        evidence="ev-1",
        action="complete",
        idempotency_key="key-exact-1",
    )
    assert code2 == EXIT_CLI_SUCCESS
    assert ret2["deduplicated"] is True

    # 3. Mesma chave com payload divergente (action diferente) -> conflito exit 13
    ret3, code3 = run_approve_task(
        db_path=db_path,
        task_id=task_id,
        decided_by="Lucinei",
        interaction_ref="ref-1",
        evidence="ev-1",
        action="unblock",
        idempotency_key="key-exact-1",
    )
    assert code3 == EXIT_CLI_IDEMPOTENCY_CONFLICT
    assert "conflito de idempotência" in ret3["error"]


def test_approve_task_cli_main_entrypoint(capsys: pytest.CaptureFixture[str]) -> None:
    db_path, task_id, _cid = _create_db_with_blocked_task()

    # Executa CLI via main com --json
    code = approve_main([
        "--db", db_path,
        "--task-id", task_id,
        "--decided-by", "Lucinei (Mantenedor)",
        "--interaction-ref", "revisão interativa",
        "--evidence", "teste-evidencia-123",
        "--action", "complete",
        "--json",
    ])
    assert code == 0
    captured = capsys.readouterr()
    payload = json.loads(captured.out)
    assert payload["new_status"] == "completed"

    # Teste de erro de argumento no main
    code_err = approve_main(["--db", db_path])
    assert code_err == EXIT_CLI_ARGUMENT_ERROR
