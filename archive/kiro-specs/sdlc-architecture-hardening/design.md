# Design: Hardening Arquitetural, Interfaces e Documentação (SDLC Agêntico)

> **Status:** draft
> **Criado:** 2026-11-25
> **Atualizado:** 2026-11-25
> **Fase:** F-ÚNICO-2 — Evolução / Hardening Arquitetural

---

## 1. Architecture Overview

O objetivo deste design é evoluir a estrutura atual em `src/` para uma arquitetura em camadas explícitas, com fronteiras claras entre **adaptadores de entrada** (CLI/MCP), **serviços de aplicação** (`src/application/`), **domínio** (`runner`, `graph`, `ingest`, `quality_gates`, `state`) e **infraestrutura** (`persistence/`, `observability`, `contract_validator`), mantendo **100% de compatibilidade** com os 400 testes existentes durante a transição.

```mermaid
flowchart TD
    CLI["src/sdlc_cli/\n(CLI Operacional)"] --> APP["src/application/\n(run_task_service, ingest_service)"]
    MCP["src/sdlc_mcp/\n(7 Tools + security.py)"] --> APP
    MCP --> SEC["src/sdlc_mcp/security.py\n(validate_db_path centralizado)"]
    APP --> DOM["Domínio\n(runner, graph, ingest, quality_gates, state)"]
    DOM --> PERS["src/persistence/\n(db, tasks, events, integrity)"]
    DOM --> OBS["src/observability.py\n(correlation_id + JSON logs)"]
    DOM --> VAL["src/contract_validator.py\n(jsonschema obrigatório)"]
```

---

## 2. Arquitetura e Organização de Módulos (Achados #1, #2, #3, #4)

### 2.1 Consolidação `sdlc_cli/` raiz vs `src/sdlc_cli/` (#1)
**Estado atual:** `sdlc_cli/__init__.py` e `sdlc_cli/__main__.py` na raiz atuam como shim mínimo que delega para `src.sdlc_cli.__main__.main`.
**Design alvo:**
1. Manter `src/sdlc_cli/` como única fonte de implementação.
2. Definir `pyproject.toml` com `[project]` e `[tool.setuptools.packages.find]` (`where = ["src"]`) para instalação editável (`pip install -e .`), **ou** manter o shim raiz `sdlc_cli/` explicitamente documentado como entrypoint de conveniência com teste dedicado garantindo paridade.
3. Documentar o modo canônico de execução em `docs/50-manual-operacional-cli.md` (`python3 -m sdlc_cli` da raiz ou via pacote instalado).

### 2.2 Padronização de Imports em `src/` (#2)
**Estado atual:** Mapeamento completo via `rg "from src\."` identificou **16 arquivos em `src/`** e **2 shims externos**:
- **Dentro de `src/` (migrar para relativos):** `src/ingest.py`; `src/sdlc_cli/` (`approve_task.py`, `audit_task.py`, `ingest_plan.py`, `metrics.py`, `run_task.py`); `src/sdlc_mcp/` (`__main__.py`, `server.py`, `tools/__init__.py`, `tools/audit.py`, `tools/ingest.py`, `tools/list_tasks.py`, `tools/metrics.py`, `tools/replay.py`, `tools/run_task.py`, `tools/status.py`).
- **Shims fora de `src/` (preservar):** `sdlc_cli/__main__.py` (sujeito à decisão T0) e **`tools/contract_validator.py`** (entrypoint CLI invocado via subprocess pelos testes — não remover nem quebrar compatibilidade).

**Design alvo:**
- Migrar os 16 arquivos dentro de `src/` para **imports relativos** (ex.: `from .tools.audit import handle_audit_task`, `from ..runner import run_task`).
- Atualizar `[[tool.mypy.overrides]]` em `pyproject.toml` para garantir que os módulos continuem cobertos independente da forma de resolução.
- Executar em lote por subpacote (`src/sdlc_mcp/`, `src/sdlc_cli/`, `src/ingest.py`) validando `mypy src` e `pytest` a cada passo.

### 2.3 `src/graph.py` como Máquina de Estados Python Pura (#3)
**Design alvo:**
- Não reescrever o fluxo para LangGraph (permanece dormente sob CR-009-C / DEC-018).
- Registrar explicitamente em `docs/README.md` e em docstring de módulo de `src/graph.py` que a baseline técnica vigente é uma máquina de estados sequencial Python pura, isolada atrás de `run_graph(...)`.

