"""Testes D4/LAC-IDEMP-02: dedupe/identidade de task por idempotency_key.

Cobre: migração aditiva, keyless preservado, dedupe explícito, R5 reentrega,
conflito/ambiguidade sem fusão silenciosa, exposição em get/list, runner/CLI.
"""

from __future__ import annotations

import json
import sqlite3
import subprocess
import sys
from pathlib import Path

import pytest

from src.persistence import (
    InsertTaskResult,
    PersistenceDB,
    TaskIdempotencyConflict,
    create_test_db,
)
from src.runner import run_task

ROOT = Path(__file__).resolve().parents[1]


def test_migracao_aditiva_db_antiga_ganha_coluna_e_indice_sem_perder_dados(
    tmp_path: Path,
) -> None:
    """DB legado sem idempotency_key abre, ganha coluna/índice e preserva dados."""
    path = tmp_path / "legacy_tasks.sqlite"
    raw = sqlite3.connect(path)
    try:
        raw.executescript(
            """
            CREATE TABLE events (
                event_id TEXT PRIMARY KEY,
                timestamp TEXT NOT NULL,
                event_type TEXT NOT NULL,
                payload TEXT NOT NULL,
                idempotency_key TEXT,
                hash_integrity TEXT NOT NULL
            );
            CREATE TABLE tasks (
                task_id TEXT PRIMARY KEY,
                title TEXT,
                status TEXT,
                domain TEXT,
                estimates TEXT,
                input_data TEXT,
                output_log TEXT,
                result_path TEXT,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );
            CREATE TABLE decisions (
                decision_id TEXT PRIMARY KEY,
                status TEXT,
                classe TEXT,
                evidencia TEXT,
                lacunas TEXT,
                created_at TEXT NOT NULL
            );
            """
        )
        raw.execute(
            "INSERT INTO tasks (task_id,title,status,domain,estimates,input_data,"
            "output_log,result_path,created_at,updated_at) "
            "VALUES ('t1','legada','todo','d',NULL,NULL,NULL,NULL,'c','u')"
        )
        raw.commit()
    finally:
        raw.close()

    db = PersistenceDB(path)
    try:
        task = db.get_task("t1")
        assert task is not None
        assert task["title"] == "legada"
        assert task["idempotency_key"] is None

        cols = {row["name"] for row in db.connection.execute("PRAGMA table_info(tasks)")}
        assert "idempotency_key" in cols
        indexes = {
            row["name"] for row in db.connection.execute("PRAGMA index_list(tasks)")
        }
        assert "ux_tasks_idempotency_key" in indexes
        assert db.verify_chain().ok is True
    finally:
        db.close()


def test_insert_task_keyless_preservado() -> None:
    db = create_test_db()
    try:
        r1 = db.insert_task(title="a", status="todo")
        r2 = db.insert_task(title="a", status="todo")
        assert isinstance(r1, InsertTaskResult)
        assert r1.deduplicated is False
        assert r2.deduplicated is False
        assert str(r1) != str(r2)
        assert db.get_task(r1) is not None
        assert db.get_task(r2) is not None
    finally:
        db.close()


def test_insert_task_mesma_key_mesma_identidade_deduplica() -> None:
    db = create_test_db()
    try:
        r1 = db.insert_task(title="t", status="todo", idempotency_key="K1")
        r2 = db.insert_task(title="t", status="todo", idempotency_key="K1")
        assert r1.deduplicated is False
        assert r2.deduplicated is True
        assert r2.task_id == r1.task_id
        assert str(r2) == str(r1)
        tasks = db.list_tasks()
        assert len(tasks) == 1
        assert tasks[0]["idempotency_key"] == "K1"
    finally:
        db.close()


def test_insert_task_reentrega_r5_idempotente() -> None:
    """R5/reentrega: repetir operação com mesma key é idempotente."""
    db = create_test_db()
    try:
        results = [
            db.insert_task(
                title="reentrega",
                status="todo",
                input_data={"x": 1},
                idempotency_key="R5-KEY",
            )
            for _ in range(3)
        ]
        assert results[0].deduplicated is False
        assert all(r.deduplicated is True for r in results[1:])
        assert len({r.task_id for r in results}) == 1
        assert len(db.list_tasks()) == 1
    finally:
        db.close()


def test_insert_task_conflito_mesma_key_task_id_diferente_bloqueia() -> None:
    db = create_test_db()
    try:
        r1 = db.insert_task(task_id="task-A", title="a", idempotency_key="KX")
        assert r1.deduplicated is False
        with pytest.raises(TaskIdempotencyConflict) as excinfo:
            db.insert_task(task_id="task-B", title="b", idempotency_key="KX")
        msg = str(excinfo.value)
        assert "KX" in msg
        assert "task-A" in msg
        assert "task-B" in msg
        # nada fundido/silencioso: original preservado, nenhuma task-B criada
        assert db.get_task("task-A") is not None
        assert db.get_task("task-B") is None
        assert len(db.list_tasks()) == 1
    finally:
        db.close()


