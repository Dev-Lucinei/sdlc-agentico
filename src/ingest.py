"""Domínio de ingestão em lote de tarefas (PROD-03, DEC-042).

Responsável por:
- Validar planos contra o contrato `sdlc.ingest.plan.v1` (fail-closed)
- Carregar arquivos `.json` ou `.md` (frontmatter TOML/JSON)
- Inserir tarefas atomicamente via `PersistenceDB.insert_task()` com dedupe DEC-033
- Compensar (rollback) inserções do lote em caso de erro inesperado
"""

from __future__ import annotations

import json
import tomllib
from pathlib import Path
from typing import Any, Literal, TypedDict

from src.persistence import PersistenceDB, TaskIdempotencyConflict

MAX_PLAN_TASKS = 500
VALID_AUTONOMY_CLASSES = ("A", "B", "C")


class IngestTaskResult(TypedDict):
    index: int
    title: str
    task_id: str | None
    status: Literal["inserted", "deduplicated", "conflict", "error"]
    detail: str | None


class IngestPlanResult(TypedDict):
    total: int
    inserted: int
    deduplicated: int
    conflict: int
    error: int
    rolled_back: bool
    tasks: list[IngestTaskResult]


def validate_ingest_plan(data: Any) -> list[dict[str, Any]]:
    """Valida envelope do plano `sdlc.ingest.plan.v1` e retorna a lista de tasks.

    Raises:
        ValueError: em qualquer violação de schema (fail-closed).
    """
    if not isinstance(data, dict):
        raise ValueError("Plano deve ser um objeto JSON/TOML")

    schema_version = data.get("schema_version")
    if schema_version != "1":
        raise ValueError("Campo obrigatório 'schema_version' deve ser '1'")

    tasks = data.get("tasks")
    if not isinstance(tasks, list) or len(tasks) == 0:
        raise ValueError("Campo obrigatório 'tasks' deve ser uma lista não vazia")
    if len(tasks) > MAX_PLAN_TASKS:
        raise ValueError(f"Plano excede o limite máximo de {MAX_PLAN_TASKS} tarefas")

    for idx, item in enumerate(tasks):
        _validate_task_item(item, idx)

    return tasks


def _validate_task_item(item: Any, idx: int) -> None:
    if not isinstance(item, dict):
        raise ValueError(f"Task[{idx}] deve ser um objeto")

    title = item.get("title")
    if not isinstance(title, str) or not title.strip():
        raise ValueError(f"Task[{idx}]: campo obrigatório 'title' deve ser string não vazia")

    autonomy = item.get("autonomy_class", "A")
    if autonomy not in VALID_AUTONOMY_CLASSES:
        raise ValueError(
            f"Task[{idx}]: 'autonomy_class' inválido ({autonomy!r}); esperado A, B ou C"
        )

    for opt_str in ("description", "domain"):
        val = item.get(opt_str)
        if val is not None and not isinstance(val, str):
            raise ValueError(f"Task[{idx}]: '{opt_str}' deve ser string")

    for non_empty_str in ("task_idempotency_key", "task_id"):
        val = item.get(non_empty_str)
        if val is not None and (not isinstance(val, str) or not val.strip()):
            raise ValueError(f"Task[{idx}]: '{non_empty_str}' deve ser string não vazia")


def parse_plan_file(plan_path: Path) -> dict[str, Any]:
    """Carrega arquivo `.json` ou `.md` (frontmatter TOML `+++` ou JSON `---json`)."""
    if not plan_path.exists():
        raise FileNotFoundError(f"Arquivo de plano não encontrado: {plan_path}")

    content = plan_path.read_text(encoding="utf-8")
    stripped = content.strip()
    if not stripped:
        raise ValueError("Arquivo de plano vazio")

    suffix = plan_path.suffix.lower()
    if suffix == ".json":
        try:
            loaded = json.loads(stripped)
        except json.JSONDecodeError as exc:
            raise ValueError(f"JSON inválido em {plan_path}: {exc}") from exc
        if not isinstance(loaded, dict):
            raise ValueError("Conteúdo JSON do plano deve ser um objeto")
        return loaded

    if suffix == ".md":
        if stripped.startswith("+++"):
            parts = stripped.split("+++", 2)
            if len(parts) < 3:
                raise ValueError("Frontmatter TOML malformado: delimitador '+++' não fechado")
            loaded = tomllib.loads(parts[1])
            return dict(loaded)
        if stripped.startswith("---json"):
            parts = stripped.split("---json", 1)[1].split("---", 1)
            if len(parts) < 2:
                raise ValueError("Frontmatter JSON malformado: delimitador '---' não fechado")
            loaded = json.loads(parts[0])
            if not isinstance(loaded, dict):
                raise ValueError("Frontmatter JSON do plano deve ser um objeto")
            return loaded
        raise ValueError("Arquivo Markdown deve iniciar com frontmatter '+++' (TOML) ou '---json'")

    raise ValueError(f"Extensão não suportada ({suffix!r}); use .json ou .md")


