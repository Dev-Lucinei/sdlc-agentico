"""Implementação de `sdlc audit-task` — auditoria end-to-end de uma task.

Stdlib only (sqlite3, json, argparse, sys, os, pathlib). Reusa
src/persistence.py, src/contract_validator.py e src/state.py (sem duplicar lógica).
Read-only: não escreve em .agents/ nem em src/.

Contrato de leitura de eventos (D2, consumidor defensivo):
- Entrada: task_id + DB de persistência (PersistenceDB).
- Leitura: db.list_events() filtrado por task_id, depois deduplicado por
  idempotency_key via src.persistence.dedupe_events_by_key.
- Semântica de dedupe: eventos com mesma idempotency_key não-nula colapsam
  mantendo a PRIMEIRA ocorrência; eventos keyless (idempotency_key is None)
  passam todos sem colapsar entre si.
- Ordem: preservada (estável, ordem de entrada).
- Não-mutação: dedupe_events_by_key não muta a entrada; retorna nova lista.
- Idempotência: reexecutar a mesma leitura/auditoria sobre o mesmo DB produz
  o mesmo resultado (verdict/checks/violations/timeline) deterministicamente.
- Erros: DB ausente/inválida segue contrato de PersistenceDB/create_test_db;
  task inexistente retorna verdict NO_TASK.
"""

from __future__ import annotations

import json
import os
import time
from pathlib import Path
from typing import Any

from src.contract_validator import validate as validate_contract
from src.persistence import (
    PersistenceDB,
    PersistenceIntegrityError,
    create_test_db,
    dedupe_events_by_key,
)
from src.state import validate_transition

KNOWN_STATUSES = {
    "todo",
    "ready",
    "in_progress",
    "done",
    "partial",
    "blocked",
    "completed",
    "approved",
    "rejected",
    "pending",
    "condicional",
    "recebendo",
    "emitindo",
}

EVENT_RUN_STARTED = "run.started"
EVENT_RUN_EMITTED = "run.emitted"
EVENT_RUN_DONE = "run.done"
EVENT_APPROVAL_GRANTED = "approval.granted"
EVENT_STATE_TRANSITION = "state.transition"


def _payload(ev: dict[str, Any]) -> dict[str, Any]:
    p = ev.get("payload")
    if isinstance(p, dict):
        return p
    return {}


def _task_id_of(ev: dict[str, Any]) -> str | None:
    p = _payload(ev)
    if isinstance(p.get("task_id"), str):
        return p["task_id"]
    t = p.get("task")
    if isinstance(t, dict) and isinstance(t.get("id"), str):
        return t["id"]
    if isinstance(t, str):
        return t
    return None


def _events_for_task(db: PersistenceDB, task_id: str) -> list[dict[str, Any]]:
    """Retorna eventos da task em visão deduplicada defensiva.

    Contrato I/O:
    - Entrada: db (PersistenceDB) e task_id (str).
    - Saída: nova lista de eventos da task, deduplicada por idempotency_key
      via dedupe_events_by_key (primeira ocorrência vence; keyless preservados;
      ordem preservada; entrada não mutada).
    - Idempotência: mesma entrada => mesma saída.
    """
    all_events = db.list_events()
    out: list[dict[str, Any]] = []
    for ev in all_events:
        if _task_id_of(ev) == task_id:
            out.append(ev)
    return dedupe_events_by_key(out)


def _task_exists(db: PersistenceDB, task_id: str) -> bool:
    if db.get_task(task_id) is not None:
        return True
    return len(_events_for_task(db, task_id)) > 0


def _has_run_done(events: list[dict[str, Any]]) -> bool:
    return any(e.get("event_type") == EVENT_RUN_DONE for e in events)


def _non_empty(value: Any) -> bool:
    if value is None:
        return False
    if isinstance(value, str):
        return value.strip() != ""
    if isinstance(value, (list, tuple, dict, set)):
        return len(value) > 0
    return True


