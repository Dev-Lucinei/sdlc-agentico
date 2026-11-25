"""Subcomando `ingest-plan` — ingestão atômica em lote de tarefas (PROD-03)."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from src.ingest import IngestPlanResult, ingest_plan, parse_plan_file, validate_ingest_plan


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="sdlc_cli ingest-plan",
        description="Ingere um plano estruturado de tarefas (.json ou .md) no SQLite.",
    )
    parser.add_argument(
        "--plan-file",
        required=True,
        help="Caminho do arquivo de plano (.json ou .md com frontmatter TOML/JSON).",
    )
    parser.add_argument(
        "--db",
        required=True,
        help="Caminho do banco SQLite do SDLC.",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Emite relatório estruturado em JSON para stdout.",
    )
    return parser


def _emit(result: IngestPlanResult, *, as_json: bool) -> None:
    if as_json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return
    print(
        f"total={result['total']} inserted={result['inserted']} "
        f"deduplicated={result['deduplicated']} conflict={result['conflict']} "
        f"error={result['error']} rolled_back={result['rolled_back']}"
    )
    for item in result["tasks"]:
        detail = f" ({item['detail']})" if item["detail"] else ""
        print(f"  [{item['index']}] {item['status']}: {item['title']} -> {item['task_id']}{detail}")


def main(argv: list[str] | None = None) -> int:
    exit_cli_argument_error = 10
    parser = _build_parser()
    try:
        args = parser.parse_args(argv)
    except SystemExit as exc:
        return int(exc.code) if isinstance(exc.code, int) and exc.code != 0 else (
            exit_cli_argument_error if exc.code != 0 else 0
        )

    plan_path = Path(args.plan_file)
    try:
        raw_plan: dict[str, Any] = parse_plan_file(plan_path)
        tasks = validate_ingest_plan(raw_plan)
    except (FileNotFoundError, ValueError) as exc:
        if args.json:
            print(json.dumps({"status": "error", "error": str(exc)}, ensure_ascii=False))
        else:
            print(f"Erro de validação do plano: {exc}")
        return exit_cli_argument_error

    result = ingest_plan(tasks, db_path=args.db)
    _emit(result, as_json=bool(args.json))
    return 1 if result["error"] > 0 else 0
