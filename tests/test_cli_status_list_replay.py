from __future__ import annotations

import json
import sqlite3
from pathlib import Path

import pytest

from src.persistence import PersistenceDB
from src.sdlc_cli.__main__ import main as cli_main
from src.sdlc_cli.list_tasks import main as list_main
from src.sdlc_cli.replay import main as replay_main
from src.sdlc_cli.status import main as status_main


def _mk_db(tmp_path: Path) -> Path:
    db_path = tmp_path / "t.db"
    with PersistenceDB(str(db_path)) as db:
        db.insert_task(task_id="t1", title="Task 1", status="done", domain="d")
        db.insert_task(task_id="t2", title="Task 2", status="blocked", domain="d")
        db.insert_event("run.started", {"task_id": "t1", "correlation_id": "c1"}, event_id="e1")
        db.insert_event(
            "run.done",
            {"task_id": "t1", "correlation_id": "c1", "evidencia": ["ok"]},
            event_id="e2",
        )
    return db_path


def test_status_json_ok(tmp_path: Path, capsys) -> None:
    db_path = _mk_db(tmp_path)
    code = status_main(["--db", str(db_path), "--task-id", "t1", "--json"])
    out = capsys.readouterr().out
    assert code == 0
    data = json.loads(out)
    assert data["status"] == "ok"
    assert data["read_only"] is True
    assert data["task"]["task_id"] == "t1"
    assert data["task"]["status"] == "done"


def test_status_human_ok(tmp_path: Path, capsys) -> None:
    db_path = _mk_db(tmp_path)
    code = status_main(["--db", str(db_path), "--task-id", "t1"])
    out = capsys.readouterr().out
    assert code == 0
    assert "task_id: t1" in out
    assert "read_only: true" in out


def test_status_not_found(tmp_path: Path, capsys) -> None:
    db_path = _mk_db(tmp_path)
    code = status_main(["--db", str(db_path), "--task-id", "missing", "--json"])
    out = capsys.readouterr().out
    assert code == 1
    data = json.loads(out)
    assert data["status"] == "blocked"
    assert "task não encontrada" in data["error"]


def test_status_missing_db(tmp_path: Path, capsys) -> None:
    code = status_main(["--db", str(tmp_path / "no.db"), "--task-id", "t1", "--json"])
    out = capsys.readouterr().out
    assert code == 1
    data = json.loads(out)
    assert "DB não encontrado" in data["error"]


def test_status_invalid_db(tmp_path: Path, capsys) -> None:
    p = tmp_path / "bad.db"
    p.write_text("nope", encoding="utf-8")
    code = status_main(["--db", str(p), "--task-id", "t1", "--json"])
    out = capsys.readouterr().out
    assert code == 1
    data = json.loads(out)
    assert data["status"] == "blocked"


def test_status_dir_path(tmp_path: Path, capsys) -> None:
    code = status_main(["--db", str(tmp_path), "--task-id", "t1", "--json"])
    out = capsys.readouterr().out
    assert code == 1
    data = json.loads(out)
    assert data["status"] == "blocked"


def test_list_json_ok(tmp_path: Path, capsys) -> None:
    db_path = _mk_db(tmp_path)
    code = list_main(["--db", str(db_path), "--json"])
    out = capsys.readouterr().out
    assert code == 0
    data = json.loads(out)
    assert data["status"] == "ok"
    assert data["read_only"] is True
    assert data["count"] == 2
    ids = [t["task_id"] for t in data["tasks"]]
    assert ids == ["t1", "t2"] or set(ids) == {"t1", "t2"}


def test_list_filter_limit(tmp_path: Path, capsys) -> None:
    db_path = _mk_db(tmp_path)
    code = list_main(["--db", str(db_path), "--status", "done", "--limit", "1", "--json"])
    out = capsys.readouterr().out
    assert code == 0
    data = json.loads(out)
    assert data["count"] == 1
    assert data["tasks"][0]["status"] == "done"


def test_list_invalid_limit(tmp_path: Path, capsys) -> None:
    db_path = _mk_db(tmp_path)
    code = list_main(["--db", str(db_path), "--limit", "-1", "--json"])
    out = capsys.readouterr().out
    assert code == 1
    data = json.loads(out)
    assert "limit" in data["error"]


def test_list_human(tmp_path: Path, capsys) -> None:
    db_path = _mk_db(tmp_path)
    code = list_main(["--db", str(db_path)])
    out = capsys.readouterr().out
    assert code == 0
    assert "count:" in out
    assert "task_id=t1" in out


def test_replay_json_ok(tmp_path: Path, capsys) -> None:
    db_path = _mk_db(tmp_path)
    code = replay_main(["--db", str(db_path), "--task-id", "t1", "--json"])
    out = capsys.readouterr().out
    assert code == 0
    data = json.loads(out)
    assert data["status"] == "ok"
    assert data["read_only"] is True
    assert data["reexecution"] is False
    assert data["d4_fusion_applied"] is False
    assert data["count"] == 2
    assert [e["event_type"] for e in data["events"]] == ["run.started", "run.done"]


def test_replay_human_ok(tmp_path: Path, capsys) -> None:
    db_path = _mk_db(tmp_path)
    code = replay_main(["--db", str(db_path), "--task-id", "t1"])
    out = capsys.readouterr().out
    assert code == 0
    assert "task_id: t1" in out
    assert "d4_fusion: none" in out


def test_replay_not_found(tmp_path: Path, capsys) -> None:
    db_path = _mk_db(tmp_path)
    code = replay_main(["--db", str(db_path), "--task-id", "missing", "--json"])
    out = capsys.readouterr().out
    assert code == 1
    data = json.loads(out)
    assert "task não encontrada" in data["error"]


