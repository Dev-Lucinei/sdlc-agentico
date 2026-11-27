"""Adaptador CLI fino para `sdlc audit-task` (auditoria end-to-end de task).

Mantém compatibilidade de import: símbolos históricos permanecem acessíveis
neste módulo (reexports do núcleo canônico em src.application.audit).
"""

from __future__ import annotations

import json
from typing import Any

from ..application.audit import (  # noqa: F401
    EVENT_APPROVAL_GRANTED,
    EVENT_RUN_DONE,
    EVENT_RUN_EMITTED,
    EVENT_RUN_STARTED,
    EVENT_STATE_TRANSITION,
    KNOWN_STATUSES,
    _build_trace,
    _check_approval,
    _check_chain,
    _check_correlation,
    _check_envelope,
    _check_evidence,
    _check_idempotency,
    _check_summary,
    _check_transitions,
    _events_for_task,
    _has_run_done,
    _non_empty,
    _payload,
    _resolve_db,
    _task_exists,
    _task_id_of,
    audit_task,
    run_audit,
    timeline,
)


def _render_text(result: dict[str, Any], replay: bool = False) -> str:
    lines: list[str] = []
    lines.append(f"Audit: task {result['task_id']}")
    lines.append(f"Verdict: {result['verdict']}")
    lines.append("")
    lines.append("Checks:")
    for c in result.get("checks", []):
        st = c.get("status")
        bracket = "[✓]" if st == "PASS" else ("[✗]" if st == "FAIL" else "[ ]")
        lines.append(f"  {bracket} {c['n']}. {c['name']:<28} ({c.get('details','')})")
    lines.append("")
    vlist = result.get("violations", [])
    if vlist:
        lines.append("Violations:")
        for v in vlist:
            eid = v.get("event_id")
            prefix = f"{eid}: " if eid else ""
            lines.append(f"  - {prefix}{v.get('reason')}")
        lines.append("")
    cs = result.get("chain_summary", {})
    lines.append(f"Chain: {cs.get('events', 0)} events, ok={cs.get('chain_ok')}")
    tr = result.get("trace")
    if isinstance(tr, dict):
        lines.append("")
        lines.append("Trace:")
        lines.append(f"  task_id: {tr.get('task_id')}")
        lines.append(f"  correlation_id: {tr.get('correlation_id')}")
        lines.append(f"  run_id: {tr.get('run_id')}")
        if tr.get("summary_id"):
            lines.append(f"  summary_id: {tr.get('summary_id')}")
        if tr.get("envelope_id"):
            lines.append(f"  envelope_id: {tr.get('envelope_id')}")
        ebt = tr.get("event_ids_by_type")
        if isinstance(ebt, dict) and ebt:
            lines.append("  event_ids_by_type:")
            for etype, eids in ebt.items():
                lines.append(f"    - {etype}: {', '.join(str(e) for e in eids)}")
    if replay and result.get("timeline"):
        lines.append("")
        lines.append("Timeline:")
        for t in result["timeline"]:
            lines.append(f"  {t.get('timestamp')}  {t.get('event_type')}  {t.get('event_id')}")
    metrics_raw = result.get("metrics")
    audit_metrics: dict[str, Any] = metrics_raw if isinstance(metrics_raw, dict) else {}
    audit_ms = result.get("audit_duration_ms", audit_metrics.get("audit_duration_ms"))
    if audit_ms is not None:
        ms = audit_ms
        lines.append("")
        lines.append(f"Audit metrics: audit_duration_ms={ms}")
    lines.append("")
    lines.append("Evidence: run `sdlc_cli audit-task --task-id X --json` para detalhes")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    import argparse

    parser = argparse.ArgumentParser(description="Audita uma task end-to-end.")
    sub = parser.add_subparsers(dest="command")
    p = sub.add_parser("audit-task", help="Audita uma task.")
    p.add_argument("--task-id", required=True)
    p.add_argument("--json", action="store_true")
    p.add_argument("--replay", action="store_true")
    p.add_argument("--db", default=None)
    args = parser.parse_args(argv)

    if args.command != "audit-task":
        parser.print_help()
        return 0

    result, exit_code = run_audit(
        task_id=args.task_id,
        db_path=args.db,
        replay=args.replay,
    )

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2, default=str))
    else:
        print(_render_text(result, replay=args.replay))

    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
