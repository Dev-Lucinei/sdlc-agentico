---
title: "DEC-041 — Skill Agêntica e Hardening MCP (PROD-02 e PROD-05)"
date: "2026-11-24"
project: "sdlc-agentico"
source: "Mantenedor Lucinei (Classe C, autorizacao de kickoff PROD-02 e PROD-05)"
status: "vigente"
classe: "C"
decided_by: "Lucinei (Mantenedor)"
human_interaction_ref: "sessao OpenCode/AGY 2026-11-24 — aprovacao de implementation_plan.md e kickoff de PROD-02 e PROD-05"
---

## DEC-041 — Skill Agêntica e Hardening MCP (PROD-02 e PROD-05)

- **Data:** 2026-11-24
- **Classe:** C
- **Decidido por:** Lucinei (Mantenedor)
- **Referência:** aprovação do `implementation_plan.md` em 2026-11-24 (`prossiga`) após conclusão de PROD-01a (`5f7146d`).
- **Status:** vigente (Classe C)

### a) Contexto

- A fase PROD-01a (Servidor MCP Local Read-Only, DEC-040) foi concluída tecnicamente em `5f7146d` (362 testes verdes, 89.02% cobertura, `make audit-g2` exit 0).
- Os specs para as fases seguintes foram detalhados em `.kiro/specs/sdlc-mcp-skill/`, `.kiro/specs/sdlc-mcp-ingest/`, `.kiro/specs/sdlc-mcp-write/` e `.kiro/specs/sdlc-mcp-hardening/`.
- Conforme recomendado no plano aprovado, as fatias documentais e de configuração de baixo risco (**PROD-02** e **PROD-05**) precedem a implementação de escrita/ingestão (**PROD-03**) e o bloqueado **PROD-04** (`sdlc_run_task`, dependente de threat model).

### b) Decisão

1. **Kickoff Autorizado das Fases PROD-02 (Skill Agêntica) e PROD-05 (Hardening):**
   Fica autorizada a criação da skill `.agents/skills/sdlc-operator/SKILL.md` (PROD-02) e dos artefatos de configuração e manual operacional (`.agents/examples/mcp-client-config.json` e atualização de `docs/50-manual-operacional-cli.md`, PROD-05).
2. **Escopo Estrito:**
   - Apenas documentação, templates de configuração de clientes MCP e checklists de segurança operacional (`chmod 0600`).
   - Nenhum código Python novo é introduzido nesta decisão.
3. **Escopo Pendente / Bloqueado:**
   - **PROD-03** (`ingest-plan` / `sdlc_ingest_plan`): aguarda confirmação das lacunas (`conflict` vs silêncio, limite de 500 tasks) e DEC dedicada antes de implementação de código.
   - **PROD-04** (`sdlc_run_task`): permanece **bloqueado** até threat model aprovado por decisão Classe C separada (DEC-040 §b(3)).
4. **Governança e Regra de Ouro (DEC-001 / DEC-039):**
   - A skill deve proibir explicitamente autoaprovação Classe C e inferência de `approved` a partir de `done`/`completed`.

### c) Evidência

- **Especificações formais:** `.kiro/specs/sdlc-mcp-skill/`, `.kiro/specs/sdlc-mcp-hardening/` (e drafts futuros `sdlc-mcp-ingest/`, `sdlc-mcp-write/`).
- **Baseline de partida:** Commit `5f7146d`, 362 testes passando, 89.02% de cobertura (`fail_under=80`), `make audit-g2` exit 0.

### d) Consequências

- Agentes de IA passam a dispor de instruções formais (`SKILL.md`) e clientes MCP locais de templates de configuração reproduzíveis.
- O índice `.agents/DECISIONS.md` é atualizado para cobrir a faixa DEC-001…DEC-041.