### 2.4 Decomposição Modular de `src/persistence.py` (#4)
**Design alvo:** Converter `src/persistence.py` em pacote `src/persistence/` preservando **100% da API pública** via fachada em `src/persistence/__init__.py`:
- **Símbolos públicos a reexportar:** `PersistenceIntegrityError`, `TaskIdempotencyConflict`, `ChainVerificationResult`, `InsertResult`, `InsertTaskResult`, `PersistenceDB`, `compute_hash`, `dedupe_events_by_key`, `restore_backup`, `create_persistence_db`, `create_db`, `create_test_db`.
- **Invariantes críticos a preservar:** pragmas WAL + `busy_timeout=5000` + `foreign_keys=ON`, dedupe atômico (DEC-033), hash chain, `backup_to`/`restore_backup`.

```text
src/persistence/
├── __init__.py     # Fachada: reexporta toda a API pública listada acima
├── db.py           # Conexão SQLite, pragmas (WAL, busy_timeout=5000, FK ON), schema
├── tasks.py        # CRUD de tasks, dedupe atômico (DEC-033), filtros
├── events.py       # Event log append-only, decisões
└── integrity.py    # compute_hash, ChainVerificationResult, backup_to, restore_backup
```

- Atualizar `[tool.ruff.lint.per-file-ignores]` em `pyproject.toml` para `"src/persistence/*.py" = ["S608"]` (apenas nos submódulos com whitelist explícita de colunas) e `[[tool.mypy.overrides]]` incluindo `src.persistence.*`.

---

## 3. Dependências e Acoplamento (Achados #5, #6, #7)

### 3.1 Camada de Aplicação `src/application/` (#5)
**Design alvo:** Introduzir serviços finos de orquestração consumidos tanto por `src/sdlc_cli/` quanto por `src/sdlc_mcp/tools/`:
- `src/application/run_task_service.py`: encapsula preparação de `TaskSpec`, chamada a `runner.run_task` e formatação de resultado agnóstico de transporte.
- `src/application/ingest_service.py`: encapsula validação e execução de `ingest_plan`.
- Benefício: CLI e MCP aplicam apenas validação de transporte/segurança e serialização (exit codes na CLI; JSON-RPC `isError` no MCP).

### 3.2 Dependência `jsonschema` Declarada em `pyproject.toml` (#6)
**Design alvo:**
- Adicionar seção `[project]` e `[project.optional-dependencies]` (ou `dependencies = ["jsonschema>=4.20"]`) em `pyproject.toml`.
- Em `tools/validate_contract.py` e `make audit`, garantir falha explícita (exit code não-zero, sem falso positivo) se `jsonschema` estiver ausente.

### 3.3 Tratamento de Exceções em `_validate_summary` (`src/runner.py`) (#7)
**Estado atual:** `src/runner.py` captura `except Exception` ao importar e executar `contract_validator.validate`.
**Design alvo:**
```python
def _validate_summary(summary: dict[str, Any]) -> list[str]:
    try:
        from .contract_validator import validate as validate_contract
    except ImportError as exc:
        logger.warning("contract_validator indisponivel: %s", exc)
        return [f"validator unavailable: {exc}"]
    try:
        return list(validate_contract(summary))
    except Exception as exc:
        logger.exception("erro inesperado na validacao de contrato")
        return [f"validator error: {exc}"]
```
Dessa forma, erros reais de runtime/schema são logados com stack trace em vez de silenciados.

---

## 4. Interfaces CLI, MCP e Segurança (Achados #8, #9, #10)

### 4.1 Centralização de Segurança MCP (`src/sdlc_mcp/security.py`) (#10)
**Estado atual:** `_validate_db_path` existe apenas em `src/sdlc_mcp/tools/run_task.py`.
**Design alvo:**
- Extrair `validate_db_path(db_path: Any) -> str | None` para `src/sdlc_mcp/security.py` (bloqueio de `..`, obrigatoriedade de extensão `.db`, normalização de path).
- Aplicar `validate_db_path` em **todas as 7 tools MCP**:
  1. `sdlc_get_task_status` (`src/sdlc_mcp/tools/status.py`)
  2. `sdlc_list_tasks` (`src/sdlc_mcp/tools/list_tasks.py`)
  3. `sdlc_audit_task` (`src/sdlc_mcp/tools/audit.py`)
  4. `sdlc_get_metrics` (`src/sdlc_mcp/tools/metrics.py`)
  5. `sdlc_ingest_plan` (`src/sdlc_mcp/tools/ingest.py`)
  6. `sdlc_run_task` (`src/sdlc_mcp/tools/run_task.py`)
  7. `sdlc_replay_task` (`src/sdlc_mcp/tools/replay.py`)
- Criar testes unitários dedicados em `tests/test_mcp_security.py` cobrindo todas as 7 tools.

### 4.2 Versionamento de Payloads MCP (#9)
**Design alvo:**
- Padronizar o campo `"schema_version": "1.0"` no objeto JSON raiz serializado em `content[0].text` pelas 7 tools MCP.
- **Local canônico único de documentação:** `docs/50-manual-operacional-cli.md` (seção MCP), indexado em `docs/README.md`, evitando duplicação em múltiplos arquivos.

