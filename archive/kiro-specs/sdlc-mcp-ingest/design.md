# Design: Ingestão em Lote de Tarefas (PROD-03)

> **Status:** draft
> **Criado:** 2026-11-24
> **Atualizado:** 2026-11-24
> **Fase:** PROD-03 — Ingestão em Lote

---

## 1. Architecture Overview

```
Arquivo de plano (.json / .md)
         │
         ▼
┌─────────────────────────────────┐
│  src/sdlc_cli/ingest_plan.py    │  ← NOVO (CLI subcomando)
│  main() → IngestPlanResult      │
│  • Valida schema v1              │
│  • Transação atômica            │
│  • Relatório por task            │
└──────────────┬──────────────────┘
               │ Delega para
               ▼
┌─────────────────────────────────┐
│  src/ingest.py                  │  ← NOVO (módulo de domínio)
│  IngestResult(TypedDict)        │
│  ingest_plan(tasks, db) →       │
│    IngestPlanResult             │
└──────────────┬──────────────────┘
               │ Usa
               ▼
┌─────────────────────────────────┐
│  src/persistence.py             │  ← EXISTENTE
│  PersistenceDB.insert_task()    │
│  (idempotency_key DEC-033)      │
└─────────────────────────────────┘

MCP Tool:
┌─────────────────────────────────┐
│  src/sdlc_mcp/tools/ingest.py  │  ← NOVO
│  handle_ingest_plan()           │
│  → chama ingest_plan() do core  │
└─────────────────────────────────┘
```

**Separação de camadas:**
- `src/ingest.py` — lógica de domínio (reutilizável por CLI e MCP)
- `src/sdlc_cli/ingest_plan.py` — CLI adapter (argparse + emit)
- `src/sdlc_mcp/tools/ingest.py` — MCP thin adapter

---

## 2. Schema `sdlc.ingest.plan.v1`

Arquivo: `.agents/schemas/ingest-plan-v1.schema.json`

```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "$id": "sdlc.ingest.plan.v1",
  "type": "object",
  "required": ["schema_version", "tasks"],
  "properties": {
    "schema_version": { "type": "string", "const": "1" },
    "plan_id": { "type": "string" },
    "description": { "type": "string" },
    "tasks": {
      "type": "array",
      "minItems": 1,
      "maxItems": 500,
      "items": {
        "type": "object",
        "required": ["title"],
        "properties": {
          "title": { "type": "string", "minLength": 1 },
          "description": { "type": "string" },
          "autonomy_class": { "type": "string", "enum": ["A", "B", "C"], "default": "A" },
          "task_idempotency_key": { "type": "string" },
          "domain": { "type": "string" },
          "task_id": { "type": "string" }
        }
      }
    }
  }
}
```

**Formato Markdown suportado (via `src/task_spec.py` existente):**

```markdown
+++
schema_version = "1"
plan_id = "sprint-2026-w48"

[[tasks]]
title = "Revisar docs/30"
autonomy_class = "B"
task_idempotency_key = "sprint-2026-w48:task-01"

[[tasks]]
title = "Executar suíte de testes"
autonomy_class = "A"
task_idempotency_key = "sprint-2026-w48:task-02"
+++
```

---

## 3. Módulo de Domínio `src/ingest.py`

```python
# Tipos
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
    tasks: list[IngestTaskResult]

# Função principal
def ingest_plan(
    tasks: list[dict[str, Any]],
    db_path: str | None = None,
) -> IngestPlanResult:
    """Ingere lista de tasks em transação atômica.
    
    - Usa PersistenceDB.insert_task() com idempotency_key
    - Captura TaskIdempotencyConflict → status="conflict"
    - ON CONFLICT DO NOTHING (deduplicated=True) → status="deduplicated"
    - Exceção inesperada → status="error"; rollback da transação
    - Retorna IngestPlanResult com contadores e detalhes por task
    """
```

---

## 4. CLI `src/sdlc_cli/ingest_plan.py`

```bash
python3 -m src.sdlc_cli ingest-plan \
  --plan-file /caminho/para/plano.json \
  [--db /caminho/sdlc.db] \
  [--json]
```

**Exit codes:**
| Code | Significado |
|------|-------------|
| 0 | Todas as tasks processadas (incluindo deduplicadas) |
| 1 | Uma ou mais tasks com `error` |
| 10 | Argumento inválido ou schema inválido |

---

## 5. Tool MCP `sdlc_ingest_plan`

```json
{
  "name": "sdlc_ingest_plan",
  "description": "Ingere um plano de tarefas atomicamente no SDLC. Aceita array de tasks inline.",
  "inputSchema": {
    "type": "object",
    "required": ["tasks"],
    "properties": {
      "tasks": {
        "type": "array",
        "description": "Array de tasks a ingerir",
        "items": {
          "type": "object",
          "required": ["title"],
          "properties": {
            "title": { "type": "string" },
            "autonomy_class": { "type": "string", "enum": ["A", "B", "C"] },
            "task_idempotency_key": { "type": "string" },
            "description": { "type": "string" },
            "domain": { "type": "string" }
          }
        }
      },
      "db": { "type": "string", "description": "Caminho do banco SQLite" }
    }
  }
}
```

**Handler:** `src/sdlc_mcp/tools/ingest.py::handle_ingest_plan(arguments, db_path)` → chama `ingest_plan()` de `src/ingest.py`.

---

## 6. Padrão de Deduplicação (DEC-033)

```python
# Dentro de ingest_plan():
try:
    result = db.insert_task(
        title=task["title"],
        autonomy_class=task.get("autonomy_class", "A"),
        idempotency_key=task.get("task_idempotency_key"),
        # ...
    )
    if result.deduplicated:
        status = "deduplicated"
    else:
        status = "inserted"
except TaskIdempotencyConflict:
    status = "conflict"  # mesma key, título diferente
except Exception as exc:
    status = "error"
    # rollback da transação inteira (via context manager)
```

---

## References

- `#[[file:../../src/task_spec.py]]` — Parser TOML/JSON (reutilizar para .md)
- `#[[file:../../src/persistence.py]]` — `insert_task()`, `TaskIdempotencyConflict`
- `#[[file:../../src/sdlc_mcp/tools/__init__.py]]` — Padrão de registro de tool
- `#[[file:../../.agents/decisions/DEC-033-dedupe-atomico-idempotency-key.md]]` — Política de dedupe
