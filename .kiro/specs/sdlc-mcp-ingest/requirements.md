# Requirements: Ingestão em Lote de Tarefas (PROD-03)

> **Status:** draft
> **Criado:** 2026-11-24
> **Atualizado:** 2026-11-24
> **Baseline:** 362 testes, 89.02% cobertura, commit `5f7146d`
> **Classe:** B (revisão; kickoff requer DEC-041 Classe C)
> **Fase:** PROD-03 — Ingestão em Lote

---

## 1. Sumário Executivo

- **Produto:** `ingest-plan` — subcomando CLI + tool MCP para ingestão atômica de um plano de tarefas estruturado.
- **Problema central:** Agentes e operadores que precisam iniciar um plano de múltiplas tarefas devem criá-las manualmente uma a uma via `run-task`. Isso é lento, sem transação e sem deduplicação cross-task.
- **Usuário-alvo:** Agente de IA ou operador humano que tem um plano de tarefas em arquivo estruturado (Markdown/TOML ou JSON) e quer carregá-lo atomicamente no banco.
- **Escopo:** CLI `ingest-plan` + tool MCP `sdlc_ingest_plan` + schema JSON versionado. **Apenas inserção** (`insert_task`); não executa as tarefas (sem `run_task`).

---

## 2. Contexto e Referências

| Assunto | Fonte de verdade |
|---|---|
| Parser de spec existente | `src/task_spec.py` (TECH-03) — suporte TOML/JSON |
| Idempotência por task | `PersistenceDB.insert_task(idempotency_key=...)` (DEC-033) |
| Deduplicação atômica | `ux_tasks_idempotency_key` UNIQUE parcial (DEC-033) |
| Tool MCP existente | `src/sdlc_mcp/tools/__init__.py` — padrão de handler |
| Schema tasks atual | `PersistenceDB.insert_task()` assinatura em `src/persistence.py` |

---

## 3. Classificação MoSCoW

| Funcionalidade | Classificação | Justificativa |
|---|---|---|
| CLI `ingest-plan` com arquivo de entrada (US-01) | **Must-have** | Núcleo da feature; sem isso, não há ingestão. |
| Schema JSON versionado `sdlc.ingest.plan.v1` (US-02) | **Must-have** | Sem schema, não há validação; risco de dados corrompidos. |
| Deduplicação por `task_idempotency_key` (US-03) | **Must-have** | DEC-033 obrigatório; sem dedupe, ingestão repetida cria duplicatas. |
| Relatório `inserted/deduplicated/conflict/error` (US-04) | **Must-have** | Sem relatório, operador/agente não sabe o que aconteceu. |
| Tool MCP `sdlc_ingest_plan` (US-05) | **Should-have** | Permite ingestão via protocolo MCP sem CLI manual. |
| Transação atômica (tudo ou nada) (US-06) | **Must-have** | Sem transação, falha parcial deixa banco inconsistente. |

---

## 4. User Stories

### US-01: Ingestão via CLI
**Como** operador humano ou agente de IA
**Quero** rodar `python3 -m src.sdlc_cli ingest-plan --plan-file <caminho> --db <banco>`
**Para** carregar um plano de múltiplas tarefas atomicamente

**Acceptance Criteria:**
- [ ] Subcomando `ingest-plan` aceita `--plan-file` (obrigatório) e `--db` (opcional)
- [ ] Suporta formatos: JSON puro (`.json`) e Markdown com frontmatter TOML/JSON (`.md`)
- [ ] Relatório final imprime contagem por categoria (`inserted`, `deduplicated`, `conflict`, `error`)
- [ ] Exit 0 se todas as tarefas foram processadas (mesmo que deduplicadas)
- [ ] Exit 1 se qualquer tarefa teve erro não dedupe
- [ ] Exit 10 em erro de argumento

### US-02: Schema versionado `sdlc.ingest.plan.v1`
**Como** operador ou agente
**Quero** um schema documentado para o arquivo de plano
**Para** criar arquivos válidos sem tentativa e erro

**Acceptance Criteria:**
- [ ] Schema em `.agents/schemas/ingest-plan-v1.schema.json` define a estrutura esperada
- [ ] Campo obrigatório: `tasks` (array de objetos)
- [ ] Por task: `title` (obrigatório), `autonomy_class` (enum A/B/C), `task_idempotency_key` (opcional), `description` (opcional), `domain` (opcional)
- [ ] `schema_version: "1"` obrigatório no arquivo de plano JSON

### US-03: Deduplicação por `task_idempotency_key`
**Como** agente que reenvia o mesmo plano
**Quero** que tarefas com a mesma `task_idempotency_key` sejam deduplicadas silenciosamente
**Para** garantir idempotência de ingestão (DEC-033)

**Acceptance Criteria:**
- [ ] Task com `task_idempotency_key` já existente → contada em `deduplicated`, não em `error`
- [ ] Task sem `task_idempotency_key` → inserida sempre (append-only, sem dedupe)
- [ ] `TaskIdempotencyConflict` levantado por `insert_task` → capturado e contado em `conflict`

