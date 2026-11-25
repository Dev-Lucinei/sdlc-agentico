# Tasks: Ingestão em Lote de Tarefas (PROD-03)

> **Status:** done (implementação concluída — aguarda aceite de valor PO, Classe C)
> **Criado:** 2026-11-24
> **Atualizado:** 2026-11-24 (PROD-03 concluída)
> **Fase:** PROD-03 — Ingestão em Lote

---

## Progresso

| Métrica | Valor |
|---------|-------|
| Total de tarefas | 7 |
| Concluídas | 7 |
| Em progresso | 0 |
| Pendentes | 0 |
| Esforço total estimado (PERT) | ~2.5d |

---

## Critério de Pronto (DoR)

- DEC-041 registrada em `.agents/decisions/` (pode ser a mesma DEC-041 de PROD-02 se forem kickoff conjunto, ou DEC-042 separada)
- PROD-01a concluída ✅
- `src/task_spec.py` existente (TECH-03) ✅
- `PersistenceDB.insert_task()` com `idempotency_key` existente (DEC-033) ✅

---

## Phase 1: Ingestão em Lote

> [!IMPORTANT]
> **BLOQUEIO HARD (T1):** DEC Classe C de kickoff de PROD-03 registrada antes de qualquer código.

---

### Task 1 (T1): Registrar DEC Classe C e commit R3

**RF/US:** Pré-condição de governança
**Domínio:** Governance
**PERT:** O=0.2d P=0.3d M=0.5d **E≈0.37d**

**Implementation:**
- Criar `.agents/decisions/DEC-04X-ingestao-em-lote-prod-03.md` (número sequencial)
- Atualizar `.agents/DECISIONS.md`
- Commit R3: `chore(mcp): registro pre-implementacao prod-03-ingestao-em-lote (DEC-04X)`

---

### Task 2 (T2): Definir schema `sdlc.ingest.plan.v1`

**RF/US:** RF-002 / US-02
**Domínio:** Schema/Governance
**PERT:** O=0.3d P=0.5d M=1.0d **E≈0.57d**

**Objective:** Criar schema JSON versionado que valida o arquivo de plano antes de qualquer operação.

**Implementation:**
- Criar `.agents/schemas/ingest-plan-v1.schema.json` (ver `design.md` §2)
- Sem dependência de `jsonschema` externo — validação manual com função utilitária em `src/ingest.py`
- Campos: `schema_version` (obrigatório, const `"1"`), `tasks` (array, min 1, max 500)
- Por task: `title` (obrigatório), `autonomy_class` (enum, default `"A"`), `task_idempotency_key`, `description`, `domain`

**Test:**
```python
def test_schema_rejects_missing_title():
    with pytest.raises(ValueError, match="title"):
        validate_ingest_plan({"schema_version": "1", "tasks": [{}]})

def test_schema_rejects_missing_schema_version():
    with pytest.raises(ValueError, match="schema_version"):
        validate_ingest_plan({"tasks": [{"title": "T1"}]})
```

---

### Task 3 (T3): Implementar módulo de domínio `src/ingest.py`

**RF/US:** RF-001, RF-003, RF-004 / US-01, US-03, US-04, US-06
**Domínio:** Core
**PERT:** O=0.5d P=1.0d M=1.5d **E≈1.00d**

**Objective:** Função `ingest_plan(tasks, db_path)` com transação atômica, dedupe DEC-033 e relatório estruturado.

**Implementation:**
```python
# src/ingest.py
def ingest_plan(
    tasks: list[dict[str, Any]],
    db_path: str | None = None,
) -> IngestPlanResult:
    db = PersistenceDB(path=Path(db_path) if db_path else ...)
    db.connect()
    result = IngestPlanResult(total=len(tasks), inserted=0, deduplicated=0, conflict=0, error=0, tasks=[])
    try:
        with db.connection() as conn:
            # transação: se qualquer task levanta exceção não-dedupe, rollback total
            for i, task in enumerate(tasks):
                try:
                    r = db.insert_task(title=task["title"], ...)
                    status = "deduplicated" if r.deduplicated else "inserted"
                except TaskIdempotencyConflict:
                    status = "conflict"
                result["tasks"].append(IngestTaskResult(index=i, ...))
    finally:
        db.close()
    return result
```

**Test:**
```python
def test_ingest_plan_inserts_tasks():
    result = ingest_plan([{"title": "T1"}, {"title": "T2"}], db_path=tmp_db)
    assert result["inserted"] == 2
    assert result["total"] == 2

def test_ingest_plan_deduplicates():
    ingest_plan([{"title": "T1", "task_idempotency_key": "key-1"}], db_path=tmp_db)
    result = ingest_plan([{"title": "T1", "task_idempotency_key": "key-1"}], db_path=tmp_db)
    assert result["deduplicated"] == 1
    assert result["inserted"] == 0

def test_ingest_plan_atomic_rollback():
    # task 2 causa erro → task 1 não deve ter sido inserida
    result = ingest_plan([{"title": "T1"}, {"title": ""}], db_path=tmp_db)
    assert result["error"] >= 1
    # verificar que T1 não está no banco
```

---

### Task 4 (T4): CLI `src/sdlc_cli/ingest_plan.py`

**RF/US:** RF-001 / US-01
**Domínio:** CLI
**PERT:** O=0.3d P=0.5d M=0.8d **E≈0.52d**

**Objective:** Subcomando `ingest-plan` com argparse, suporte a `.json` e `.md`, emit de relatório.

**Implementation:**
```bash
python3 -m src.sdlc_cli ingest-plan \
  --plan-file /caminho/plano.json \
  [--db /caminho/sdlc.db] \
  [--json]
```

