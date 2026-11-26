# Requirements: Hardening Arquitetural, Interfaces e Documentação (SDLC Agêntico)

> **Status:** draft
> **Criado:** 2026-11-25
> **Atualizado:** 2026-11-25
> **Baseline:** 400 testes, 88.61% cobertura (`make audit-g2` exit 0), commit `8322ea3`
> **Classe:** B (especificação e planejamento; execução de mudanças estruturais/contratos requer DEC Classe C)
> **Fase:** F-ÚNICO-2 — Evolução / Hardening Arquitetural

---

## 1. Sumário Executivo

- **Produto:** Consolidação arquitetural, desacoplamento de camadas, endurecimento de contratos/segurança e sincronização documental do núcleo `sdlc-agentico` (`src/`).
- **Problema central:** O repositório evoluiu de doc-first para implementação funcional (Fase 1 + `PROD-01a..05`), acumulando acoplamento entre camadas (CLI/MCP chamando domínio diretamente), duplicidade de entrypoint (`sdlc_cli/` na raiz vs `src/sdlc_cli/`), imports absolutos `from src.*`, divergência de thresholds (`src/quality_gates.py` vs `pyproject.toml`), políticas de segurança não centralizadas em MCP e pequenos gaps entre documentação histórica e implementação atual.
- **Usuário-alvo:** Mantenedor do repositório, agentes operadores (via CLI/MCP) e novos contribuidores em onboarding.
- **Escopo:** Remediação dos **17 achados** levantados na auditoria técnica do código e documentação, preservando retrocompatibilidade onde necessário e sem promover status de valor sem DEC Classe C.

---

## 2. Contexto e Referências

| Assunto | Fonte de verdade |
|---|---|
| Regras de governança e estado vigente | `AGENTS.md`, `docs/README.md`, `.agents/DECISIONS.md` |
| Gates e thresholds | `pyproject.toml`, `Makefile` (`audit`, `audit-g2`) |
| Entrypoints CLI | `sdlc_cli/__main__.py` (shim raiz), `src/sdlc_cli/__main__.py` |
| Servidor MCP (7 tools) | `src/sdlc_mcp/server.py`, `src/sdlc_mcp/tools/__init__.py`, `src/sdlc_mcp/tools/run_task.py` |
| Domínio e execução | `src/runner.py`, `src/graph.py`, `src/persistence.py`, `src/ingest.py`, `src/quality_gates.py`, `src/observability.py`, `src/stubs/` |
| Validação e geradores | `src/contract_validator.py`, `tools/validate_contract.py`, `tools/generate_painel_status.py` |
| Documentação técnica e operacional | `docs/30-arquitetura-tech-lead-baseline-v0.md`, `docs/50-manual-operacional-cli.md` |

---

## 3. Classificação MoSCoW

| Achado | Funcionalidade / Correção | Classificação | Justificativa |
|---|---|---|---|
| #1 | Consolidação `sdlc_cli/` raiz vs `src/sdlc_cli/` | **Must-have** | Elimina ambiguidade de entrypoint canônico e risco de import/execução inconsistente. |
| #2 | Padronização de imports internos (`from src.*` → relativos/layout consistente) | **Must-have** | Desacopla o pacote do diretório de execução e prepara empacotamento padrão. |
| #6 | Declaração explícita de `jsonschema` em `pyproject.toml` | **Must-have** | Evita validação degradada silenciosa em ambientes sem a dependência instalada. |
| #10 | Centralização da política de segurança/validação de `db_path` em MCP | **Must-have** | Garante hardening uniforme entre todas as tools MCP (read-only e write). |
| #14 | Alinhamento de thresholds (`quality_gates.py` vs `pyproject.toml`) | **Must-have** | Evita divergência entre regra de negócio em runtime e gates de qualidade. |
| #5 | Camada de serviço/aplicação (`src/application/`) entre CLI/MCP e domínio | **Should-have** | Reduz acoplamento direto de adaptadores ao `runner`/`ingest`. |
| #7 | Tratamento granular de exceções em `_validate_summary` (`src/runner.py`) | **Should-have** | Impede que bugs de schema/validação sejam mascarados por `except Exception` genérico. |
| #8 | Limpeza de parsing CLI, helpers compartilhados e documentação do modo compat | **Should-have** | Reduz duplicação e evita surpresas no dispatch sem subcomando. |
| #9 | Versionamento (`schema_version`) e contrato documentado de respostas MCP | **Should-have** | Estabiliza consumo por agentes e evolução segura das 7 tools. |
| #12 | Runbook operacional SQLite (WAL, `chmod 0600`, backup/restore, locks) | **Should-have** | Previne operação incorreta ou corrupção em cenários de concorrência/backup. |
| #13 | Propagação consistente de `correlation_id` em CLI, MCP e `runner` | **Should-have** | Garante rastreabilidade end-to-end em logs JSON estruturados. |
| #17 | Alvos `make painel-check` e `make painel-gen` no `Makefile` | **Should-have** | Previne drift entre `.agents/DECISIONS.md` e `.agents/schemas/painel-status.json`. |
| #3 | Documentação explícita de `graph.py` como máquina de estados Python pura | **Should-have** | Alinha expectativa documental (LangGraph dormente CR-009-C) ao código real. |
| #4 | Decomposição modular de `src/persistence.py` mantendo fachada pública | **Should-have** | Reduz complexidade de manutenção e facilita testes focados por subdomínio. |
| #16 | Redução/inventário de referências a caminhos externos (`~/.agents/`, `~/.opencode/`) | **Should-have** | Evita dependência de ambiente local não versionado no onboarding/auditoria. |
| #11 | Documentação e reclassificação de `src/stubs/` | **Could-have** | Esclarece papel de stubs (infra/testes) e evita dívida técnica oculta. |
| #15 | Reforço de links de estado atual no banner de `docs/30-*` | **Could-have** | Melhora navegação de novos leitores sem alterar histórico canônico. |

