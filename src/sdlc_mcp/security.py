"""Políticas de segurança centralizadas para ferramentas MCP (DEC-043 / DEC-045)."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Sequence


def validate_db_path(
    db_path: Any,
    *,
    allowed_bases: Sequence[str | Path] | None = None,
) -> str | None:
    """Valida db_path conforme Threat Model DEC-043/DEC-045.

    Regras: informado, sem '..', sufixo .db, sem symlink no caminho, resolve
    normalizado; quando `allowed_bases` é fornecido, o caminho resolvido deve
    estar sob uma das bases permitidas.

    Retorna None se válido, ou mensagem de erro descritiva caso contrário.
    """
    if not db_path or not isinstance(db_path, str) or not db_path.strip():
        return "Caminho do banco SQLite nao informado"
    p = Path(db_path)
    if ".." in p.parts:
        return "Caminho do banco invalido: traversal ('..') proibido (DEC-043)"
    if p.suffix.lower() != ".db":
        return "Caminho do banco invalido: extensao deve ser '.db' (DEC-043)"

    # Rejeita symlink no caminho alvo (mitiga escape por symlink; NT-006/red-team).
    try:
        if p.is_symlink():
            return "Caminho do banco invalido: symlink proibido (DEC-043)"
    except OSError:
        return "Caminho do banco invalido: nao foi possivel validar caminho (DEC-043)"

    resolved = p.resolve(strict=False)
    if resolved.suffix.lower() != ".db":
        return "Caminho do banco invalido: extensao deve ser '.db' (DEC-043)"

    if allowed_bases is not None:
        resolved_str = str(resolved)
        ok = False
        for base in allowed_bases:
            base_resolved = Path(base).resolve(strict=False)
            base_str = str(base_resolved)
            if resolved_str == base_str or resolved_str.startswith(base_str.rstrip("/") + "/"):
                ok = True
                break
        if not ok:
            return "Caminho do banco invalido: fora da base permitida (DEC-043)"

    # Sem base-dir allowlist, ainda bloqueia symlink intermediário óbvio:
    # se algum componente existente no caminho é symlink e o resolved diverge
    # de forma que o arquivo final cairia fora do diretório pai resolvido do literal.
    try:
        parent = p.parent
        if parent.exists() and resolved.parent != parent.resolve(strict=False):
            # permite apenas quando o caminho resolvido permanece sob o mesmo pai lógico resolvido
            # e não há componente symlinkado no pai; verificação conservadora
            probe = Path(p.anchor) if p.is_absolute() else Path(".")
            parts = parent.parts[1:] if parent.is_absolute() else parent.parts
            for part in parts:
                probe = probe / part
                if probe.exists() and probe.is_symlink():
                    return "Caminho do banco invalido: symlink proibido (DEC-043)"
    except OSError:
        return "Caminho do banco invalido: nao foi possivel validar caminho (DEC-043)"

    return None
