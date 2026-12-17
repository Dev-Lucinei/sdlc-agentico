# Tasks: Hardening Arquitetural, Interfaces e Documentação (SDLC Agêntico)

> **Status:** draft
> **Criado:** 2026-11-25
> **Atualizado:** 2026-11-25
> **Baseline:** 400 testes, 88.61% cobertura (`make audit-g2` exit 0), commit `8322ea3`
> **Fase:** F-ÚNICO-2 — Evolução / Hardening Arquitetural

---

## Progresso

| Métrica | Valor |
|---------|-------|
| Total de tarefas | 14 |
| Concluídas | 0 |
| Em progresso | 0 |
| Pendentes | 14 |
| Esforço total estimado (PERT) | ~5.8d |

---

## Critério de Pronto (DoR)

- Spec revisada e aprovada pelo Mantenedor.
- Para tarefas de Wave 1–3 que alteram contratos públicos, thresholds (`quality_gates.py`) ou estrutura de pacotes (`sdlc_cli/`): DEC Classe C registrada em `.agents/decisions/` antes da execução.
- Suíte baseline verde (`make audit-g2` exit 0).

---

## Wave 0: Governança e Decisões Prévias

> [!IMPORTANT]
> **BLOQUEIO HARD (T0):** Registrar DEC Classe C para mudanças estruturais (política de `sdlc_cli/` raiz, alinhamento de threshold em `quality_gates.py`, versionamento de payload MCP).

### Task 0 (T0): Decisão Classe C e Checklist de Gates Binários
**RF/US:** NFR-03 / Governança
**Domínio:** Governance
**PERT:** O=0.1d P=0.2d M=0.4d **E≈0.22d**

**Checklist T0 (decisões binárias obrigatórias antes de Wave 1):**
- [ ] **Decisão A (`sdlc_cli/` raiz):** (1) Manter `sdlc_cli/` como shim explícito documentado/testado OU (2) Remover `sdlc_cli/` raiz e exigir `pip install -e .` via `pyproject.toml`.
- [ ] **Decisão B (`src/quality_gates.py`):** (1) Ler `fail_under` do `pyproject.toml` via `tomllib` (atualizando `tests/test_quality_gates.py` e dependentes) OU (2) Manter `MIN_COVERAGE_PERCENT = 50.0` renomeado/documentado como `RUNTIME_MIN_COVERAGE` distinto de `BUILD_FAIL_UNDER`.
- [ ] **Decisão C (`schema_version` MCP):** Confirmar inclusão de `"schema_version": "1.0"` no JSON raiz em `content[0].text` das 7 tools MCP e revisar impacto em `tests/test_mcp_contract.py` / `tests/test_mcp_write.py`.

**Implementation:**
- Registrar `.agents/decisions/DEC-04X-hardening-arquitetural.md` com as 3 decisões fechadas e atualizar `.agents/DECISIONS.md`.
- Regenerar painel: `python3 tools/generate_painel_status.py`.

**Test:** `python3 tools/generate_painel_status.py --check && make audit-g2`

---

## Wave 1: Alta Prioridade (Empacotamento, Segurança e Thresholds)

### Task 1 (T1): Consolidar entrypoint `sdlc_cli/` e dependência `jsonschema` (#1, #6)
**RF/US:** RF-001, RF-006 / US-01
**Domínio:** Packaging / Dependencies
**PERT:** O=0.2d P=0.4d M=0.7d **E≈0.42d**

**Implementation:**
- Adicionar seção `[project]` em `pyproject.toml` declarando `jsonschema>=4.20` e configuração de pacotes conforme Decisão A de T0.
- Executar política escolhida para `sdlc_cli/` raiz (manter shim testado ou remover após `pip install -e .`).
- Garantir falha explícita quando `jsonschema` ausente: exit `1` + `"jsonschema não instalado: impossível validar"` em `tools/validate_contract.py`; exit `6` fail-closed em `make audit`.

**Test:** `python3 -m sdlc_cli --help && python3 -m src.sdlc_cli --help && make audit-g2`

---

### Task 2 (T2): Padronizar imports internos em `src/` (#2)
**RF/US:** RF-002 / US-01
**Domínio:** Architecture
**PERT:** O=0.3d P=0.5d M=0.9d **E≈0.53d**