### 4.3 Limpeza e Consistência da CLI (#8)
**Design alvo:**
- Extrair parsing compartilhado (`--db`, `--json`, leitura de spec) para `src/sdlc_cli/_common.py`.
- Documentar explicitamente o comportamento compat (invocação sem subcomando delegando para `audit-task`) com **aviso de depreciação planejada** no `--help` e em `docs/50-manual-operacional-cli.md`.
- Casos de borda obrigatórios em testes de precedência: `--flag` CLI sobrescreve `spec-file`; `spec-file` sobrescreve default; modo compat sem subcomando vs subcomando explícito; `--db` ausente/inválido.

---

## 5. Integrações, Observabilidade e Thresholds (Achados #11, #12, #13, #14)

### 5.1 Alinhamento de Thresholds (`src/quality_gates.py` vs `pyproject.toml`) (#14)
**Design alvo:**
- Ler `fail_under` dinamicamente de `pyproject.toml` via `tomllib` (com fallback documentado caso `pyproject.toml` não exista no contexto de execução), **ou** formalizar em `src/quality_gates.py` a distinção entre `RUNTIME_MIN_COVERAGE` (regra de negócio por tarefa) e `BUILD_FAIL_UNDER` (gate do repo em `pyproject.toml`).
- **Nota de governança:** Alterar o threshold padrão de `50.0` para `80.0` em `src/quality_gates.py` requer **DEC Classe C** e revisão dos testes que exercitam valores intermediários.

### 5.2 Propagação Consistente de `correlation_id` (#13)
**Design alvo:**
- Adicionar helper `correlation_scope(correlation_id: str | None = None)` em `src/observability.py` (context manager usando `contextvars`, restaurando token ao sair do escopo).
- Envolver o dispatch da CLI (`src/sdlc_cli/__main__.py`), chamadas `tools/call` no MCP (`src/sdlc_mcp/server.py`) e `run_task` (`src/runner.py`) com `correlation_scope()`, registrando eventos JSON estruturados `command.start`, `command.end` e `command.error` com campos mínimos: `timestamp`, `level`, `correlation_id`, `event`, `message`.
- Documentar o contrato de observabilidade em `docs/50-manual-operacional-cli.md`.

### 5.3 Runbook SQLite e Critério Binário para `src/stubs/` (#11, #12)
**Design alvo:**
- **#12:** Adicionar seção operacional SQLite em `docs/50-manual-operacional-cli.md` cobrindo modo WAL, `busy_timeout=5000`, permissões `chmod 0600`, procedimento de backup/restore (`backup_to`/`restore_backup`) e verificação de integridade (`ChainVerificationResult`).
- **#11:** Critério verificável: auditar imports de `src.stubs` em `src/`; se não houver consumidores de produção fora de `tests/`, mover para `tests/support/stubs/`; se houver consumidor em `src/`, manter e documentar finalidade em `src/stubs/__init__.py` e `docs/README.md`.

---

## 6. Documentação e Automação de Governança (Achados #15, #16, #17)

### 6.1 Alvos no `Makefile` para Painel Derivado (#17)
**Design alvo:** Adicionar ao `Makefile`:
```makefile
.PHONY: painel-check painel-gen

painel-check: ## Verifica drift entre DECISIONS.md e .agents/schemas/painel-status.json
	$(PYTHON) tools/generate_painel_status.py --check

painel-gen: ## Regenera .agents/schemas/painel-status.json a partir de DECISIONS.md
	$(PYTHON) tools/generate_painel_status.py
```
**Política de integração:** `painel-check` permanece alvo dedicado (e não dentro de `make audit` / `make audit-g2`) para preservar os exit codes contratuais de `audit` (exit 6 quando `pyproject.toml` ausente) e evitar acoplamento de gates de código ao gerador documental; documentado como check obrigatório pré-commit de governança em `AGENTS.md`.

### 6.2 Clareza em `docs/30-*` e Caminhos Externos (#15, #16)
**Design alvo:**
- **#15:** Reforçar o banner no topo de `docs/30-arquitetura-tech-lead-baseline-v0.md` com links diretos para `AGENTS.md`, `docs/README.md` e `src/`.
- **#16:** Mapear referências a `~/.agents/` e `~/.opencode/` em `docs/` e substituir por referências versionadas no repositório (ou marcar explicitamente como contexto histórico não executável).

---

## References

- `#[[file:../../src/persistence.py]]` — Módulo a ser modularizado em `src/persistence/`
- `#[[file:../../src/sdlc_mcp/server.py]]` — Dispatch MCP e ponto de injeção de `correlation_scope`
- `#[[file:../../src/observability.py]]` — Logger JSON, métricas e `correlation_id`
- `#[[file:../../tools/generate_painel_status.py]]` — Gerador determinístico do painel