def _resolve_db(db: Any = None, db_path: Any = None) -> PersistenceDB:
    if isinstance(db, PersistenceDB):
        return db
    path = db_path
    if path is None:
        env = os.environ.get("SDLC_DB_PATH") or os.environ.get("SDLC_AGENTICO_DB")
        if env:
            path = env
    if path is not None:
        p = Path(path)
        if p.is_file():
            try:
                db_obj = PersistenceDB(path=p)
                db_obj.connect()
                return db_obj
            except PersistenceIntegrityError as exc:
                # Cenário defensivo D2: DB legada/dirty pode conter duplicatas keyed
                # que impedem criar o índice UNIQUE parcial. O audit-task é read-only
                # e deduplica na leitura; toleramos apenas essa falha específica.
                if "ux_events_idempotency_key" not in str(exc):
                    raise
                db_obj = PersistenceDB(path=p)
                orig_ensure = db_obj._ensure_schema

                def _ensure_tolerant(conn):  # type: ignore[no-untyped-def]
                    try:
                        orig_ensure(conn)
                    except PersistenceIntegrityError as inner:
                        if "ux_events_idempotency_key" not in str(inner):
                            raise
                        conn.commit()

                db_obj._ensure_schema = _ensure_tolerant  # type: ignore[method-assign]
                db_obj.connect()
                return db_obj
    return create_test_db()


def _check_chain(db: PersistenceDB, events: list[dict[str, Any]]) -> dict[str, Any]:
    result = db.verify_chain()
    if result.ok:
        return {
            "n": 1,
            "name": "Event chain integrity",
            "status": "PASS",
            "details": f"{result.eventos_verificados} events, chain válido",
        }
    return {
        "n": 1,
        "name": "Event chain integrity",
        "status": "FAIL",
        "details": (
            f"chain quebrada no rowid={result.primeiro_elo_invalido} "
            f"({result.eventos_verificados} verificados)"
        ),
    }


def _check_correlation(events: list[dict[str, Any]]) -> dict[str, Any]:
    if not events:
        return {"n": 2, "name": "Correlation chain", "status": "PASS",
                "details": "0 events"}
    cids: list[str] = []
    missing = 0
    for ev in events:
        p = _payload(ev)
        cid = p.get("correlation_id")
        if not isinstance(cid, str) or not cid:
            corr = p.get("correlation")
            if isinstance(corr, dict) and isinstance(corr.get("id"), str):
                cid = corr["id"]
        if isinstance(cid, str) and cid:
            cids.append(cid)
        else:
            missing += 1
    if missing and not cids:
        return {"n": 2, "name": "Correlation chain", "status": "PASS",
                "details": f"{len(events)} events, sem correlation_id (n/a)"}
    if missing:
        return {"n": 2, "name": "Correlation chain", "status": "FAIL",
                "details": f"{missing} events sem correlation_id"}
    distinct = set(cids)
    if len(distinct) > 1:
        return {"n": 2, "name": "Correlation chain", "status": "FAIL",
                "details": f"{len(distinct)} correlation_ids distintos"}
    return {"n": 2, "name": "Correlation chain", "status": "PASS",
            "details": f"{len(events)}/{len(events)} events linked"}


def _check_envelope(events: list[dict[str, Any]]) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    started = [e for e in events if e.get("event_type") == EVENT_RUN_STARTED]
    violations: list[dict[str, Any]] = []
    if not started:
        return ({"n": 3, "name": "Envelope validity", "status": "SKIP",
                 "details": "no run.started"}, violations)
    total = 0
    failed = 0
    for ev in started:
        p = _payload(ev)
        candidate = None
        if isinstance(p.get("envelope"), (dict,)):
            candidate = p["envelope"]
        elif p.get("schema_name") == "sdlc.task.delegation":
            candidate = p
        if candidate is None:
            # sem envelope referenciado -> skip this event
            continue
        total += 1
        errs = validate_contract(candidate)
        if errs:
            failed += 1
            violations.append({
                "event_id": ev.get("event_id"),
                "check": 3,
                "reason": "; ".join(errs),
            })
    if failed:
        return ({"n": 3, "name": "Envelope validity", "status": "FAIL",
                 "details": f"{failed} violation(s) in {total} envelope(s)"},
                violations)
    detail = f"{total} envelope(s) válidos" if total else "no envelopes referenced"
    return ({"n": 3, "name": "Envelope validity", "status": "PASS",
             "details": detail}, violations)


def _check_summary(events: list[dict[str, Any]]) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    emitted = [e for e in events if e.get("event_type") == EVENT_RUN_EMITTED]
    violations: list[dict[str, Any]] = []
    if not emitted:
        return ({"n": 4, "name": "Summary validity", "status": "SKIP",
                 "details": "no run.emitted"}, violations)
    total = 0
    failed = 0
    for ev in emitted:
        p = _payload(ev)
        candidate = None
        if isinstance(p.get("summary"), dict):
            candidate = p["summary"]
        elif p.get("schema_name") == "sdlc.subagent.summary":
            candidate = p
        if candidate is None:
            continue
        total += 1
        errs = validate_contract(candidate)
        if errs:
            failed += 1
            violations.append({
                "event_id": ev.get("event_id"),
                "check": 4,
                "reason": "; ".join(errs),
            })
    if failed:
        return ({"n": 4, "name": "Summary validity", "status": "FAIL",
                 "details": f"{failed} violation(s) in {total} summary(ies)"},
                violations)
    detail = f"{total} summary(ies) válidos" if total else "no summaries referenced"
    return ({"n": 4, "name": "Summary validity", "status": "PASS",
             "details": detail}, violations)


