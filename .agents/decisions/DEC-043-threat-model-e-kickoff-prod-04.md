---
title: "DEC-043 — Threat Model e Kickoff PROD-04 (sdlc_run_task e sdlc_replay_task)"
date: "2026-11-24"
project: "sdlc-agentico"
source: "Mantenedor Lucinei (Classe C, aprovacao de threat model e kickoff PROD-04)"
status: "vigente"
classe: "C"
decided_by: "Lucinei (Mantenedor)"
human_interaction_ref: "sessao OpenCode/AGY 2026-11-24 — aprovacao explicita '/plan aprovado' do implementation_plan.md"
---

## DEC-043 — Threat Model e Kickoff PROD-04 (`sdlc_run_task` e `sdlc_replay_task`)

- **Data:** 2026-11-24
- **Classe:** C
- **Decidido por:** Lucinei (Mantenedor)
- **Referência:** aprovação explícita do Mantenedor (`/plan aprovado`) em 2026-11-24 sobre o `implementation_plan.md` com Threat Model STRIDE para PROD-04.
- **Status:** vigente (Classe C)

### a) Contexto

- As fases PROD-01a (DEC-040), PROD-02, PROD-05 (DEC-041) e PROD-03 (DEC-042) foram concluídas tecnicamente (`b5b1a1e`, 375 testes, 88.65% cobertura, `make audit-g2` exit 0).
- Para tornar o sistema operacional ponta a ponta via MCP, restava aprovar o Threat Model da fase PROD-04 (`sdlc_run_task`), bloqueado por DEC-040 §b.3.

### b) Decisão

1. **Threat Model Aprovado (`.kiro/specs/sdlc-mcp-write/threat-model.md`):**
   Fica aprovado o modelo de ameaças STRIDE e autorizado o kickoff de **PROD-04** sob os controles fail-closed abaixo:
   - `sdlc_run_task` restrita exclusivamente a `executor="local"` (`LocalDeterministicExecutor`); `executor="command"` permanece **bloqueado** via MCP.
   - `approve-task` permanece **exclusivamente CLI-only** (nunca exposta via MCP).
   - `db_path` obrigatório, com extensão `.db` e rejeição de path traversal (`..`).
   - Payload HITL canônico (DEC-039) obrigatório quando `task_status == "blocked"` (Classe C).
2. **Paridade Read-Only (`sdlc_replay_task`):**
   Autorizada a inclusão da tool `sdlc_replay_task` (read-only) para completar a paridade de observabilidade com a CLI.
3. **Sincronização Documental:**
   Autorizada atualização da skill `.agents/skills/sdlc-operator/SKILL.md` e do manual `docs/50-manual-operacional-cli.md` para cobrir todas as 7 ferramentas MCP.

### c) Evidência

- **Threat Model & Spec:** `.kiro/specs/sdlc-mcp-write/{requirements.md, threat-model.md, design.md, tasks.md}`
- **Baseline de partida:** Commit `b5b1a1e`, 375 testes passando, 88.65% de cobertura (`fail_under=80`), `make audit-g2` exit 0.

### d) Consequências

- O servidor MCP passa a expor 7 ferramentas cobrindo ingestão, execução local segura, consulta, listagem, auditoria, replay e métricas.
- O índice `.agents/DECISIONS.md` é atualizado para cobrir a faixa DEC-001…DEC-043.
