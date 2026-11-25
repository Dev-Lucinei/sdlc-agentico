"""Testes para correlation_scope() em src.observability (T9, DEC-045)."""

from __future__ import annotations

import pytest

from src.observability import (
    correlation_scope,
    get_correlation_id,
    set_correlation_id,
)


@pytest.fixture(autouse=True)
def _reset_correlation_id():
    set_correlation_id(None)
    yield
    set_correlation_id(None)


def test_correlation_scope_generates_new_id() -> None:
    """Sem argumento, correlation_scope gera um novo correlation_id."""
    assert get_correlation_id() is None
    with correlation_scope() as cid:
        assert isinstance(cid, str)
        assert len(cid) > 0
        assert get_correlation_id() == cid


def test_correlation_scope_uses_provided_id() -> None:
    """Com correlation_id fornecido, usa exatamente esse valor."""
    custom_id = "my-custom-correlation-id"
    with correlation_scope(custom_id) as cid:
        assert cid == custom_id
        assert get_correlation_id() == custom_id


def test_correlation_scope_restores_previous_id_on_exit() -> None:
    """Ao sair do scope, o correlation_id anterior é restaurado."""
    set_correlation_id("outer-id")
    with correlation_scope("inner-id") as cid:
        assert cid == "inner-id"
        assert get_correlation_id() == "inner-id"
    assert get_correlation_id() == "outer-id"


def test_correlation_scope_restores_none_on_exit() -> None:
    """Se não havia correlation_id antes, deve restaurar para None."""
    assert get_correlation_id() is None
    with correlation_scope("temp-id"):
        assert get_correlation_id() == "temp-id"
    assert get_correlation_id() is None


def test_correlation_scope_restores_on_exception() -> None:
    """O correlation_id é restaurado mesmo se uma exceção ocorrer dentro do scope."""
    set_correlation_id("before")
    with pytest.raises(RuntimeError, match="boom"):
        with correlation_scope("during"):
            assert get_correlation_id() == "during"
            raise RuntimeError("boom")
    assert get_correlation_id() == "before"


def test_correlation_scope_nested() -> None:
    """Scopes aninhados funcionam corretamente (cada um restaura o anterior)."""
    with correlation_scope("outer") as outer_cid:
        assert get_correlation_id() == "outer"
        with correlation_scope("inner") as inner_cid:
            assert get_correlation_id() == "inner"
            assert inner_cid == "inner"
        assert get_correlation_id() == "outer"
        assert outer_cid == "outer"


def test_correlation_scope_exported_in_all() -> None:
    """correlation_scope deve estar em __all__ de observability."""
    from src import observability
    assert "correlation_scope" in observability.__all__
