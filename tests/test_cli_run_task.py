from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

from src.sdlc_cli.run_task import main as run_task_main

ROOT = Path(__file__).resolve().parents[1]


def test_cli_run_task_json(tmp_path: Path) -> None:
    db_path = tmp_path / "run.db"
    cmd = [
        sys.executable, "-m", "sdlc_cli", "run-task",
        "--description", "smoke",
        "--db", str(db_path),
        "--autonomy-class", "A",
        "--json",
    ]
    r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr
    data = json.loads(r.stdout)
    assert data["task_id"]
    assert data["status"] == "done"
    assert isinstance(data["evidence"], list)
    assert data["evidence"]
    assert data["db_path"] == str(db_path)


def test_cli_run_task_db_auditable(tmp_path: Path) -> None:
    db_path = tmp_path / "run.db"
    cmd = [
        sys.executable, "-m", "sdlc_cli", "run-task",
        "--description", "audit smoke",
        "--db", str(db_path),
        "--autonomy-class", "A",
        "--json",
    ]
    r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr
    data = json.loads(r.stdout)
    task_id = data["task_id"]

    audit_cmd = [
        sys.executable, "-m", "sdlc_cli", "audit-task",
        "--task-id", task_id,
        "--db", str(db_path),
        "--json",
    ]
    a = subprocess.run(audit_cmd, cwd=ROOT, capture_output=True, text=True)
    assert a.returncode in (0, 6), a.stdout + a.stderr
    audit = json.loads(a.stdout)
    assert audit["verdict"] in ("PASS", "INCOMPLETE", "FAIL")
    # Não deve ser FAIL catastrófico por falta de run.started/emitted/done
    types = []
    with (db_path).open("rb"):
        pass
    # Verifica presença dos eventos via auditoria/DB
    import sqlite3
    conn = sqlite3.connect(db_path)
    rows = conn.execute("SELECT event_type, payload FROM events ORDER BY rowid ASC").fetchall()
    conn.close()
    for et, payload in rows:
        p = json.loads(payload)
        if p.get("task_id") == task_id:
            types.append(et)
    assert "run.started" in types
    assert "run.emitted" in types
    assert "run.done" in types
    # se houver FAIL, que não seja por ausência desses eventos
    if audit["verdict"] == "FAIL":
        failed_names = [c["name"] for c in audit.get("checks", []) if c.get("status") == "FAIL"]
        assert "Event chain integrity" not in failed_names
        assert "Evidence presence" not in failed_names


def test_cli_run_task_main_inprocess_json(tmp_path: Path, capsys) -> None:
    from src.sdlc_cli.run_task import main

    db_path = tmp_path / "run.db"
    code = main([
        "--description", "inproc",
        "--db", str(db_path),
        "--autonomy-class", "A",
        "--json",
    ])
    captured = capsys.readouterr()
    assert code == 0, captured.out + captured.err
    data = json.loads(captured.out)
    assert data["task_id"]
    assert data["status"] == "done"
    assert data["evidence"]


def test_cli_run_task_main_blocked_c(tmp_path: Path, capsys) -> None:
    from src.sdlc_cli.run_task import main

    db_path = tmp_path / "run-c.db"
    code = main([
        "--description", "blocked c",
        "--db", str(db_path),
        "--autonomy-class", "C",
        "--json",
    ])
    captured = capsys.readouterr()
    assert code == 1
    data = json.loads(captured.out)
    assert data["status"] == "blocked"


def test_cli_main_dispatch_run_task(tmp_path: Path, capsys) -> None:
    from src.sdlc_cli.__main__ import main

    db_path = tmp_path / "dispatch.db"
    code = main([
        "run-task",
        "--description", "dispatch",
        "--db", str(db_path),
        "--autonomy-class", "A",
        "--json",
    ])
    captured = capsys.readouterr()
    assert code == 0, captured.out + captured.err
    data = json.loads(captured.out)
    assert data["status"] == "done"


def test_cli_main_dispatch_audit_task(tmp_path: Path, capsys) -> None:
    from src.sdlc_cli.__main__ import main as cli_main
    from src.sdlc_cli.run_task import main as run_main

    db_path = tmp_path / "dispatch-audit.db"
    code = run_main([
        "--description", "dispatch audit",
        "--db", str(db_path),
        "--autonomy-class", "A",
        "--json",
    ])
    out = capsys.readouterr().out
    assert code == 0
    task_id = json.loads(out)["task_id"]

    audit_code = cli_main([
        "audit-task",
        "--task-id", task_id,
        "--db", str(db_path),
        "--json",
    ])
    audit_out = capsys.readouterr().out
    assert audit_code in (0, 6)
    audit = json.loads(audit_out)
    assert audit["task_id"] == task_id