**Implementation:**
- Migrar os **16 arquivos** inventariados em `src/` (`src/ingest.py`, `src/sdlc_cli/{approve_task,audit_task,ingest_plan,metrics,run_task}.py`, `src/sdlc_mcp/{__main__,server}.py`, `src/sdlc_mcp/tools/{__init__,audit,ingest,list_tasks,metrics,replay,run_task,status}.py`) de `from src.*` para imports relativos.
- **Preservar shims externos:** não remover `tools/contract_validator.py` (usado via subprocess pelos testes) nem quebrar `sdlc_cli/__main__.py` (conforme Decisão A de T0).
- Ajustar `[[tool.mypy.overrides]]` em `pyproject.toml` se necessário.

**Test:** `rg "from src\." src/ | wc -l` (esperado `0`) `&& make lint && make typecheck && pytest`

---

### Task 3 (T3): Centralizar validação de segurança MCP em `src/sdlc_mcp/security.py` (#10)
**RF/US:** RF-010 / US-03
**Domínio:** Security / MCP
**PERT:** O=0.2d P=0.3d M=0.5d **E≈0.32d**

**Implementation:**
- Criar `src/sdlc_mcp/security.py` com `validate_db_path(db_path: Any) -> str | None`.
- Remover `_validate_db_path` local de `src/sdlc_mcp/tools/run_task.py` e aplicar `security.validate_db_path` nas **7 tools MCP**: `sdlc_get_task_status`, `sdlc_list_tasks`, `sdlc_audit_task`, `sdlc_get_metrics`, `sdlc_ingest_plan`, `sdlc_run_task`, `sdlc_replay_task`.
- Criar `tests/test_mcp_security.py` cobrindo traversal (`..`), extensões inválidas e caminhos vazios em todas as 7 tools.

**Test:** `pytest tests/test_mcp_security.py && make audit-g2`

---

### Task 4 (T4): Alinhar thresholds em `src/quality_gates.py` com `pyproject.toml` (#14)
**RF/US:** RF-014 / US-04
**Domínio:** Quality Gates
**PERT:** O=0.2d P=0.3d M=0.5d **E≈0.32d**

**Implementation:**
- Implementar a Decisão B de T0 (leitura dinâmica de `tool.coverage.report.fail_under` do `pyproject.toml` via `tomllib` com fallback, ou distinção formal documentada).
- Revisar e atualizar `tests/test_quality_gates.py` (e qualquer teste sensível a `MIN_COVERAGE_PERCENT`).

**Test:** `pytest tests/test_quality_gates.py && make audit-g2`

---

## Wave 2: Média Prioridade (Desacoplamento, Interfaces e Automação)

### Task 5 (T5): Criar camada `src/application/` para CLI e MCP (#5)
**RF/US:** RF-005 / US-02
**Domínio:** Architecture
**PERT:** O=0.4d P=0.7d M=1.2d **E≈0.73d**

**Implementation:**
- Criar `src/application/__init__.py`, `src/application/run_task_service.py` e `src/application/ingest_service.py`.
- Migrar `src/sdlc_cli/run_task.py`, `src/sdlc_cli/ingest_plan.py`, `src/sdlc_mcp/tools/run_task.py` e `src/sdlc_mcp/tools/ingest.py` para consumir a camada de aplicação.
- Adicionar testes de contrato em `tests/test_application_services.py`.

**Test:** `pytest tests/test_application_services.py && make audit-g2`

---

### Task 6 (T6): Refatorar `_validate_summary` em `src/runner.py` (#7)
**RF/US:** RF-007 / US-02
**Domínio:** Core / Runner
**PERT:** O=0.1d P=0.2d M=0.3d **E≈0.20d**

**Implementation:**
- Separar `except ImportError` de exceções de validação em `_validate_summary`, registrando `logger.warning` / `logger.exception`.
- Adicionar teste simulando erro interno no validador vs módulo ausente.

**Test:** `pytest -k validate_summary && make audit-g2`

---

### Task 7 (T7): Padronizar helpers CLI e documentar modo compat (#8)
**RF/US:** RF-008 / US-03
**Domínio:** CLI
**PERT:** O=0.3d P=0.4d M=0.7d **E≈0.43d**

