---
title: "DEC-042 — Ingestão em Lote de Tarefas (PROD-03)"
date: "2026-11-24"
project: "sdlc-agentico"
source: "Mantenedor Lucinei (Classe C, autorizacao de kickoff PROD-03)"
status: "vigente"
classe: "C"
decided_by: "Lucinei (Mantenedor)"
human_interaction_ref: "sessao OpenCode/AGY 2026-11-24 — autorizacao explicita 'prossiga com implementação da prod=03'"
---

## DEC-042 — Ingestão em Lote de Tarefas (PROD-03)

- **Data:** 2026-11-24
- **Classe:** C
- **Decidido por:** Lucinei (Mantenedor)
- **Referência:** autorização explícita do Mantenedor em 2026-11-24 (`prossiga com implementação da prod=03`) após conclusão técnica de PROD-02 e PROD-05 (`7bc8c94`).
- **Status:** vigente (Classe C)

### a) Contexto

- As fases PROD-01a (DEC-040), PROD-02 e PROD-05 (DEC-041) foram concluídas tecnicamente, mantendo `make audit-g2` exit 0 (362 testes, 89.02% cobertura).
- A especificação `.kiro/specs/sdlc-mcp-ingest/` define a fase **PROD-03 (Ingestão em Lote)**: schema versionado `sdlc.ingest.plan.v1`, módulo de domínio `src/ingest.py`, subcomando CLI `ingest-plan` e tool MCP `sdlc_ingest_plan`.
- As lacunas registradas em `tasks.md` de PROD-03 ficam resolvidas no escopo desta autorização com os padrões propostos no spec:
  1. Limite máximo de tarefas por plano: **500** (`maxItems: 500`).
  2. Conflito de `task_idempotency_key` (chave já existente com `task_id` divergente ou `title` divergente): classificado explicitamente como `conflict` no relatório (nunca fusão silenciosa, DEC-033).

### b) Decisão

1. **Kickoff Autorizado da Fase PROD-03 (Ingestão em Lote):**
   Fica autorizada a implementação do schema `.agents/schemas/ingest-plan-v1.schema.json`, do módulo de domínio `src/ingest.py`, do subcomando CLI `src/sdlc_cli/ingest_plan.py` e da ferramenta MCP `sdlc_ingest_plan` (`src/sdlc_mcp/tools/ingest.py`).
2. **Escopo Estrito (Insert-Only):**
   - A ingestão apenas insere tarefas na tabela `tasks` (via `PersistenceDB.insert_task()`), com deduplicação atômica DEC-033 e compensação/rollback em caso de erro não-dedupe.
   - **Proibido** executar tarefas durante a ingestão (`run_task` permanece separado).
3. **Escopo Bloqueado Mantido:**
   - **PROD-04** (`sdlc_run_task` via MCP): permanece **bloqueado** até threat model aprovado por decisão Classe C separada (DEC-040 §b(3)).
4. **Governança e Regra de Ouro (DEC-001 / DEC-039):**
   - Execução técnica da ingestão **nunca** promove status operacional nem constitui aceite de valor do PO.

### c) Evidência

- **Especificação formal:** `.kiro/specs/sdlc-mcp-ingest/{requirements.md, design.md, tasks.md}`
- **Baseline de partida:** Commit `7bc8c94`, 362 testes passando, 89.02% de cobertura (`fail_under=80`), `make audit-g2` exit 0.

### d) Consequências

- Operadores e agentes podem carregar lotes de até 500 tarefas de forma idempotente e auditável via CLI ou MCP.
- `tools/list` no servidor MCP passa a expor 5 ferramentas (4 read-only + `sdlc_ingest_plan`).
- O índice `.agents/DECISIONS.md` é atualizado para cobrir a faixa DEC-001…DEC-042.
