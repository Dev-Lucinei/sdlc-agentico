"""Entry point: `python -m sdlc_cli ...`."""

from __future__ import annotations

import sys


def main(argv: list[str] | None = None) -> int:
    from src.observability import correlation_scope

    with correlation_scope():
        args = list(sys.argv[1:] if argv is None else argv)
        if args and args[0] == "run-task":
            from .run_task import main as run_task_main

            return run_task_main(args[1:])
        if args and args[0] == "audit-task":
            from .audit_task import main as audit_task_main

            return audit_task_main(args)
        if args and args[0] in ("metrics", "run-metrics"):
            from .metrics import main as metrics_main

            return metrics_main(args[1:])
        if args and args[0] == "status":
            from .status import main as status_main

            return status_main(args[1:])
        if args and args[0] == "list":
            from .list_tasks import main as list_main

            return list_main(args[1:])
        if args and args[0] == "replay":
            from .replay import main as replay_main

            return replay_main(args[1:])
        if args and args[0] == "approve-task":
            from .approve_task import main as approve_main

            return approve_main(args[1:])
        if args and args[0] == "ingest-plan":
            from .ingest_plan import main as ingest_main

            return ingest_main(args[1:])

        # Compat: sem subcomando explícito, delega ao audit-task (comportamento legado).
        # DEPRECIADO: use 'python -m sdlc_cli audit-task' explicitamente (DEC-045/T7).
        import sys as _sys

        print(
            "AVISO: modo sem subcomando está depreciado; "
            "use 'python -m sdlc_cli audit-task' explicitamente.",
            file=_sys.stderr,
        )
        from .audit_task import main as audit_task_main

        return audit_task_main(args)


if __name__ == "__main__":
    raise SystemExit(main())
