"""Subcomando `run-task` — executa runner determinístico com eventos auditáveis."""

from __future__ import annotations

import argparse
import json
import os
import tempfile
from typing import Any

from src.runner import run_task


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Executa uma task agentica determinística.")
    parser.add_argument("--description", default=None, help="Descrição/objetivo da task.")
    parser.add_argument(
        "--spec-file",
        default=None,
        help="Caminho para arquivo de especificação estruturada (Markdown/TOML).",
    )
    parser.add_argument("--db", default=None, help="Caminho do SQLite para persistência.")
    parser.add_argument(
        "--autonomy-class",
        default="A",
        choices=["A", "B", "C"],
        help="Classe de autonomia (A/B/C).",
    )
    parser.add_argument("--task-id", default=None, help="Task ID (opcional).")
    parser.add_argument("--correlation-id", default=None, help="Correlation ID (opcional).")
    parser.add_argument(
        "--task-idempotency-key",
        default=None,
        help="Idempotency key da task (LAC-IDEMP-02/D4, opcional).",
    )
    parser.add_argument("--json", action="store_true", help="Emite JSON em stdout.")
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Executa sem persistência permanente (usa DB temporário removido ao final).",
    )
    parser.add_argument(
        "--executor",
        default="local",
        choices=["local", "command"],
        help="Tipo de executor ('local' ou 'command').",
    )
    parser.add_argument(
        "--command-json",
        default=None,
        help="Comando em JSON (lista de strings, obrigatório para executor 'command').",
    )
    parser.add_argument(
        "--whitelist-json",
        default=None,
        help="Whitelist em JSON (lista de listas de strings, obrigatória para executor 'command').",
    )
    return parser


def _emit(result: dict[str, Any], *, as_json: bool) -> None:
    if as_json:
        print(json.dumps(result, ensure_ascii=False, indent=2, default=str))
        return
    print(f"task_id: {result.get('task_id')}")
    print(f"status: {result.get('status')}")
    print(f"task_status: {result.get('task_status')}")
    print(f"correlation_id: {result.get('correlation_id')}")
    if result.get("run_id") is not None:
        print(f"run_id: {result.get('run_id')}")
    print(f"db_path: {result.get('db_path')}")
    if "deduplicated_task" in result:
        print(f"deduplicated_task: {result.get('deduplicated_task')}")
    if result.get("task_idempotency_key") is not None:
        print(f"task_idempotency_key: {result.get('task_idempotency_key')}")
    event_ids_by_type = result.get("event_ids_by_type")
    if isinstance(event_ids_by_type, dict) and event_ids_by_type:
        print("event_ids_by_type:")
        for etype, eids in event_ids_by_type.items():
            print(f"  - {etype}: {', '.join(str(e) for e in eids)}")
    print("evidence:")
    for ev in result.get("evidence", []) or []:
        print(f"  - {ev}")
    metrics = result.get("metrics")
    if isinstance(metrics, dict):
        print("metrics:")
        print(f"  - started_at: {metrics.get('started_at')}")
        print(f"  - finished_at: {metrics.get('finished_at')}")
        print(f"  - duration_ms: {metrics.get('duration_ms')}")
        print(f"  - outcome: {metrics.get('outcome')}")
        print(f"  - deduplicated_task: {metrics.get('deduplicated_task')}")
        print(f"  - reexecution: {metrics.get('reexecution')}")
    if result.get("blocked_reason"):
        print(f"blocked_reason: {result['blocked_reason']}")