---

## 4. User Stories

### US-01: Empacotamento, Entrypoints e Imports Consistentes (#1, #2, #6)
**Como** contribuidor ou operador executando CLI/MCP e ferramentas de qualidade
**Quero** um entrypoint único, imports consistentes e dependências declaradas no `pyproject.toml`
**Para** executar e empacotar o projeto de forma determinística em qualquer ambiente

**Acceptance Criteria:**
- [ ] Entrypoint canônico de `sdlc_cli` documentado e unificado (shim na raiz explícito/testado ou pacote configurado via `pyproject.toml`).
- [ ] Imports internos em `src/` seguem convenção única (relativos ou top-level consistente com `mypy`/`ruff`).
- [ ] `jsonschema` declarado em `pyproject.toml` e verificado em fluxo de auditoria quando aplicável.

### US-02: Arquitetura em Camadas e Modularização (#3, #4, #5, #7)
**Como** mantenedor evoluindo o núcleo do `sdlc-agentico`
**Quero** separação clara entre adaptadores (CLI/MCP), camada de aplicação e infraestrutura de persistência
**Para** evoluir fluxos e invariantes sem quebrar interfaces nem mascarar falhas internas

**Acceptance Criteria:**
- [ ] Camada `src/application/` media chamadas de CLI e MCP para `run_task` e `ingest_plan`.
- [ ] `src/persistence.py` refatorado em submódulos coesos (`src/persistence/*`) preservando a API pública existente.
- [ ] `_validate_summary` em `src/runner.py` distingue `ImportError`/`ModuleNotFoundError` de erros de validação reais.
- [ ] `src/graph.py` documentado na baseline atual como máquina de estados Python pura (LangGraph dormente).

### US-03: Hardening e Contratos de Interfaces CLI/MCP (#8, #9, #10)
**Como** operador e consumidor agêntico via CLI ou MCP
**Quero** validação de segurança centralizada, contratos de resposta versionados e flags CLI consistentes
**Para** operar com garantias uniformes de segurança e estabilidade de payload

**Acceptance Criteria:**
- [ ] `src/sdlc_mcp/security.py` centraliza validação de `db_path` (bloqueio de `..`, extensão `.db`) aplicada a todas as tools MCP.
- [ ] Payloads MCP incluem `schema_version` e possuem contrato documentado.
- [ ] Modo compat da CLI documentado/explicitado e helpers comuns de parsing extraídos.

### US-04: Observabilidade, Thresholds e Operação SQLite (#11, #12, #13, #14)
**Como** operador responsável por confiabilidade e auditoria
**Quero** thresholds unificados, `correlation_id` propagado de ponta a ponta e runbook operacional
**Para** diagnosticar incidentes e confiar nos portões de qualidade em runtime e build

**Acceptance Criteria:**
- [ ] `src/quality_gates.py` alinhado ao `fail_under` do `pyproject.toml` (ou distinção formal documentada e testada).
- [ ] Entradas CLI, MCP e `runner` garantem inicialização/propagação de `correlation_id` nos logs JSON.
- [ ] Runbook SQLite (WAL, `busy_timeout`, `chmod 0600`, backup/restore, verificação de hash chain) publicado em `docs/50-manual-operacional-cli.md`.
- [ ] Papel de `src/stubs/` documentado (e mapeado para DEC/testes).

