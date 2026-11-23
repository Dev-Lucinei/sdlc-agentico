"""Entry point: `python -m sdlc_cli ...`."""

from __future__ import annotations

import sys


def main(argv: list[str] | None = None) -> int:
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

    # Compat: sem subcomando explícito, delega ao audit-task (comportamento legado).
    from .audit_task import main as audit_task_main

    return audit_task_main(args)


if __name__ == "__main__":
    raise SystemExit(main())