def main(argv: list[str] | None = None) -> int:
    EXIT_CLI_ARGUMENT_ERROR = 10
    parser = _build_parser()
    try:
        args = parser.parse_args(argv)
    except SystemExit as exc:
        return EXIT_CLI_ARGUMENT_ERROR if exc.code != 0 else 0

    from src.task_spec import TaskSpec, load_task_spec_file

    spec: TaskSpec = {}
    if args.spec_file:
        try:
            spec = load_task_spec_file(args.spec_file)
        except Exception as exc:
            err = {
                "status": "blocked",
                "error": f"erro ao ler spec-file: {exc}",
                "task_id": args.task_id,
            }
            _emit(err, as_json=args.json)
            return EXIT_CLI_ARGUMENT_ERROR

    # Precedência: CLI > Spec > Default
    description = args.description or spec.get("description")
    if not description or not description.strip():
        err = {
            "status": "blocked",
            "error": "descrição da task é obrigatória (via --description ou no spec file)",
            "task_id": args.task_id,
        }
        _emit(err, as_json=args.json)
        return EXIT_CLI_ARGUMENT_ERROR

    autonomy_class = (
        args.autonomy_class
        if argv is not None and "--autonomy-class" in argv
        else spec.get("autonomy_class") or args.autonomy_class
    )
    task_id = args.task_id or spec.get("task_id")
    correlation_id = args.correlation_id or spec.get("correlation_id")
    idempotency_key = args.task_idempotency_key or spec.get("task_idempotency_key")
    executor_choice = (
        args.executor
        if argv is not None and "--executor" in argv
        else spec.get("executor") or args.executor
    )

    executor_name: str | None = None
    executor_kwargs: dict[str, Any] | None = None

    if executor_choice == "command":
        executor_name = "command"
        whitelist_raw = None
        if args.whitelist_json:
            try:
                whitelist_raw = json.loads(args.whitelist_json)
            except Exception as exc:
                err = {
                    "status": "blocked",
                    "error": f"--whitelist-json inválido: {exc}",
                    "task_id": task_id,
                }
                _emit(err, as_json=args.json)
                return EXIT_CLI_ARGUMENT_ERROR
        elif "whitelist" in spec:
            whitelist_raw = spec["whitelist"]

        if not whitelist_raw:
            err = {
                "status": "blocked",
                "error": "executor 'command' exige whitelist explícita (via CLI ou spec)",
                "task_id": task_id,
            }
            _emit(err, as_json=args.json)
            return EXIT_CLI_ARGUMENT_ERROR

        if not isinstance(whitelist_raw, list):
            err = {
                "status": "blocked",
                "error": "whitelist deve ser uma lista de comandos (listas de strings)",
                "task_id": task_id,
            }
            _emit(err, as_json=args.json)
            return EXIT_CLI_ARGUMENT_ERROR

        cmd_list: list[str] | None = None
        if args.command_json:
            try:
                cmd_raw = json.loads(args.command_json)
            except Exception as exc:
                err = {
                    "status": "blocked",
                    "error": f"--command-json inválido: {exc}",
                    "task_id": task_id,
                }
                _emit(err, as_json=args.json)
                return EXIT_CLI_ARGUMENT_ERROR

            if not isinstance(cmd_raw, list) or not all(isinstance(x, str) for x in cmd_raw):
                err = {
                    "status": "blocked",
                    "error": "--command-json deve ser uma lista de strings",
                    "task_id": task_id,
                }
                _emit(err, as_json=args.json)
                return EXIT_CLI_ARGUMENT_ERROR
            cmd_list = cmd_raw
        elif "command" in spec:
            cmd_list = spec["command"]

        executor_kwargs = {
            "whitelist": whitelist_raw,
            "command": cmd_list,
            "dry_run": args.dry_run,
        }

    db_path = args.db
    temp_db: str | None = None
    try:
        if args.dry_run:
            fd, temp_db = tempfile.mkstemp(suffix=".db", prefix="sdlc-dryrun-")
            os.close(fd)
            db_path = temp_db

        result = run_task(
            description=description,
            db_path=db_path,
            autonomy_class=autonomy_class,
            executor=None,
            executor_name=executor_name,
            executor_kwargs=executor_kwargs,
            task_id=task_id,
            correlation_id=correlation_id,
            task_idempotency_key=idempotency_key,
        )

        if args.dry_run:
            result = dict(result)
            result["dry_run"] = True
            result["db_path"] = None
            result["events_emitted"] = list(result.get("events_emitted") or [])
            # não manter DB temporário
        _emit(result, as_json=args.json)

        status = result.get("status")
        return 0 if status == "done" else 1
    except Exception as exc:
        err = {
            "status": "blocked",
            "error": str(exc),
            "task_id": args.task_id,
        }
        _emit(err, as_json=args.json)
        return 1
    finally:
        if temp_db and os.path.exists(temp_db):
            try:
                os.remove(temp_db)
            except OSError:
                pass


if __name__ == "__main__":
    raise SystemExit(main())