### US-04: Relatório estruturado
**Como** agente ou operador
**Quero** receber relatório detalhado após a ingestão
**Para** saber exatamente o que ocorreu com cada tarefa

**Acceptance Criteria:**
- [ ] Relatório JSON com campos: `total`, `inserted`, `deduplicated`, `conflict`, `error`, `tasks` (array com status por item)
- [ ] `--json` imprime relatório como JSON em stdout; sem flag imprime texto legível
- [ ] Relatório inclui `task_id` atribuído para cada task inserida/deduplicada

### US-05: Tool MCP `sdlc_ingest_plan`
**Como** agente de IA via MCP
**Quero** chamar `sdlc_ingest_plan` com payload JSON de tarefas inline
**Para** ingerir um plano sem invocar a CLI manualmente

**Acceptance Criteria:**
- [ ] Tool aceita `tasks` (array JSON inline) e `db` (opcional)
- [ ] Retorna mesmo relatório da CLI em `result.content[0].text`
- [ ] Erro de validação → `result.isError: true` com detalhe
- [ ] `sdlc_ingest_plan` aparece em `tools/list` após PROD-03

---

## 5. Requisitos Funcionais

### RF-001 — CLI `ingest-plan` com transação atômica
**Must-have:** US-01, US-06
**Requisito:** `python3 -m src.sdlc_cli ingest-plan --plan-file <path> [--db <path>] [--json]` — processa todas as tarefas do arquivo em uma transação SQLite; em caso de erro não-dedupe, faz rollback da transação inteira.

> [!IMPORTANT]
> Transação "tudo ou nada" apenas para erros de sistema (ex.: violação de constraint não esperada). Deduplicações (`ON CONFLICT DO NOTHING`) são success silenciosas dentro da transação.

### RF-002 — Validação de schema fail-closed
**Must-have:** US-02
**Requisito:** Antes de iniciar a transação, o arquivo é validado contra `sdlc.ingest.plan.v1`; falha de validação → exit 10 sem tocar no banco.

### RF-003 — Deduplicação por `task_idempotency_key` (DEC-033)
**Must-have:** US-03
**Requisito:** Reutiliza `PersistenceDB.insert_task(idempotency_key=...)` que já implementa `ON CONFLICT DO NOTHING` e `TaskIdempotencyConflict`. O relatório classifica cada resultado em `inserted` / `deduplicated` / `conflict` / `error`.

### RF-004 — Relatório detalhado por task
**Must-have:** US-04
**Requisito:** Após processar todas as tarefas, emite relatório com contadores e status por item. `--json` para formato JSON.

### RF-005 — Tool MCP `sdlc_ingest_plan`
**Should-have:** US-05
**Requisito:** Nova tool MCP que aceita `tasks` como array JSON inline, chama o módulo de ingestão internamente e retorna o relatório como payload de texto.

---

## 6. Non-Functional Requirements

| ID | Requisito | Valor |
|----|-----------|-------|
| NFR-01 | Stack | Python 3.12 stdlib (DEC-018); sem dependências externas |
| NFR-02 | Cobertura | ≥ `fail_under` lido de `pyproject.toml` (valor vigente: 80) |
| NFR-03 | Gate | `make audit-g2` exit 0 |
| NFR-04 | Thin adapter MCP | Handler MCP chama função de domínio; sem SQL ad-hoc no pacote MCP |
| NFR-05 | Idempotência | Dois `ingest-plan` com mesmo arquivo produzem mesmo estado final |

---

## 7. Constraints (Governança)

### PROIBIDO
- Executar as tarefas durante a ingestão (apenas `insert_task`, não `run_task`)
- SQL direto no módulo MCP (delegação obrigatória para módulo de domínio)
- Aceitar arquivo sem `schema_version` declarado

### OBRIGATÓRIO
- Registrar DEC-041 antes de iniciar implementação
- Usar `PersistenceDB.insert_task()` com `idempotency_key` para dedupe
- Transação atômica para o lote inteiro

---

## 8. Out of Scope

- Execução das tarefas ingeridas (`run-task` é subcomando separado)
- Atualização de tarefas existentes (ingestão é insert-only)
- Ingestão de eventos (apenas tarefas na tabela `tasks`)
- Formato YAML (sem dependência externa; TOML e JSON suficientes)

---

## 9. Lacunas

- `[LACUNA]` Comportamento quando `task_idempotency_key` está presente mas `title` difere da task existente — definir como `conflict` (não silencioso) antes da implementação.
- `[LACUNA]` Limite máximo de tasks por arquivo (proposta: 500; confirmar com Mantenedor antes da Wave 2).

---

## References

- `#[[file:../../src/task_spec.py]]` — Parser TOML/JSON existente
- `#[[file:../../src/persistence.py]]` — `insert_task()` e `TaskIdempotencyConflict`
- `#[[file:../../.agents/decisions/DEC-033-dedupe-atomico-idempotency-key.md]]` — Política de dedupe
- `#[[file:../../src/sdlc_mcp/tools/__init__.py]]` — Padrão de handler MCP