### US-05: Sincronização Documental e Prevenção de Drift (#15, #16, #17)
**Como** mantenedor de governança do repositório
**Quero** automação de checagem do painel JSON e documentação livre de referências externas opacas
**Para** manter `AGENTS.md`, `docs/` e `.agents/schemas/painel-status.json` sempre consistentes

**Acceptance Criteria:**
- [ ] `Makefile` expõe alvos `painel-check` e `painel-gen` usando `tools/generate_painel_status.py`.
- [ ] `docs/30-arquitetura-tech-lead-baseline-v0.md` aponta explicitamente para as fontes atuais (`AGENTS.md`, `docs/README.md`, `src/`).
- [ ] Referências a caminhos locais externos (`~/.agents/`, `~/.opencode/`) inventariadas e mitigadas/documentadas no repo.

---

## 5. Requisitos Funcionais (Mapeamento 1:1 dos 17 Achados)

| ID | Achado | Prioridade | Requisito |
|---|---|---|---|
| **RF-001** | #1 | Alta | Definir `src/sdlc_cli` como implementação única; conforme decisão binária de T0, manter shim raiz `sdlc_cli/` documentado e testado OU removê-lo com `pip install -e .` obrigatório em `pyproject.toml`, mantendo `python -m sdlc_cli` e `python -m src.sdlc_cli` funcionais. |
| **RF-002** | #2 | Alta | Padronizar imports dentro de `src/` (16 arquivos em `src/ingest.py`, `src/sdlc_cli/*`, `src/sdlc_mcp/*`) para relativos, preservando os shims externos `sdlc_cli/__main__.py` e `tools/contract_validator.py` (invocado via subprocess por testes), alinhado com `[tool.mypy]` e `[tool.pytest.ini_options]`. |
| **RF-003** | #3 | Média | Documentar em `docs/README.md`/`AGENTS.md`/adendo e docstring de `src/graph.py` que a baseline vigente é máquina de estados Python pura determinística (CR-009-C dormente). |
| **RF-004** | #4 | Média | Dividir `src/persistence.py` em submódulos (`db.py`, `tasks.py`, `events.py`, `integrity.py`) sob `src/persistence/`, preservando 100% da API pública em `__init__.py` (`PersistenceDB`, `PersistenceIntegrityError`, `TaskIdempotencyConflict`, `ChainVerificationResult`, `InsertResult`, `InsertTaskResult`, `compute_hash`, `dedupe_events_by_key`, `restore_backup`, `create_persistence_db`, `create_db`, `create_test_db`). |
| **RF-005** | #5 | Média | Criar camada `src/application/` (`run_task_service.py`, `ingest_service.py`) desacoplando `src/sdlc_cli/` e `src/sdlc_mcp/tools/` de `src/runner.py` e `src/ingest.py`. |
| **RF-006** | #6 | Alta | Declarar `jsonschema>=4.20` explicitamente em `pyproject.toml`; garantir falha explícita (exit code `1` em `tools/validate_contract.py`, exit code `6` fail-closed em `make audit`, mensagem `"jsonschema não instalado: impossível validar"` em `stderr`) quando ausente. |
| **RF-007** | #7 | Média | Refatorar `_validate_summary` em `src/runner.py` para capturar `ImportError`/`ModuleNotFoundError` separadamente de falhas de validação e registrar stack trace via `logger.exception` em erros inesperados. |
| **RF-008** | #8 | Média | Extrair helpers compartilhados de parsing/validação CLI (`--db`, `--json`, spec) para `src/sdlc_cli/_common.py`; documentar o modo compat (sem subcomando delegando a `audit-task`) com **aviso explícito de depreciação planejada** no `--help` e em `docs/50-manual-operacional-cli.md`; cobrir precedência (`--flag` > `spec-file` > default) em testes. |
| **RF-009** | #9 | Média | Conforme decisão de T0, adicionar `"schema_version": "1.0"` no JSON raiz retornado em `content[0].text` pelas **7 tools MCP** (`sdlc_get_task_status`, `sdlc_list_tasks`, `sdlc_audit_task`, `sdlc_get_metrics`, `sdlc_ingest_plan`, `sdlc_run_task`, `sdlc_replay_task`) e documentar contratos no local canônico único (`docs/50-manual-operacional-cli.md`). |
| **RF-010** | #10 | Alta | Extrair `_validate_db_path` para `src/sdlc_mcp/security.py` e aplicá-lo uniformemente às **7 tools MCP** (`status`, `list_tasks`, `audit`, `metrics`, `ingest`, `run_task`, `replay`) antes de abrir o SQLite. |
| **RF-011** | #11 | Baixa | Auditar uso de `src/stubs/` fora de `tests/`: se não houver import em produção (`src/`), mover para `tests/support/stubs/`; se houver uso em runtime/CLI, manter e documentar finalidade em `src/stubs/__init__.py` e `docs/README.md`. |
| **RF-012** | #12 | Média | Consolidar runbook operacional SQLite (WAL, `busy_timeout=5000`, `chmod 0600`, `backup_to`/`restore_backup`, `ChainVerificationResult`) em `docs/50-manual-operacional-cli.md`. |
| **RF-013** | #13 | Média | Garantir criação/propagação de `correlation_id` via `correlation_scope()` (`src/observability.py`) em toda entrada CLI, MCP tool call e `run_task`, emitindo eventos JSON com campos mínimos (`timestamp`, `level`, `correlation_id`, `event`, `message`). |
| **RF-014** | #14 | Alta | Conforme decisão binária de T0, unificar `src/quality_gates.py` lendo `tool.coverage.report.fail_under` do `pyproject.toml` (via `tomllib`) OU formalizar constantes distintas documentadas (`RUNTIME_MIN_COVERAGE` vs `BUILD_FAIL_UNDER`), atualizando testes impactados. |
| **RF-015** | #15 | Baixa | Reforçar o banner de `docs/30-arquitetura-tech-lead-baseline-v0.md` com links explícitos para `AGENTS.md`, `docs/README.md` e `src/`, verificável por inspeção direta. |
| **RF-016** | #16 | Média | Inventariar referências a `~/.agents/` e `~/.opencode/` em `docs/` e substituir/ancorar o conteúdo essencial em artefatos versionados no repositório quando pertinente. |
| **RF-017** | #17 | Média | Adicionar alvos `painel-check` e `painel-gen` no `Makefile` invocando `tools/generate_painel_status.py` (`--check` e geração), definindo sua invocação explícita no fluxo de governança (sem alterar exit codes de `audit`). |