def _check_transitions(events: list[dict[str, Any]]) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    violations: list[dict[str, Any]] = []
    trans_events = [e for e in events if e.get("event_type") == EVENT_STATE_TRANSITION]
    # também considera eventos com from_status/to_status
    candidates = list(trans_events)
    for e in events:
        if e in candidates:
            continue
        p = _payload(e)
        if "from_status" in p and "to_status" in p:
            candidates.append(e)
    if not candidates:
        return ({"n": 5, "name": "State transition legality", "status": "PASS",
                 "details": "0 transitions"}, violations)
    total = len(candidates)
    failed = 0
    for ev in candidates:
        p = _payload(ev)
        fs = p.get("from_status") or p.get("from")
        ts = p.get("to_status") or p.get("to")
        if not isinstance(fs, str) or not isinstance(ts, str):
            continue
        ac = p.get("autonomy_class")
        mc = bool(p.get("manual_confirmation", False))
        if fs not in KNOWN_STATUSES or ts not in KNOWN_STATUSES:
            failed += 1
            violations.append({"event_id": ev.get("event_id"), "check": 5,
                               "reason": f"status desconhecido: {fs} -> {ts}"})
            continue
        ok, reason = validate_transition(fs, ts, autonomy_class=ac, manual_confirmation=mc)
        if not ok:
            failed += 1
            violations.append({"event_id": ev.get("event_id"), "check": 5,
                               "reason": reason or f"transição ilegal: {fs} -> {ts}"})
    if failed:
        return ({"n": 5, "name": "State transition legality", "status": "FAIL",
                 "details": f"{failed}/{total} transição(ões) ilegal(is)"},
                violations)
    return ({"n": 5, "name": "State transition legality", "status": "PASS",
             "details": f"{total}/{total} transições legais"}, violations)


def _check_evidence(events: list[dict[str, Any]]) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    done_events = [e for e in events if e.get("event_type") == EVENT_RUN_DONE]
    violations: list[dict[str, Any]] = []
    if not done_events:
        return ({"n": 6, "name": "Evidence presence", "status": "SKIP",
                 "details": "no run.done"}, violations)
    failed = 0
    for ev in done_events:
        p = _payload(ev)
        val = p.get("evidencia")
        if val is None:
            val = p.get("evidence")
        if not _non_empty(val):
            failed += 1
            violations.append({"event_id": ev.get("event_id"), "check": 6,
                               "reason": "evidencia ausente ou vazia"})
    if failed:
        return ({"n": 6, "name": "Evidence presence", "status": "FAIL",
                 "details": f"{failed}/{len(done_events)} run.done sem evidência"},
                violations)
    return ({"n": 6, "name": "Evidence presence", "status": "PASS",
             "details": f"{len(done_events)}/{len(done_events)} com evidência"},
            violations)


def _check_approval(events: list[dict[str, Any]]) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    approvals = [e for e in events if e.get("event_type") == EVENT_APPROVAL_GRANTED]
    violations: list[dict[str, Any]] = []
    if not approvals:
        return ({"n": 7, "name": "Approval traceability", "status": "SKIP",
                 "details": "no approval.granted"}, violations)
    failed = 0
    for ev in approvals:
        p = _payload(ev)
        missing = []
        # decided_by
        dbv = p.get("decided_by")
        if dbv is None:
            mr = p.get("machine_readable")
            if isinstance(mr, dict):
                dbv = mr.get("decided_by")
        if not _non_empty(dbv):
            missing.append("decided_by")
        # decided_at
        dat = p.get("decided_at")
        if dat is None:
            mr = p.get("machine_readable")
            if isinstance(mr, dict):
                dat = mr.get("decided_at")
        if not _non_empty(dat):
            missing.append("decided_at")
        # evidence
        evd = p.get("evidence")
        if evd is None:
            evd = p.get("evidencia")
        if evd is None:
            mr = p.get("machine_readable")
            if isinstance(mr, dict):
                evd = mr.get("evidence") or mr.get("evidencia")
        if not _non_empty(evd):
            missing.append("evidence")
        # DEC-039: validação estrita de human_interaction_ref e action
        # Se for evento operacional (possui action ou human_interaction_ref),
        # ambos tornam-se estritamente obrigatórios
        act = p.get("action")
        hiref = p.get("human_interaction_ref")
        if act is not None or hiref is not None:
            if not _non_empty(hiref):
                missing.append("human_interaction_ref")
            if not _non_empty(act) or act not in ("complete", "unblock"):
                missing.append("action (complete|unblock)")
        if missing:
            failed += 1
            violations.append({"event_id": ev.get("event_id"), "check": 7,
                               "reason": "missing: " + ", ".join(missing)})
    if failed:
        return ({"n": 7, "name": "Approval traceability", "status": "FAIL",
                 "details": f"{failed}/{len(approvals)} approval(s) incompletos"},
                violations)
    return ({"n": 7, "name": "Approval traceability", "status": "PASS",
             "details": f"{len(approvals)}/{len(approvals)} rastreáveis"}, violations)


