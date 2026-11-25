"""Funções de hash e canonização para o event log (DEC-045/T11)."""

from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from typing import Any


def _now() -> str:
    """Retorna timestamp UTC atual em ISO-8601."""
    return datetime.now(timezone.utc).isoformat()


def _canonical(value: Any) -> str:
    """Serializa valor como JSON canônico (sort_keys=True, ensure_ascii=False)."""
    return json.dumps(value, sort_keys=True, ensure_ascii=False, default=str)


def compute_hash(
    payload: Any,
    previous_timestamp: str = "",
    previous_hash: str = "",
) -> str:
    """SHA-256 do payload (canônico) + timestamp anterior + hash anterior."""
    data = f"{_canonical(payload)}|{previous_timestamp or ''}|{previous_hash or ''}"
    return hashlib.sha256(data.encode("utf-8")).hexdigest()
