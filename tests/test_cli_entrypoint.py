"""Testes de paridade do shim raiz sdlc_cli e src.sdlc_cli (DEC-045 A1 / T1)."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent


def test_root_shim_and_src_cli_help_parity() -> None:
    res_root = subprocess.run(
        [sys.executable, "-m", "sdlc_cli", "--help"],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    res_src = subprocess.run(
        [sys.executable, "-m", "src.sdlc_cli", "--help"],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert res_root.returncode == 0
    assert res_src.returncode == 0
    assert res_root.stdout == res_src.stdout