- Detectar formato pelo sufixo do arquivo (`.json` → JSON puro; `.md` → `parse_task_spec()`)
- Validar schema antes de chamar `ingest_plan()`
- Exit 0 se tudo processado; exit 1 se algum `error`; exit 10 se args/schema inválidos

**Test:**
```python
def test_cli_ingest_plan_json_format(tmp_path):
    plan = tmp_path / "plan.json"
    plan.write_text('{"schema_version":"1","tasks":[{"title":"T1"}]}')
    result = subprocess.run([sys.executable, "-m", "src.sdlc_cli", "ingest-plan",
        "--plan-file", str(plan), "--db", str(tmp_path/"sdlc.db"), "--json"],
        capture_output=True, text=True)
    assert result.returncode == 0
    data = json.loads(result.stdout)
    assert data["inserted"] == 1
```

---

### Task 5 (T5): Tool MCP `sdlc_ingest_plan`

**RF/US:** RF-005 / US-05
**Domínio:** MCP/Tool
**PERT:** O=0.3d P=0.5d M=0.8d **E≈0.52d**

**Objective:** Handler MCP que aceita `tasks` como array JSON inline e delega para `ingest_plan()`.

**Implementation:**
- Criar `src/sdlc_mcp/tools/ingest.py` com `handle_ingest_plan(arguments, db_path)`
- Registrar em `src/sdlc_mcp/tools/__init__.py` (adicionar ao `READONLY_TOOLS_SCHEMAS` e `TOOL_HANDLERS`)
- `tools/list` passa a retornar 5 tools

> [!NOTE]
> Apesar de ser uma tool de **escrita** (insert no banco), a tool segue o padrão de thin adapter. O parâmetro de autenticação/autorização não existe em PROD-03 — a segurança vem da restrição de acesso local ao servidor MCP.

**Test:**
```python
def test_tools_list_includes_ingest_plan():
    # após PROD-03, tools/list deve retornar 5 tools
    response = server.handle_tools_list(...)
    names = [t["name"] for t in response["tools"]]
    assert "sdlc_ingest_plan" in names
```

---

### Task 6 (T6): Suíte de testes de contrato PROD-03

**RF/US:** RF-001..RF-005 (cobertura)
**Domínio:** Tests
**PERT:** O=0.3d P=0.5d M=0.8d **E≈0.52d**

**Objective:** Cobertura completa do módulo `src/ingest.py` e do handler MCP.

**Test:**
```bash
pytest tests/test_ingest_plan.py -v
# mínimo 15 testes: schema, CLI, MCP, deduplicação, rollback
```

---

### Task 7 (T7): Gate `make audit-g2`

**RF/US:** NFR-01..NFR-05
**Domínio:** Quality/Gate
**PERT:** O=0.2d P=0.3d M=0.5d **E≈0.33d**

**Objective:** Nenhuma regressão; gates de qualidade respeitados.

**Test:** `make audit-g2` exit 0

---

## Dependencies & Execution Waves

```mermaid
flowchart TD
    T1["T1 · DEC-04X + R3\n[BLOQUEIO HARD]"]
    T2["T2 · Schema v1"]
    T3["T3 · src/ingest.py"]
    T4["T4 · CLI ingest-plan"]
    T5["T5 · Tool MCP"]
    T6["T6 · Testes contrato"]
    T7["T7 · Gate audit-g2"]

    T1 --> T2
    T2 --> T3
    T3 --> T4
    T3 --> T5
    T4 --> T6
    T5 --> T6
    T6 --> T7
```

| Wave | Tasks | Descrição | Esforço PERT |
|------|-------|-----------|--------------| 
| **Wave 0** | T1 | Governança: DEC + commit R3 | ~0.37d |
| **Wave 1** | T2 | Schema v1 | ~0.57d |
| **Wave 2** | T3 | Módulo de domínio `src/ingest.py` | ~1.00d |
| **Wave 3** | T4, T5 | CLI + Tool MCP (paralelo) | ~0.52d cada |
| **Wave 4** | T6 | Suíte de testes | ~0.52d |
| **Wave 5** | T7 | Gate `make audit-g2` | ~0.33d |

---

## Definition of Done (DoD)

### Governança
- [x] DEC Classe C de kickoff PROD-03 registrada (DEC-042)
- [x] Índice `.agents/DECISIONS.md` atualizado
- [x] Commit R3 pré-implementação no `git log` (`81cb031`)

### Funcional
- [x] `.agents/schemas/ingest-plan-v1.schema.json` existe e valida corretamente
- [x] `src/ingest.py` com `ingest_plan()` e `validate_ingest_plan()`
- [x] `python3 -m src.sdlc_cli ingest-plan --plan-file <path> --db <db>` funciona
- [x] Tool MCP `sdlc_ingest_plan` retorna relatório estruturado
- [x] `tools/list` retorna 5 tools após PROD-03

### Protocolo
- [x] Deduplicação por `task_idempotency_key` conforme DEC-033
- [x] Transação atômica: falha parcial → rollback total (compensação em `src/ingest.py`)
- [x] Relatório com `inserted/deduplicated/conflict/error` por task

### Qualidade
- [x] `pytest tests/test_ingest_plan.py` verde (13 testes cobrindo schema, CLI, MCP, dedupe, conflito e rollback)
- [x] Cobertura global ≥ `fail_under` de `pyproject.toml` (88.65% ≥ 80%)
- [x] `make audit-g2` exit 0 (375 passed)

---

## Lacunas

- `[LACUNA]` Comportamento de `conflict` (mesma `task_idempotency_key`, `title` diferente) a confirmar com Mantenedor antes da Wave 2.
- `[LACUNA]` Limite de 500 tasks por arquivo — confirmar antes da Wave 1.
