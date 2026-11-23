"""Testes de unidade para o módulo src/task_spec.py (TECH-03)."""

from __future__ import annotations

import pytest

from src.task_spec import TaskSpecParseError, load_task_spec_file, parse_task_spec


def test_parse_task_spec_toml_success() -> None:
    content = """+++
title = "Tarefa TOML"
autonomy_class = "B"
task_id = "task-123"
task_idempotency_key = "idemp-456"
executor = "command"
command = ["python3", "--version"]
whitelist = [["python3", "--version"], ["pytest", "-q"]]
+++
# Descrição rica da tarefa
Linha 1 da descrição.
Linha 2 de contexto.
"""
    spec = parse_task_spec(content)
    assert spec["title"] == "Tarefa TOML"
    assert spec["autonomy_class"] == "B"
    assert spec["task_id"] == "task-123"
    assert spec["task_idempotency_key"] == "idemp-456"
    assert spec["executor"] == "command"
    assert spec["command"] == ["python3", "--version"]
    assert len(spec["whitelist"]) == 2
    assert "Linha 1 da descrição." in spec["description"]


def test_parse_task_spec_json_success() -> None:
    content = """---json
{
  "title": "Tarefa JSON",
  "autonomy_class": "C",
  "executor": "local"
}
---
Corpo da especificação em markdown.
"""
    spec = parse_task_spec(content)
    assert spec["title"] == "Tarefa JSON"
    assert spec["autonomy_class"] == "C"
    assert spec["executor"] == "local"
    assert "Corpo da especificação em markdown." in spec["description"]


def test_parse_task_spec_plain_markdown_success() -> None:
    content = "Descrição simples sem frontmatter."
    spec = parse_task_spec(content)
    assert spec["description"] == "Descrição simples sem frontmatter."


def test_parse_task_spec_errors() -> None:
    with pytest.raises(TaskSpecParseError, match="arquivo de especificação vazio"):
        parse_task_spec("   ")

    with pytest.raises(TaskSpecParseError, match="delimitador '\\+\\+\\+' não fechado"):
        parse_task_spec("+++\ntitle = 'teste'")

    with pytest.raises(TaskSpecParseError, match="delimitador '---' não fechado"):
        parse_task_spec("---json\n{\"title\": \"teste\"}")

    with pytest.raises(TaskSpecParseError, match="classe de autonomia inválida"):
        parse_task_spec("+++\nautonomy_class = 'X'\n+++\nDesc")

    with pytest.raises(TaskSpecParseError, match="'command' deve ser uma lista de strings"):
        parse_task_spec("+++\ncommand = 'invalid'\n+++\nDesc")

    with pytest.raises(TaskSpecParseError, match="'whitelist' deve ser uma lista de listas"):
        parse_task_spec("+++\nwhitelist = ['invalid']\n+++\nDesc")


def test_load_task_spec_file(tmp_path: pytest.TempPathFactory) -> None:
    p = tmp_path / "spec.md"
    p.write_text("+++\ntitle = 'Arquivo'\n+++\nCorpo", encoding="utf-8")
    spec = load_task_spec_file(str(p))
    assert spec["title"] == "Arquivo"
    assert spec["description"] == "Corpo"

    with pytest.raises(TaskSpecParseError, match="não foi possível ler o arquivo"):
        load_task_spec_file("/caminho/inexistente/spec.md")
