"""Entry point: `python -m sdlc_cli ...`."""

from __future__ import annotations

from .audit_task import main

if __name__ == "__main__":
    raise SystemExit(main())
