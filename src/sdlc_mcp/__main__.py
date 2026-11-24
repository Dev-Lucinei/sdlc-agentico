"""Entrypoint para execução direta do módulo: `python3 -m src.sdlc_mcp`."""

from __future__ import annotations

import sys

from src.sdlc_mcp.server import main

if __name__ == "__main__":
    sys.exit(main())