**Implementation:**
- Extrair helpers de flags comuns (`--db`, `--json`) para `src/sdlc_cli/_common.py`.
- Documentar modo compat (invocação sem subcomando delegando a `audit-task`) com **aviso explícito de depreciação planejada** no `--help` e em `docs/50-manual-operacional-cli.md`.
- Adicionar testes de precedência em `tests/test_cli_run_task.py` (ou `tests/test_cli.py`) cobrindo: `--flag` CLI > `spec-file` > default; modo compat vs subcomando explícito; `--db` ausente/inválido.

**Test:** `pytest -k cli && make audit-g2`

---

### Task 8 (T8): Versionar payloads de resposta das 7 tools MCP (#9)
**RF/US:** RF-009 / US-03
**Domínio:** MCP / Contracts
**PERT:** O=0.2d P=0.4d M=0.6d **E≈0.40d**

**Implementation:**
- Conforme Decisão C de T0, incluir `"schema_version": "1.0"` no JSON raiz retornado em `content[0].text` pelas 7 tools (`sdlc_get_task_status`, `sdlc_list_tasks`, `sdlc_audit_task`, `sdlc_get_metrics`, `sdlc_ingest_plan`, `sdlc_run_task`, `sdlc_replay_task`).
- Documentar contratos de entrada/saída no local canônico único (`docs/50-manual-operacional-cli.md`).
- Atualizar e validar asserções em `tests/test_mcp_contract.py` e `tests/test_mcp_write.py`.

**Test:** `pytest -k mcp && make audit-g2`

---

### Task 9 (T9): Propagação consistente de `correlation_id` (#13)
**RF/US:** RF-013 / US-04
**Domínio:** Observability
**PERT:** O=0.2d P=0.4d M=0.6d **E≈0.40d**

**Implementation:**
- Criar context manager `correlation_scope()` em `src/observability.py` garantindo campos mínimos (`timestamp`, `level`, `correlation_id`, `event`, `message`) nos logs JSON.
- Aplicar em `src/sdlc_cli/__main__.py`, `src/sdlc_mcp/server.py` (`tools/call`) e `src/runner.py`.
- Documentar contrato de observabilidade em `docs/50-manual-operacional-cli.md` e testar em `tests/test_observability.py`.

**Test:** `pytest tests/test_observability.py && make audit-g2`

---

### Task 10 (T10): Adicionar `painel-check` e `painel-gen` no `Makefile` (#17)
**RF/US:** RF-017 / US-05
**Domínio:** Governance / Tooling
**PERT:** O=0.1d P=0.1d M=0.2d **E≈0.13d**

**Implementation:**
- Adicionar alvos dedicados `painel-check` e `painel-gen` ao `Makefile` (sem alterar exit codes de `audit`/`audit-g2`).
- Documentar `make painel-check` como verificação obrigatória pré-commit de governança em `AGENTS.md` / `docs/README.md`.

**Test:** `make painel-check`

---

## Wave 3: Modularização e Documentação

### Task 11 (T11): Modularizar `src/persistence.py` em pacote `src/persistence/` (#4)
**RF/US:** RF-004 / US-02
**Domínio:** Persistence
**PERT:** O=0.4d P=0.8d M=1.4d **E≈0.83d**

**Implementation:**
- Dividir `src/persistence.py` em `src/persistence/{__init__.py,db.py,tasks.py,events.py,integrity.py}`.
- Reexportar toda a API pública em `src/persistence/__init__.py` (`PersistenceIntegrityError`, `TaskIdempotencyConflict`, `ChainVerificationResult`, `InsertResult`, `InsertTaskResult`, `PersistenceDB`, `compute_hash`, `dedupe_events_by_key`, `restore_backup`, `create_persistence_db`, `create_db`, `create_test_db`).
- Atualizar `pyproject.toml` (`[tool.ruff.lint.per-file-ignores]` para `"src/persistence/*.py" = ["S608"]` e `[[tool.mypy.overrides]]`).
- Validar invariantes críticos via suíte existente (`test_persistence.py`, `test_persistence_hardening.py`, `test_task_idempotency_d4.py`, `test_d2_dedupe_audit_consumer.py`).

**Test:** `pytest tests/test_persistence*.py tests/test_task_idempotency_d4.py && make audit-g2`

---

### Task 12 (T12): Documentar `graph.py` e auditar/reclassificar `src/stubs/` (#3, #11)
**RF/US:** RF-003, RF-011 / US-02, US-04
**Domínio:** Docs / Code Docs
**PERT:** O=0.1d P=0.2d M=0.3d **E≈0.20d**

