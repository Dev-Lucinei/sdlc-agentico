"""Testes de unidade para tools/install_hooks.py (TECH-05)."""

from __future__ import annotations

from pathlib import Path

from tools.install_hooks import install_hook, uninstall_hook


def test_install_and_uninstall_hooks_in_fake_git(tmp_path: Path) -> None:
    git_dir = tmp_path / ".git"
    git_dir.mkdir()

    # 1. Instalação inicial
    code = install_hook(repo_root=tmp_path)
    assert code == 0
    hook_file = git_dir / "hooks" / "pre-commit"
    assert hook_file.exists()
    content = hook_file.read_text(encoding="utf-8")
    assert "make audit-g2" in content

    # 2. Reinstalação idempotente (retorna 0 sem erro)
    code2 = install_hook(repo_root=tmp_path)
    assert code2 == 0

    # 3. Hook customizado sem force -> retorna erro 2
    hook_file.write_text("#!/bin/sh\necho custom", encoding="utf-8")
    code_conflict = install_hook(repo_root=tmp_path, force=False)
    assert code_conflict == 2

    # 4. Com force=True sobrescreve
    code_force = install_hook(repo_root=tmp_path, force=True)
    assert code_force == 0
    assert "tools/install_hooks.py" in hook_file.read_text(encoding="utf-8")

    # 5. Desinstalação
    code_un = uninstall_hook(repo_root=tmp_path)
    assert code_un == 0
    assert not hook_file.exists()


def test_install_hooks_not_a_git_repo(tmp_path: Path) -> None:
    # Sem diretório .git
    code = install_hook(repo_root=tmp_path)
    assert code == 1
