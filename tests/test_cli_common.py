"""Testes para src.sdlc_cli._common — helpers de parsing de CLI (T7, DEC-045)."""

from __future__ import annotations

import pytest

from src.sdlc_cli._common import parse_json_flag, resolve_db_path

# ---------------------------------------------------------------------------
# resolve_db_path
# ---------------------------------------------------------------------------

def test_resolve_db_path_cli_wins_over_all() -> None:
    result = resolve_db_path(cli_db="/cli.db", spec_db="/spec.db", default="/default.db")
    assert result == "/cli.db"


def test_resolve_db_path_spec_wins_over_default() -> None:
    result = resolve_db_path(cli_db=None, spec_db="/spec.db", default="/default.db")
    assert result == "/spec.db"


def test_resolve_db_path_default_fallback() -> None:
    result = resolve_db_path(cli_db=None, spec_db=None, default="/default.db")
    assert result == "/default.db"


def test_resolve_db_path_all_none_returns_none() -> None:
    assert resolve_db_path(cli_db=None, spec_db=None, default=None) is None


def test_resolve_db_path_empty_string_skipped() -> None:
    result = resolve_db_path(cli_db="", spec_db="  ", default="/default.db")
    assert result == "/default.db"


def test_resolve_db_path_whitespace_stripped() -> None:
    result = resolve_db_path(cli_db="  /cli.db  ")
    assert result == "/cli.db"


# ---------------------------------------------------------------------------
# parse_json_flag
# ---------------------------------------------------------------------------

def test_parse_json_flag_none_returns_none() -> None:
    assert parse_json_flag(None, "flag") is None


def test_parse_json_flag_empty_string_returns_none() -> None:
    assert parse_json_flag("", "flag") is None
    assert parse_json_flag("   ", "flag") is None


def test_parse_json_flag_valid_dict() -> None:
    result = parse_json_flag('{"key": "value", "num": 42}', "myarg")
    assert result == {"key": "value", "num": 42}


def test_parse_json_flag_valid_list() -> None:
    result = parse_json_flag('[1, 2, 3]', "items")
    assert result == [1, 2, 3]


def test_parse_json_flag_valid_string_literal() -> None:
    result = parse_json_flag('"hello"', "text")
    assert result == "hello"


def test_parse_json_flag_invalid_raises_value_error() -> None:
    with pytest.raises(ValueError, match="JSON inválido"):
        parse_json_flag("{not: valid}", "myarg")


def test_parse_json_flag_error_message_contains_flag_name() -> None:
    with pytest.raises(ValueError, match="--my_flag"):
        parse_json_flag("{{broken", "my_flag")


# ---------------------------------------------------------------------------
# Modo compat CLI com aviso de depreciação (T7)
# ---------------------------------------------------------------------------

def test_compat_mode_prints_deprecation_warning(capsys) -> None:  # type: ignore[no-untyped-def]
    """Invocar __main__ sem subcomando deve emitir aviso de depreciação no stderr."""
    import subprocess
    import sys

    result = subprocess.run(
        [sys.executable, "-m", "sdlc_cli"],
        capture_output=True,
        text=True,
        cwd="/home/lucinei/projetos/sdlc-agentico",
        env={"PYTHONPATH": "/home/lucinei/projetos/sdlc-agentico/src", **__import__("os").environ},
    )
    # O aviso deve aparecer no stderr
    assert "depreciado" in result.stderr.lower() or "AVISO" in result.stderr