def test_insert_task_mesma_key_mesmo_task_id_caller_deduplica() -> None:
    db = create_test_db()
    try:
        db.insert_task(task_id="T1", title="t", idempotency_key="K-SAME")
        r2 = db.insert_task(task_id="T1", title="t2", idempotency_key="K-SAME")
        assert r2.deduplicated is True
        assert r2.task_id == "T1"
        task = db.get_task("T1")
        assert task is not None
        assert task["title"] == "t"  # original preservado, sem fusão
    finally:
        db.close()


def test_get_task_list_tasks_expoem_idempotency_key() -> None:
    db = create_test_db()
    try:
        r = db.insert_task(title="t", idempotency_key="K-EXP")
        task = db.get_task(r.task_id)
        assert task is not None
        assert task["idempotency_key"] == "K-EXP"
        listed = db.list_tasks()
        assert listed[0]["idempotency_key"] == "K-EXP"
        r2 = db.insert_task(title="keyless")
        task2 = db.get_task(r2.task_id)
        assert task2 is not None
        assert task2["idempotency_key"] is None
    finally:
        db.close()


def test_update_task_nao_permite_mudar_idempotency_key() -> None:
    db = create_test_db()
    try:
        r = db.insert_task(title="t", idempotency_key="K1")
        with pytest.raises(ValueError) as excinfo:
            db.update_task(r.task_id, idempotency_key="K2")
        assert "idempotency_key" in str(excinfo.value)
        task = db.get_task(r.task_id)
        assert task is not None
        assert task["idempotency_key"] == "K1"
    finally:
        db.close()


def test_runner_deduplica_por_task_idempotency_key(tmp_path: Path) -> None:
    db_path = tmp_path / "run.db"
    r1 = run_task(
        description="smoke",
        db_path=str(db_path),
        autonomy_class="A",
        task_idempotency_key="RUN-K1",
    )
    r2 = run_task(
        description="smoke",
        db_path=str(db_path),
        autonomy_class="A",
        task_idempotency_key="RUN-K1",
    )
    assert r1["deduplicated_task"] is False
    assert r2["deduplicated_task"] is True
    assert r2["task_id"] == r1["task_id"]
    assert r2["original_task_id"] == r1["task_id"]
    assert r2["task_idempotency_key"] == "RUN-K1"
    assert any("deduplicated_task=True" in e for e in r2["evidence"])
    with PersistenceDB(str(db_path)) as db:
        tasks = db.list_tasks()
        assert len(tasks) == 1
        assert tasks[0]["idempotency_key"] == "RUN-K1"


def test_runner_conflito_idempotency_key_bloqueia(tmp_path: Path) -> None:
    db_path = tmp_path / "run.db"
    r1 = run_task(
        description="a",
        db_path=str(db_path),
        autonomy_class="A",
        task_id="TASK-A",
        task_idempotency_key="K-CONFLICT",
    )
    assert r1["status"] == "done"
    r2 = run_task(
        description="b",
        db_path=str(db_path),
        autonomy_class="A",
        task_id="TASK-B",
        task_idempotency_key="K-CONFLICT",
    )
    assert r2["status"] == "blocked"
    assert r2["deduplicated_task"] is False
    assert any("task_idempotency_conflict" in str(e) for e in r2.get("evidence", []))
    assert "K-CONFLICT" in str(r2.get("blocked_reason"))
    with PersistenceDB(str(db_path)) as db:
        assert db.get_task("TASK-A") is not None
        assert db.get_task("TASK-B") is None


def test_cli_run_task_task_idempotency_key_dedup(tmp_path: Path) -> None:
    db_path = tmp_path / "cli.db"
    cmd_base = [
        sys.executable,
        "-m",
        "sdlc_cli",
        "run-task",
        "--description",
        "smoke",
        "--db",
        str(db_path),
        "--autonomy-class",
        "A",
        "--task-idempotency-key",
        "CLI-K1",
        "--json",
    ]
    r1 = subprocess.run(cmd_base, cwd=ROOT, capture_output=True, text=True)
    assert r1.returncode == 0, r1.stdout + r1.stderr
    d1 = json.loads(r1.stdout)
    r2 = subprocess.run(cmd_base, cwd=ROOT, capture_output=True, text=True)
    assert r2.returncode == 0, r2.stdout + r2.stderr
    d2 = json.loads(r2.stdout)
    assert d1["deduplicated_task"] is False
    assert d2["deduplicated_task"] is True
    assert d2["task_id"] == d1["task_id"]
    assert d2["task_idempotency_key"] == "CLI-K1"