def test_replay_missing_db(tmp_path: Path, capsys) -> None:
    code = replay_main(["--db", str(tmp_path / "no.db"), "--task-id", "t1", "--json"])
    out = capsys.readouterr().out
    assert code == 1
    data = json.loads(out)
    assert "DB não encontrado" in data["error"]


def test_cli_main_dispatch_status_list_replay(tmp_path: Path, capsys) -> None:
    db_path = _mk_db(tmp_path)
    assert cli_main(["status", "--db", str(db_path), "--task-id", "t1", "--json"]) == 0
    capsys.readouterr()
    assert cli_main(["list", "--db", str(db_path), "--json"]) == 0
    capsys.readouterr()
    assert cli_main(["replay", "--db", str(db_path), "--task-id", "t1", "--json"]) == 0


def test_list_missing_db(tmp_path: Path, capsys) -> None:
    code = list_main(["--db", str(tmp_path / "no.db"), "--json"])
    out = capsys.readouterr().out
    assert code == 1
    assert "DB não encontrado" in json.loads(out)["error"]


def test_list_invalid_db(tmp_path: Path, capsys) -> None:
    p = tmp_path / "bad.db"
    p.write_text("nope", encoding="utf-8")
    code = list_main(["--db", str(p), "--json"])
    out = capsys.readouterr().out
    assert code == 1
    assert json.loads(out)["status"] == "blocked"


def test_replay_invalid_db(tmp_path: Path, capsys) -> None:
    p = tmp_path / "bad.db"
    p.write_text("nope", encoding="utf-8")
    code = replay_main(["--db", str(p), "--task-id", "t1", "--json"])
    out = capsys.readouterr().out
    assert code == 1
    assert json.loads(out)["status"] == "blocked"


def test_readonly_helpers(tmp_path: Path) -> None:
    from src.sdlc_cli._readonly import ReadOnlyDBError, open_readonly

    with pytest.raises(FileNotFoundError):
        open_readonly(str(tmp_path / "missing.db"))
    with pytest.raises(ReadOnlyDBError):
        open_readonly(str(tmp_path))
    with pytest.raises(ReadOnlyDBError):
        open_readonly("")


def test_readonly_no_write(tmp_path: Path) -> None:
    from src.sdlc_cli._readonly import open_readonly

    db_path = tmp_path / "ro.db"
    with PersistenceDB(str(db_path)) as db:
        db.insert_task(task_id="t1", title="t")
    conn = open_readonly(str(db_path))
    try:
        with pytest.raises(sqlite3.OperationalError):
            conn.execute(
                "INSERT INTO tasks(task_id,title,status,domain,estimates,input_data,"
                "output_log,result_path,idempotency_key,created_at,updated_at) "
                "VALUES ('x',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,'c','u')"
            )
    finally:
        conn.close()


def test_status_human_not_found(tmp_path: Path, capsys) -> None:
    db_path = _mk_db(tmp_path)
    code = status_main(["--db", str(db_path), "--task-id", "missing"])
    out = capsys.readouterr().out
    assert code == 1
    assert "status: blocked" in out
    assert "task não encontrada" in out


def test_list_human_missing_db(tmp_path: Path, capsys) -> None:
    code = list_main(["--db", str(tmp_path / "no.db")])
    out = capsys.readouterr().out
    assert code == 1
    assert "status: blocked" in out


def test_replay_human_not_found(tmp_path: Path, capsys) -> None:
    db_path = _mk_db(tmp_path)
    code = replay_main(["--db", str(db_path), "--task-id", "missing"])
    out = capsys.readouterr().out
    assert code == 1
    assert "status: blocked" in out


def test_readonly_legacy_task_and_event_shapes(tmp_path: Path) -> None:
    from src.sdlc_cli._readonly import get_task, list_events_for_task, open_readonly

    db_path = tmp_path / "legacy.db"
    conn = sqlite3.connect(db_path)
    try:
        conn.executescript(
            """
            CREATE TABLE tasks (
                task_id TEXT PRIMARY KEY, title TEXT, status TEXT, domain TEXT,
                estimates TEXT, input_data TEXT, output_log TEXT, result_path TEXT,
                created_at TEXT NOT NULL, updated_at TEXT NOT NULL
            );
            CREATE TABLE events (
                event_id TEXT PRIMARY KEY, timestamp TEXT NOT NULL, event_type TEXT NOT NULL,
                payload TEXT NOT NULL, idempotency_key TEXT, hash_integrity TEXT NOT NULL
            );
            """
        )
        conn.execute(
            "INSERT INTO tasks VALUES ('t1','title','done','d',NULL,NULL,NULL,NULL,'c','u')"
        )
        conn.execute(
            "INSERT INTO events VALUES "
            "('e1','ts','run.started','{\"task\":{\"id\":\"t1\"}}',NULL,'h1')"
        )
        conn.execute(
            "INSERT INTO events VALUES ('e2','ts','run.done','{\"task\":\"t1\"}',NULL,'h2')"
        )
        conn.execute(
            "INSERT INTO events VALUES ('e3','ts','other','{\"x\":1}',NULL,'h3')"
        )
        conn.commit()
    finally:
        conn.close()

    ro = open_readonly(str(db_path))
    try:
        task = get_task(ro, "t1")
        assert task is not None
        assert task["idempotency_key"] is None
        evs = list_events_for_task(ro, "t1")
        assert [e["event_id"] for e in evs] == ["e1", "e2"]
    finally:
        ro.close()
