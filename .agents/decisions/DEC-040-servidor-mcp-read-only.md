---
title: "DEC-040 — Servidor MCP Local Read-Only (PROD-01a)"
date: "2026-11-24"
project: "sdlc-agentico"
source: "Mantenedor Lucinei (Classe C, autorizacao de kickoff PROD-01a)"
status: "vigente"
classe: "C"
decided_by: "Lucinei (Mantenedor)"
human_interaction_ref: "sessao OpenCode 2026-11-24 — aprovacao de implementation_plan.md e kickoff da spec .kiro/specs/sdlc-mcp-production"
---

## DEC-040 — Servidor MCP Local Read-Only (PROD-01a)

- **Data:** 2026-11-24
- **Classe:** C
- **Decidido por:** Lucinei (Mantenedor)
- **Referência:** aprovação do plano `implementation_plan.md` e kickoff da especificação `.kiro/specs/sdlc-mcp-production` em sessão OpenCode 2026-11-24
- **Status:** vigente (Classe C)

### a) Contexto

- Com a conclusão das Fatias TECH-01 a TECH-05 e a ratificação de DEC-039 (fechamento dos gaps funcionais da CLI e auditoria com 341 testes verdes), o SDLC Agêntico opera localmente de forma determinística via comandos de terminal.
- Para habilitar agentes de IA autônomos (OpenCode, Antigravity/AGY, Kiro-CLI, Cursor, Claude Code) a orquestrarem e consultarem o sistema por meio de suas interfaces nativas de *tool-use*, fez-se necessária a implementação de um servidor de protocolo padrão Model Context Protocol (MCP - especificação 2024-11-05).
- A especificação detalhada em `.kiro/specs/sdlc-mcp-production/` estabelece uma estratégia de entrega em fatias seguras (*thin slice*), iniciando pela fase **PROD-01a (Read-Only)**.

### b) Decisão

1. **Kickoff Autorizado da Fase PROD-01a (Read-Only):**
   Fica autorizada a implementação do servidor MCP local em `src/sdlc_mcp/`, operando sobre transporte `stdio` (JSON-RPC 2.0).
2. **Escopo Estrito de Ferramentas (4 Tools Read-Only):**
   - `sdlc_get_task_status`: consulta detalhada de tarefa delegando para `status.get_task` via `open_readonly`.
   - `sdlc_list_tasks`: listagem de tarefas com filtros opcionais delegando para `list_tasks._list_tasks` via `open_readonly`.
   - `sdlc_audit_task`: execução dos 8 quality checks delegando para `audit_task.run_audit(task_id, db_path=...)`.
   - `sdlc_get_metrics`: coleta de KPIs observáveis delegando para `metrics.collect_metrics(db=PersistenceDB(..., readonly=True))`.
3. **Escopo Excluído / Bloqueado:**
   - Comandos mutáveis como `sdlc_run_task` e ingestão de planos em lote permanecem expressamente fora do escopo imediato até que haja modelagem de ameaças (*threat model*) aprovada formalmente.
4. **Isolamento Estrito de Streams:**
   - O stream `stdout` é reservado exclusivamente para mensagens JSON-RPC 2.0 válidas.
   - Todo log estruturado, diagnóstico ou tracing deve ser direcionado exclusivamente para `stderr`.
5. **Governança HITL e Regra de Ouro (DEC-001 / DEC-039):**
   - Quando uma tarefa consultada estiver no status `blocked` (exigência de Classe C), o retorno de `sdlc_get_task_status` deve anexar o bloco canônico `human_action_required` com a instrução exata para o operador humano executar `python3 -m src.sdlc_cli approve-task ...`.
   - Reitera-se a regra fundamental: aprovação operacional via CLI/MCP **NUNCA** atribui ou infere o status `approved` de valor de produto (ato exclusivo do PO em `.agents/DECISIONS.md`).

### c) Evidência

- **Especificação formal:** `.kiro/specs/sdlc-mcp-production/{requirements.md, design.md, tasks.md}`
- **Baseline de partida:** Commit `62f9b49`, 341 testes passando, 89.56% de cobertura (`fail_under=80`).
- **Validação:** `make audit-g2` exit 0 mantido em cada incremento sob disciplina WIP=1.

### d) Consequências

- O ecossistema passa a dispor de um ponto de integração seguro e não invasivo para clientes MCP locais.
- O índice `.agents/DECISIONS.md` é atualizado para cobrir a faixa DEC-001…DEC-040.
