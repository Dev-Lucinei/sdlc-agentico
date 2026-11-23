"""Parser minimalista e seguro para arquivos de especificação de tarefa (TECH-03).

Suporta Markdown com frontmatter em TOML (cercado por '+++') ou JSON
(cercado por '---json ... ---') utilizando apenas a biblioteca padrão
(tomllib no Python 3.12, DEC-018), sem dependências externas.
"""

from __future__ import annotations

import json
import tomllib
from typing import Any, TypedDict


class TaskSpec(TypedDict, total=False):
    title: str
    description: str
    autonomy_class: str
    task_id: str
    correlation_id: str
    task_idempotency_key: str
    executor: str
    command: list[str]
    whitelist: list[list[str]]


class TaskSpecParseError(ValueError):
    """Erro de sintaxe ou estrutura no arquivo de especificação."""


def parse_task_spec(content: str) -> TaskSpec:
    text = content.strip()
    if not text:
        raise TaskSpecParseError("arquivo de especificação vazio")

    frontmatter_dict: dict[str, Any] = {}
    body = ""

    if text.startswith("+++"):
        parts = text.split("+++", 2)
        if len(parts) < 3:
            raise TaskSpecParseError("frontmatter TOML malformado: delimitador '+++' não fechado")
        raw_toml = parts[1]
        body = parts[2].strip()
        try:
            frontmatter_dict = tomllib.loads(raw_toml)
        except Exception as exc:
            raise TaskSpecParseError(f"erro ao processar frontmatter TOML: {exc}") from exc
    elif text.startswith("---json"):
        parts = text.split("---json", 1)[1].split("---", 1)
        if len(parts) < 2:
            raise TaskSpecParseError("frontmatter JSON malformado: delimitador '---' não fechado")
        raw_json = parts[0]
        body = parts[1].strip()
        try:
            frontmatter_dict = json.loads(raw_json)
        except Exception as exc:
            raise TaskSpecParseError(f"erro ao processar frontmatter JSON: {exc}") from exc
    else:
        # Sem frontmatter: todo o arquivo é o corpo da descrição
        body = text

    spec: TaskSpec = {}

    # Descrição do corpo se presente, com fallback para campo no frontmatter
    if body:
        spec["description"] = body
    elif "description" in frontmatter_dict:
        spec["description"] = str(frontmatter_dict["description"])

    if "title" in frontmatter_dict:
        spec["title"] = str(frontmatter_dict["title"])
    if "autonomy_class" in frontmatter_dict:
        ac = str(frontmatter_dict["autonomy_class"]).upper()
        if ac not in ("A", "B", "C"):
            raise TaskSpecParseError(f"classe de autonomia inválida: {ac}")
        spec["autonomy_class"] = ac
    if "task_id" in frontmatter_dict:
        spec["task_id"] = str(frontmatter_dict["task_id"])
    if "correlation_id" in frontmatter_dict:
        spec["correlation_id"] = str(frontmatter_dict["correlation_id"])
    if "task_idempotency_key" in frontmatter_dict:
        spec["task_idempotency_key"] = str(frontmatter_dict["task_idempotency_key"])
    if "executor" in frontmatter_dict:
        spec["executor"] = str(frontmatter_dict["executor"])

    if "command" in frontmatter_dict:
        cmd = frontmatter_dict["command"]
        if not isinstance(cmd, list) or not all(isinstance(x, str) for x in cmd):
            raise TaskSpecParseError("'command' deve ser uma lista de strings")
        spec["command"] = cmd

    if "whitelist" in frontmatter_dict:
        wl = frontmatter_dict["whitelist"]
        if not isinstance(wl, list) or not all(
            isinstance(sub, list) and all(isinstance(x, str) for x in sub) for sub in wl
        ):
            raise TaskSpecParseError("'whitelist' deve ser uma lista de listas de strings")
        spec["whitelist"] = wl

    return spec


def load_task_spec_file(path: str) -> TaskSpec:
    try:
        with open(path, encoding="utf-8") as f:
            content = f.read()
    except Exception as exc:
        raise TaskSpecParseError(f"não foi possível ler o arquivo '{path}': {exc}") from exc
    return parse_task_spec(content)