def ingest_plan(
    tasks: list[dict[str, Any]],
    db_path: str,
) -> IngestPlanResult:
    """Ingere lista de tarefas no SQLite com dedupe DEC-033 e compensação atômica.

    Em caso de erro não-dedupe em qualquer item, todas as tarefas recém-inseridas
    nesta chamada são removidas (rollback compensatório) e `rolled_back=True`.
    """
    if not db_path or not isinstance(db_path, str):
        raise ValueError("Caminho do banco SQLite ('db_path') é obrigatório")
    if not isinstance(tasks, list) or len(tasks) == 0:
        raise ValueError("Lista 'tasks' não pode ser vazia")
    if len(tasks) > MAX_PLAN_TASKS:
        raise ValueError(f"Lista excede o limite máximo de {MAX_PLAN_TASKS} tarefas")

    db = PersistenceDB(path=Path(db_path))
    conn = db.connect()

    inserted_ids: list[str] = []
    results: list[IngestTaskResult] = []
    inserted_count = 0
    deduplicated_count = 0
    conflict_count = 0
    error_count = 0
    rolled_back = False

    try:
        for idx, task in enumerate(tasks):
            raw_title = task.get("title") if isinstance(task, dict) else ""
            title_str = raw_title if isinstance(raw_title, str) else ""
            try:
                _validate_task_item(task, idx)
                autonomy = task.get("autonomy_class", "A")
                idem_key = task.get("task_idempotency_key")
                task_id_arg = task.get("task_id")
                domain = task.get("domain")
                description = task.get("description")

                input_payload: dict[str, Any] = {"autonomy_class": autonomy}
                if description is not None:
                    input_payload["description"] = description

                ins = db.insert_task(
                    task_id=task_id_arg,
                    title=title_str,
                    status="ready",
                    domain=domain,
                    input_data=input_payload,
                    idempotency_key=idem_key,
                )

                if ins.deduplicated:
                    row = conn.execute(
                        "SELECT title FROM tasks WHERE task_id = ?",
                        (ins.task_id,),
                    ).fetchone()
                    existing_title = row["title"] if row is not None else None
                    if existing_title is not None and existing_title != title_str:
                        conflict_count += 1
                        results.append(
                            IngestTaskResult(
                                index=idx,
                                title=title_str,
                                task_id=ins.task_id,
                                status="conflict",
                                detail=(
                                    f"Conflito de idempotência: chave {idem_key!r} "
                                    f"já associada à task {ins.task_id!r} com título diferente"
                                ),
                            )
                        )
                    else:
                        deduplicated_count += 1
                        results.append(
                            IngestTaskResult(
                                index=idx,
                                title=title_str,
                                task_id=ins.task_id,
                                status="deduplicated",
                                detail=None,
                            )
                        )
                else:
                    inserted_ids.append(ins.task_id)
                    inserted_count += 1
                    results.append(
                        IngestTaskResult(
                            index=idx,
                            title=title_str,
                            task_id=ins.task_id,
                            status="inserted",
                            detail=None,
                        )
                    )
            except TaskIdempotencyConflict as exc:
                conflict_count += 1
                results.append(
                    IngestTaskResult(
                        index=idx,
                        title=title_str,
                        task_id=None,
                        status="conflict",
                        detail=str(exc),
                    )
                )
            except Exception as exc:
                error_count += 1
                results.append(
                    IngestTaskResult(
                        index=idx,
                        title=title_str,
                        task_id=None,
                        status="error",
                        detail=str(exc),
                    )
                )
                # Compensação atômica: remove todas as inserções deste lote
                if inserted_ids:
                    placeholders = ",".join("?" for _ in inserted_ids)
                    conn.execute(
                        f"DELETE FROM tasks WHERE task_id IN ({placeholders})",  # noqa: S608
                        inserted_ids,
                    )
                    conn.commit()
                    for prev in results:
                        if prev["status"] == "inserted":
                            prev["status"] = "error"
                            prev["detail"] = "Revertido por erro em outro item do lote"
                    inserted_ids.clear()
                rolled_back = True
                inserted_count = 0
                break
    finally:
        db.close()

    return IngestPlanResult(
        total=len(tasks),
        inserted=inserted_count,
        deduplicated=deduplicated_count,
        conflict=conflict_count,
        error=error_count,
        rolled_back=rolled_back,
        tasks=results,
    )