---

## 6. Non-Functional Requirements

| ID | Requisito | Critério / Valor |
|---|---|---|
| **NFR-01** | Não-regressão de testes e cobertura | `make audit-g2` exit 0 após cada Wave; cobertura ≥ `fail_under` lido de `pyproject.toml` (vigente: 80). |
| **NFR-02** | Retrocompatibilidade de API pública | Nenhuma quebra silenciosa em `PersistenceDB`, comandos CLI documentados ou assinaturas das 7 tools MCP sem DEC Classe C. |
| **NFR-03** | Governança Classe C | Mudanças de contrato público, thresholds de qualidade ou movimentação/reclassificação de canônicos exigem DEC Classe C em `.agents/decisions/` antes da execução. |
| **NFR-04** | Integridade documental | Toda criação/atualização em `docs/` atualiza `docs/README.md` no mesmo commit; `.agents/schemas/painel-status.json` regenerado a cada novo DEC. |
| **NFR-05** | Sem segredos ou stdout contaminado em MCP | Servidor MCP stdio nunca escreve logs fora de `stderr` ou formato JSON-RPC 2.0 válido. |

---

## 7. Out of Scope

- Adoção de LangGraph em produção (permanece dormente sob CR-009-C).
- Adição de CI/CD externo (GitHub Actions, etc.) — vedado por DEC-018.
- Autenticação remota ou transporte HTTP para o servidor MCP.
- Promoção automática de status para `approved`/`accepted` sem aceite explícito do PO (Classe C).

---

## 8. Lacunas Conhecidas

- `[LACUNA]` A remoção definitiva do diretório raiz `sdlc_cli/` (versus mantê-lo como shim explícito) impacta invocações `python -m sdlc_cli` sem `PYTHONPATH=src` e requer alinhamento prévio de empacotamento (`pyproject.toml`).
- `[LACUNA]` A alteração do valor `MIN_COVERAGE_PERCENT = 50.0` em `src/quality_gates.py` para `80.0` (ou leitura dinâmica do `pyproject.toml`) pode afetar testes unitários existentes de `quality_gates` que exercitam valores entre 50 e 80 — verificar suíte antes de alterar.

---

## References

- `#[[file:../../AGENTS.md]]` — Regras duras e estado operacional vigente
- `#[[file:../../pyproject.toml]]` — Configuração de ruff, mypy, pytest e coverage
- `#[[file:../../Makefile]]` — Alvos `lint`, `typecheck`, `test`, `audit`, `audit-g2`
- `#[[file:../../src/sdlc_mcp/tools/run_task.py]]` — Implementação atual de `_validate_db_path`
- `#[[file:../../src/quality_gates.py]]` — Thresholds absolutos em runtime
