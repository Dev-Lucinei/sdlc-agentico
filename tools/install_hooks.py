"""Utilitário opt-in para instalar hook de pre-commit do git executando `make audit-g2` (TECH-05).

Conforme DEC-018, não há CI externo: a garantia de qualidade é local e fail-closed.
Este script é puramente opt-in, idempotente e reversível.
"""

from __future__ import annotations

import argparse
import os
import stat
import sys
from pathlib import Path

HOOK_CONTENT = """#!/bin/sh
# Hook de pre-commit gerado por tools/install_hooks.py (sdlc-agentico)
# Executa os quality gates locais antes de permitir commit.
# Para ignorar conscientemente em caso de emergência: git commit --no-verify

echo "==> [sdlc-agentico] Executando make audit-g2 local..."
make audit-g2
EXIT_CODE=$?

if [ $EXIT_CODE -ne 0 ]; then
    echo "==> [sdlc-agentico] ERRO: make audit-g2 falhou (exit $EXIT_CODE)." >&2
    echo "==> Corrija as violações antes de commitar ou use --no-verify se autorizado." >&2
    exit $EXIT_CODE
fi

exit 0
"""


def install_hook(*, repo_root: Path, force: bool = False) -> int:
    git_dir = repo_root / ".git"
    if not git_dir.exists():
        print(f"Erro: '{repo_root}' não parece ser a raiz de um repositório git.", file=sys.stderr)
        return 1

    hooks_dir = git_dir / "hooks"
    hooks_dir.mkdir(parents=True, exist_ok=True)
    pre_commit_file = hooks_dir / "pre-commit"

    if pre_commit_file.exists() and not force:
        current_content = pre_commit_file.read_text(encoding="utf-8")
        if "tools/install_hooks.py" in current_content:
            print("[INFO] Hook pre-commit já está instalado e atualizado.")
            return 0
        print(
            "Erro: Já existe um arquivo .git/hooks/pre-commit personalizado. "
            "Use --force para sobrescrever ou gerencie manualmente.",
            file=sys.stderr,
        )
        return 2

    pre_commit_file.write_text(HOOK_CONTENT, encoding="utf-8")
    # Torna executável (+x)
    current_stat = os.stat(pre_commit_file)
    os.chmod(pre_commit_file, current_stat.st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)

    print(f"[OK] Hook instalado com sucesso em {pre_commit_file}")
    print("[INFO] Para desinstalar a qualquer momento: python3 tools/install_hooks.py --uninstall")
    return 0


def uninstall_hook(*, repo_root: Path) -> int:
    pre_commit_file = repo_root / ".git" / "hooks" / "pre-commit"
    if not pre_commit_file.exists():
        print("[INFO] Nenhum hook pre-commit encontrado para desinstalar.")
        return 0

    current_content = pre_commit_file.read_text(encoding="utf-8")
    if "tools/install_hooks.py" not in current_content:
        print(
            "Aviso: O hook existente não foi gerado por este utilitário. "
            "Remova manualmente se desejado.",
            file=sys.stderr,
        )
        return 2

    pre_commit_file.unlink()
    print(f"[OK] Hook removido de {pre_commit_file}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Instala hook local de pre-commit opt-in para executar make audit-g2."
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Sobrescreve hook existente se houver.",
    )
    parser.add_argument(
        "--uninstall",
        action="store_true",
        help="Remove o hook de pre-commit instalado por este script.",
    )
    args = parser.parse_args(argv)

    repo_root = Path(__file__).resolve().parents[1]
    if args.uninstall:
        return uninstall_hook(repo_root=repo_root)
    return install_hook(repo_root=repo_root, force=args.force)


if __name__ == "__main__":
    raise SystemExit(main())
