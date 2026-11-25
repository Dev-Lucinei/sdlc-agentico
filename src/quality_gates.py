"""Portoes de qualidade com thresholds alinhados ao pyproject.toml (DEC-045).

Thresholds (D-V0-01 / DEC-036 / DEC-045 B1):
- cobertura minima lida de pyproject.toml [tool.coverage.report].fail_under (vigente: 80%)
- erros criticos de linting = 0
Comparacoes de regressao contra historico inexistente sao ignoradas (R7).
"""

from __future__ import annotations

import tomllib
from pathlib import Path

from .observability import get_logger, metrics

logger = get_logger(__name__)

_DEFAULT_FAIL_UNDER: float = 80.0


def load_fail_under(pyproject_path: Path | None = None) -> float:
    """Lê tool.coverage.report.fail_under do pyproject.toml (fallback 80.0)."""
    candidates = (
        [pyproject_path]
        if pyproject_path is not None
        else [
            Path(__file__).resolve().parent.parent / "pyproject.toml",
            Path.cwd() / "pyproject.toml",
        ]
    )
    for path in candidates:
        if path.is_file():
            try:
                data = tomllib.loads(path.read_text(encoding="utf-8"))
                val = data["tool"]["coverage"]["report"]["fail_under"]
                return float(val)
            except (OSError, KeyError, TypeError, ValueError, tomllib.TOMLDecodeError) as exc:
                logger.warning("Falha ao ler fail_under de %s: %s", path, exc)
    return _DEFAULT_FAIL_UNDER


# Thresholds canonicos (DEC-045 B1): alinhados ao pyproject.toml.
MIN_COVERAGE_PERCENT: float = load_fail_under()
MAX_CRITICAL_ERRORS: int = 0


def quality_gate(
    coverage_percent: float,
    critical_errors: int,
) -> tuple[bool, str]:
    """Avalia o portao de qualidade com thresholds absolutos.

    Retorna (aprovado, motivo).
    """
    if coverage_percent < MIN_COVERAGE_PERCENT:
        reason = f"cobertura {coverage_percent} < {MIN_COVERAGE_PERCENT}"
        metrics.increment("gate_fail")
        logger.warning(
            "quality_gate FAIL: %s",
            reason,
            extra={"event": "quality_gate.fail", "reason": reason,
                   "coverage_percent": coverage_percent,
                   "critical_errors": critical_errors},
        )
        return False, reason
    if critical_errors > MAX_CRITICAL_ERRORS:
        reason = f"erros criticos {critical_errors} > {MAX_CRITICAL_ERRORS}"
        metrics.increment("gate_fail")
        logger.warning(
            "quality_gate FAIL: %s",
            reason,
            extra={"event": "quality_gate.fail", "reason": reason,
                   "coverage_percent": coverage_percent,
                   "critical_errors": critical_errors},
        )
        return False, reason
    metrics.increment("gate_pass")
    logger.info(
        "quality_gate PASS",
        extra={"event": "quality_gate.pass",
               "coverage_percent": coverage_percent,
               "critical_errors": critical_errors},
    )
    return True, "ok"


class QualityGate:
    def check(self, coverage_percent: float, critical_errors: int) -> tuple[bool, str]:
        return quality_gate(coverage_percent, critical_errors)

    def run(self, coverage_percent: float, critical_errors: int) -> tuple[bool, str]:
        return quality_gate(coverage_percent, critical_errors)

