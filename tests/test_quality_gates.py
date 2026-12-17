"""Testes de src/quality_gates.py — delegação da classe QualityGate (DEC-032 F2.5-téc)."""

from __future__ import annotations

from pathlib import Path

from src.quality_gates import (
    MAX_CRITICAL_ERRORS,
    MIN_COVERAGE_PERCENT,
    QualityGate,
    load_fail_under,
)


def test_load_fail_under_reads_pyproject_and_fallbacks(tmp_path: Path) -> None:
    assert load_fail_under() == 80.0
    missing = tmp_path / "missing.toml"
    assert load_fail_under(missing) == 80.0
    custom = tmp_path / "custom.toml"
    custom.write_text("[tool.coverage.report]\nfail_under = 85\n", encoding="utf-8")
    assert load_fail_under(custom) == 85.0


def test_quality_gate_class_delegates_to_quality_gate() -> None:
    gate = QualityGate()
    ok_run, reason_run = gate.run(MIN_COVERAGE_PERCENT, MAX_CRITICAL_ERRORS)
    ok_check, reason_check = gate.check(MIN_COVERAGE_PERCENT, MAX_CRITICAL_ERRORS)
    assert ok_run is True and reason_run == "ok"
    assert ok_check is True and reason_check == "ok"

    ok_fail, reason_fail = gate.run(0.0, MAX_CRITICAL_ERRORS)
    assert ok_fail is False and "cobertura" in reason_fail
    ok_fail_check, _ = gate.check(100.0, MAX_CRITICAL_ERRORS + 1)
    assert ok_fail_check is False
