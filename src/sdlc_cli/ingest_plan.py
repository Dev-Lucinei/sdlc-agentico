"""Subcomando `ingest-plan` — ingestão atômica em lote de tarefas (PROD-03)."""

from __future__ import annotations

import argparse
import json
from typing import Any

from ..application import IngestPlanRequest, ingest_plan_service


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


def _emit(result: dict[str, Any], *, as_json: bool) -> None:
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

    service_result = ingest_plan_service(
        IngestPlanRequest(
            plan_file=args.plan_file,
            db_path=args.db,
            source="cli",
        )
    )

    if service_result.error_kind in {"validation", "io"}:
        if args.json:
            print(
                json.dumps(
                    {"status": "error", "error": service_result.error},
                    ensure_ascii=False,
                )
            )
        else:
            print(f"Erro de validação do plano: {service_result.error}")
        return exit_cli_argument_error

    payload = service_result.payload
    if service_result.error_kind is not None and "total" not in payload:
        if args.json:
            print(json.dumps(payload, ensure_ascii=False))
        else:
            print(f"Erro: {service_result.error}")
        return 1

    _emit(payload, as_json=bool(args.json))
    return 1 if int(payload.get("error", 0)) > 0 else 0