**Implementation:**
- Atualizar docstring de `src/graph.py` e nota em `docs/README.md` explicitando máquina de estados Python pura (CR-009-C dormente).
- Auditar `rg "stubs" src/ tests/`: se não houver consumidor em `src/` fora de `tests/`, mover `src/stubs/` para `tests/support/stubs/` e atualizar imports; caso contrário, manter e documentar finalidade em `src/stubs/__init__.py` e `docs/README.md`.

**Test:** `make audit-g2`

---

### Task 13 (T13): Consolidar runbook SQLite, banner `docs/30-*` e referências externas (#12, #15, #16)
**RF/US:** RF-012, RF-015, RF-016 / US-04, US-05
**Domínio:** Docs / Operations
**PERT:** O=0.3d P=0.5d M=0.8d **E≈0.52d**

**Implementation:**
- **RF-012:** Adicionar runbook SQLite (WAL, `busy_timeout=5000`, `chmod 0600`, backup/restore, `ChainVerificationResult`) em `docs/50-manual-operacional-cli.md`.
- **RF-015:** Reforçar o banner de `docs/30-arquitetura-tech-lead-baseline-v0.md` com links explícitos para `AGENTS.md`, `docs/README.md` e `src/` (checagem separada via `rg "AGENTS.md|docs/README.md" docs/30-arquitetura-tech-lead-baseline-v0.md`).
- **RF-016:** Inventariar e contextualizar referências a `~/.agents/` e `~/.opencode/` em `docs/`.
- Atualizar `docs/README.md` com as datas/notas de atualização.

**Test:** `rg -n "AGENTS.md|docs/README.md" docs/30-arquitetura-tech-lead-baseline-v0.md && make audit-g2 && make painel-check`

---

## Dependencies & Execution Waves

```mermaid
flowchart TD
    T0["T0 · DEC Classe C + Baseline\n[BLOQUEIO HARD]"]
    T1["T1 · Packaging + jsonschema"]
    T2["T2 · Imports relativos"]
    T3["T3 · MCP security.py"]
    T4["T4 · Thresholds quality_gates"]
    T5["T5 · Camada application/"]
    T6["T6 · runner _validate_summary"]
    T7["T7 · CLI helpers + compat"]
    T8["T8 · MCP schema_version"]
    T9["T9 · correlation_scope"]
    T10["T10 · Makefile painel-check"]
    T11["T11 · Pacote persistence/"]
    T12["T12 · Docs graph.py + stubs"]
    T13["T13 · Runbook SQLite + docs/30"]

    T0 --> T1
    T0 --> T2
    T0 --> T3
    T0 --> T4
    T1 --> T5
    T2 --> T5
    T3 --> T8
    T5 --> T6
    T5 --> T7
    T5 --> T9
    T0 --> T10
    T2 --> T11
    T11 --> T12
    T11 --> T13
```

| Wave | Tasks | Foco | Esforço PERT |
|---|---|---|---|
| **Wave 0** | T0 | Governança (DEC Classe C) | ~0.22d |
| **Wave 1** | T1, T2, T3, T4 | Alta prioridade: packaging, imports, segurança MCP, thresholds | ~1.59d |
| **Wave 2** | T5, T6, T7, T8, T9, T10 | Média prioridade: camada application, contratos, observabilidade, Makefile | ~2.26d |
| **Wave 3** | T11, T12, T13 | Modularização `persistence/` e documentação operacional | ~1.55d |

---

## Definition of Done (DoD)

### Governança
- [ ] DECs Classe C aplicáveis registradas em `.agents/decisions/` e `.agents/DECISIONS.md`
- [ ] `.agents/schemas/painel-status.json` sem drift (`make painel-check` exit 0)
- [ ] `docs/README.md` sincronizado com todas as alterações em `docs/`

### Funcional
- [ ] Todos os 17 achados (`RF-001`..`RF-017`) implementados e verificados
- [ ] Todas as 7 tools MCP aplicam `security.validate_db_path` e retornam `schema_version`
- [ ] Camada `src/application/` media chamadas CLI/MCP ao domínio

### Qualidade
- [ ] `make audit-g2` exit 0 (ruff, mypy, pytest com cobertura ≥ `fail_under` do `pyproject.toml`, SAST `ruff --select S src/`)
- [ ] `make audit` exit 0