def test_cli_run_task_dry_run(tmp_path: Path, capsys) -> None:
    from src.sdlc_cli.run_task import main

    code = main([
        "--description", "dry",
        "--autonomy-class", "A",
        "--json",
        "--dry-run",
    ])
    captured = capsys.readouterr()
    assert code == 0, captured.out + captured.err
    data = json.loads(captured.out)
    assert data["status"] == "done"
    assert data["dry_run"] is True
    assert data["db_path"] is None


def test_cli_run_task_main_human_output(tmp_path: Path, capsys) -> None:
    from src.sdlc_cli.run_task import main

    db_path = tmp_path / "run-human.db"
    code = main([
        "--description", "human",
        "--db", str(db_path),
        "--autonomy-class", "A",
        "--task-idempotency-key", "k-human",
    ])
    out = capsys.readouterr().out
    assert code == 0, out
    assert "task_id:" in out
    assert "status: done" in out
    assert "deduplicated_task:" in out
    assert "task_idempotency_key: k-human" in out
    assert "evidence:" in out
    assert "metrics:" in out
    assert "duration_ms:" in out


def test_cli_run_task_main_exception_json(capsys) -> None:
    from src.sdlc_cli.run_task import main

    # --db ausente em diretório inválido via dry-run? Melhor forçar erro: db_path inválido
    code = main([
        "--description", "err",
        "--db", "/proc/does-not-exist/run.db",
        "--autonomy-class", "A",
        "--json",
    ])
    out = capsys.readouterr().out
    assert code == 1
    data = json.loads(out)
    assert data["status"] == "blocked"
    assert "error" in data


def test_cli_main_dispatch_metrics(tmp_path: Path, capsys) -> None:
    from src.sdlc_cli.__main__ import main as cli_main
    from src.sdlc_cli.run_task import main as run_main

    db_path = tmp_path / "m.db"
    code = run_main([
        "--description", "m",
        "--db", str(db_path),
        "--autonomy-class", "A",
        "--json",
    ])
    capsys.readouterr()
    assert code == 0

    code2 = cli_main(["metrics", "--db", str(db_path), "--json"])
    out = capsys.readouterr().out
    assert code2 == 0
    data = json.loads(out)
    assert data["schema_name"] == "sdlc.metrics.local"


def test_cli_main_legacy_dispatch_help(capsys) -> None:
    from src.sdlc_cli.__main__ import main as cli_main

    code = cli_main([])
    out = capsys.readouterr().out
    assert code == 0
    assert "audit-task" in out.lower() or "usage" in out.lower()


def test_cli_run_task_command_executor_success() -> None:
    # Executa comando válido na whitelist
    code = run_task_main([
        "--description", "Comando python --version",
        "--executor", "command",
        "--whitelist-json", '[["python3", "--version"]]',
        "--command-json", '["python3", "--version"]',
        "--dry-run",
        "--json",
    ])
    assert code == 0


def test_cli_run_task_command_executor_outside_whitelist() -> None:
    # Comando fora da whitelist -> bloqueado
    code = run_task_main([
        "--description", "Comando não autorizado",
        "--executor", "command",
        "--whitelist-json", '[["python3", "--version"]]',
        "--command-json", '["ls", "-la"]',
        "--dry-run",
        "--json",
    ])
    assert code != 0


def test_cli_run_task_command_executor_missing_whitelist() -> None:
    # Falta de whitelist -> exit code 10
    code = run_task_main([
        "--description", "Comando sem whitelist",
        "--executor", "command",
        "--dry-run",
        "--json",
    ])
    assert code == 10


def test_cli_run_task_command_executor_invalid_json() -> None:
    # JSON malformado -> exit code 10
    code = run_task_main([
        "--description", "Comando com JSON inválido",
        "--executor", "command",
        "--whitelist-json", 'invalido',
        "--dry-run",
        "--json",
    ])
    assert code == 10


def test_cli_run_task_with_spec_file(tmp_path: Path) -> None:
    spec_path = tmp_path / "task.md"
    spec_path.write_text(
        "+++\n"
        "title = 'Spec Task'\n"
        "autonomy_class = 'A'\n"
        "+++\n"
        "Descrição via spec file\n",
        encoding="utf-8",
    )
    code = run_task_main([
        "--spec-file", str(spec_path),
        "--dry-run",
        "--json",
    ])
    assert code == 0


def test_cli_run_task_spec_file_override_by_cli(tmp_path: Path) -> None:
    spec_path = tmp_path / "task.md"
    spec_path.write_text(
        "+++\n"
        "title = 'Spec Task'\n"
        "autonomy_class = 'C'\n"
        "+++\n"
        "Descrição via spec\n",
        encoding="utf-8",
    )
    # CLI fornece --autonomy-class A e sobrescreve 'C' da spec
    code = run_task_main([
        "--spec-file", str(spec_path),
        "--autonomy-class", "A",
        "--dry-run",
        "--json",
    ])
    assert code == 0


def test_cli_run_task_missing_description_and_spec() -> None:
    code = run_task_main(["--dry-run", "--json"])
    assert code == 10