def _check_idempotency(
    db: PersistenceDB,
    events: list[dict[str, Any]],
    *,
    raw_events: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Check 8: integridade de idempotência na visão deduplicada do consumidor.

    O consumidor aplica dedupe_events_by_key defensivamente (D2). Este check
    reporta a visão pós-dedupe e, quando raw_events é fornecido, quantas
    duplicatas keyed foram colapsadas. Duplicatas keyed na leitura bruta não
    causam FAIL se o consumidor as deduplicou corretamente; a falha só ocorre
    se a visão deduplicada ainda contiver duplicatas (invariante quebrada).
    """
    keyed = [e for e in events if e.get("idempotency_key") is not None]
    seen: set[str] = set()
    dup = 0
    for ev in keyed:
        k = ev.get("idempotency_key")
        ks = str(k)
        if ks in seen:
            dup += 1
        seen.add(ks)
    if dup:
        return {"n": 8, "name": "Idempotency integrity", "status": "FAIL",
                "details": f"{dup} idempotency_key duplicada(s) na visão deduplicada"}

    collapsed = 0
    if raw_events is not None:
        raw_keyed = [e for e in raw_events if e.get("idempotency_key") is not None]
        collapsed = max(0, len(raw_keyed) - len(keyed))
    suffix = f", {collapsed} colapsada(s) por dedupe defensivo" if collapsed else ""
    return {"n": 8, "name": "Idempotency integrity", "status": "PASS",
            "details": f"{len(keyed)} keyed event(s), dedupe consistente{suffix}"}


def _build_trace(task_id: str, events: list[dict[str, Any]]) -> dict[str, Any]:
    """Constrói trilha correlacionável ponta-a-ponta (aditivo, defensivo)."""
    event_ids_by_type: dict[str, list[str]] = {}
    correlation_ids: list[str] = []
    run_id: str | None = None
    summary_id: str | None = None
    envelope_id: str | None = None

    for ev in events:
        et = ev.get("event_type")
        eid = ev.get("event_id")
        if isinstance(et, str) and isinstance(eid, str):
            event_ids_by_type.setdefault(et, []).append(eid)
        if et == EVENT_RUN_STARTED and isinstance(eid, str) and run_id is None:
            run_id = eid

        p = _payload(ev)
        cid = p.get("correlation_id")
        if not isinstance(cid, str) or not cid:
            corr = p.get("correlation")
            if isinstance(corr, dict) and isinstance(corr.get("id"), str):
                cid = corr["id"]
        if isinstance(cid, str) and cid:
            correlation_ids.append(cid)

        if et == EVENT_RUN_EMITTED:
            summary = p.get("summary") if isinstance(p.get("summary"), dict) else None
            if isinstance(summary, dict):
                if summary_id is None and isinstance(summary.get("summary_id"), str):
                    summary_id = summary["summary_id"]
                if envelope_id is None and isinstance(summary.get("envelope_id"), str):
                    envelope_id = summary["envelope_id"]
                if envelope_id is None:
                    env = summary.get("envelope")
                    if isinstance(env, dict) and isinstance(env.get("envelope_id"), str):
                        envelope_id = env["envelope_id"]
        if envelope_id is None and et == EVENT_RUN_STARTED:
            env = p.get("envelope")
            if isinstance(env, dict) and isinstance(env.get("envelope_id"), str):
                envelope_id = env["envelope_id"]

    # correlação principal: primeira, mas preserva todas se houver divergência
    distinct_cids = list(dict.fromkeys(correlation_ids))
    correlation_id = distinct_cids[0] if distinct_cids else None

    trace: dict[str, Any] = {
        "task_id": task_id,
        "correlation_id": correlation_id,
        "run_id": run_id,
        "event_ids_by_type": event_ids_by_type,
    }
    if len(distinct_cids) > 1:
        trace["correlation_ids"] = distinct_cids
    if summary_id is not None:
        trace["summary_id"] = summary_id
    if envelope_id is not None:
        trace["envelope_id"] = envelope_id
    return trace


def audit_task(db: Any, task_id: str) -> dict[str, Any]:
    """Executa os 8 checks. Retorna dict com verdict, checks, violations, chain_summary."""
    db = _resolve_db(db=db)
    violations: list[dict[str, Any]] = []
    if not _task_exists(db, task_id):
        return {
            "task_id": task_id,
            "correlation_id": None,
            "run_id": None,
            "verdict": "NO_TASK",
            "checks": [],
            "violations": [],
            "chain_summary": {"events": 0, "chain_ok": db.verify_chain().ok},
            "trace": {
                "task_id": task_id,
                "correlation_id": None,
                "run_id": None,
                "event_ids_by_type": {},
            },
        }

    raw_all = db.list_events()
    raw_events = [ev for ev in raw_all if _task_id_of(ev) == task_id]
    events = dedupe_events_by_key(raw_events)
    chain_result = db.verify_chain()

    checks: list[dict[str, Any]] = []
    # 1
    c1 = _check_chain(db, events)
    checks.append(c1)
    if c1["status"] == "FAIL":
        violations.append({"event_id": None, "check": 1,
                           "reason": c1["details"]})
    # 2
    c2 = _check_correlation(events)
    checks.append(c2)
    if c2["status"] == "FAIL":
        violations.append({"event_id": None, "check": 2, "reason": c2["details"]})
    # 3
    c3, v3 = _check_envelope(events)
    checks.append(c3)
    violations.extend(v3)
    # 4
    c4, v4 = _check_summary(events)
    checks.append(c4)
    violations.extend(v4)
    # 5
    c5, v5 = _check_transitions(events)
    checks.append(c5)
    violations.extend(v5)
    # 6
    c6, v6 = _check_evidence(events)
    checks.append(c6)
    violations.extend(v6)
    # 7
    c7, v7 = _check_approval(events)
    checks.append(c7)
    violations.extend(v7)
    # 8
    c8 = _check_idempotency(db, events, raw_events=raw_events)
    checks.append(c8)
    if c8["status"] == "FAIL":
        violations.append({"event_id": None, "check": 8, "reason": c8["details"]})

    has_run_done = _has_run_done(events)
    any_fail = any(c.get("status") == "FAIL" for c in checks)

    if any_fail:
        verdict = "FAIL"
    elif not has_run_done:
        verdict = "INCOMPLETE"
    else:
        verdict = "PASS"

    trace = _build_trace(task_id, events)
    return {
        "task_id": task_id,
        "correlation_id": trace.get("correlation_id"),
        "run_id": trace.get("run_id"),
        "verdict": verdict,
        "checks": checks,
        "violations": violations,
        "chain_summary": {
            "events": len(events),
            "events_raw": len(raw_events),
            "dedupe_applied": True,
            "chain_ok": chain_result.ok,
        },
        "trace": trace,
    }


def timeline(events: list[dict[str, Any]]) -> list[dict[str, Any]]:
    ordered = sorted(events, key=lambda e: e.get("timestamp", ""))
    out = []
    for e in ordered:
        p = _payload(e)
        out.append({
            "timestamp": e.get("timestamp"),
            "event_type": e.get("event_type"),
            "event_id": e.get("event_id"),
            "evidence": p.get("evidencia") or p.get("evidence"),
        })
    return out


def run_audit(
    task_id: str,
    db: Any = None,
    db_path: Any = None,
    replay: bool = False,
) -> tuple[dict[str, Any], int]:
    t0 = time.monotonic()
    db_obj = _resolve_db(db=db, db_path=db_path)
    result = audit_task(db_obj, task_id)
    if replay:
        evs = _events_for_task(db_obj, task_id)
        result = dict(result)
        result["timeline"] = timeline(evs)
    audit_duration_ms = int((time.monotonic() - t0) * 1000)
    result = dict(result)
    result["audit_duration_ms"] = audit_duration_ms
    prev_metrics_raw = result.get("metrics")
    prev_metrics: dict[str, Any] = (
        prev_metrics_raw if isinstance(prev_metrics_raw, dict) else {}
    )
    result["metrics"] = {**prev_metrics, "audit_duration_ms": audit_duration_ms}
    exit_code = 6 if result["verdict"] == "FAIL" else 0
    return result, exit_code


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
