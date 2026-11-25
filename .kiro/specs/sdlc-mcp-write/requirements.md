# Requirements: Tool `sdlc_run_task` via MCP + Threat Model (PROD-04)

> **Status:** draft
> **Criado:** 2026-11-24
> **Atualizado:** 2026-11-24
> **Baseline:** 362 testes, 89.02% cobertura, commit `5f7146d`
> **Classe:** B (revisão; kickoff requer DEC Classe C + threat model aprovado)
> **Fase:** PROD-04 — Write MCP + HITL Estruturado

> [!CAUTION]
> **BLOQUEIO HARD:** Esta fase NÃO pode ser iniciada sem um threat model documentado e aprovado por decisão Classe C separada. Esta restrição está explícita em DEC-040 §b(3). Os requisitos abaixo são um rascunho para planejamento futuro — não autorizam implementação.

---

## 1. Sumário Executivo

- **Produto:** Tool MCP `sdlc_run_task` que permite a um agente de IA iniciar a execução de uma tarefa via protocolo MCP, com handoff HITL obrigatório para tarefas Classe C.
- **Problema central:** Com PROD-01a, agentes podem observar (read-only) mas não podem acionar execuções. Para operação autônoma real, é necessário expor a capacidade de `run-task` via MCP com as mesmas garantias de auditabilidade e bloqueio Classe C da CLI existente.
- **Escopo:** Tool MCP `sdlc_run_task` delegando para `src/sdlc_cli/run_task.py` + `src/runner.py`. **Não inclui** `approve-task` via MCP (ato exclusivamente humano).

---

## 2. Contexto e Referências

| Assunto | Fonte de verdade |
|---|---|
| CLI `run-task` existente | `src/sdlc_cli/run_task.py` (TECH-02) |
| Runner determinístico | `src/runner.py` — eventos auditáveis, bloqueio Classe C |
| Executor Command | `src/executor.py` — `CommandExecutor` (TECH-02, whitelist obrigatória) |
| HITL canônico | DEC-039 |
| Bloqueio de escopo PROD-01a | DEC-040 §b(3) |

---

## 3. Threat Model (a elaborar — BLOQUEIO)

> [!CAUTION]
> O threat model abaixo é um **esboço inicial** para discussão. Ele NÃO está aprovado. A implementação só pode iniciar após revisão e aprovação Classe C.

### Superfícies de ataque a mitigar

| Vetor | Risco | Mitigação proposta |
|-------|-------|-------------------|
| Injeção de comando via `command` JSON | Crítico | Whitelist obrigatória; `shell=False` mandatório; validação antes do executor |
| Agente chamando `sdlc_run_task` para tarefa Classe C sem HITL | Crítico | Runner já bloqueia Classe C deterministicamente; MCP expõe o `human_action_required` |
| Argumento `db` apontando para arquivo sensível | Alto | Validar que `db` tem extensão `.db` e está dentro de diretório permitido |
| Agente interpretando `blocked` como erro e retentando | Médio | Skill (PROD-02) instrui explicitamente: `blocked` = aguardar humano; não retentar |
| Loop de execução automática sem revisão humana | Alto | PROD-04 não expõe `approve-task` via MCP; aprovação permanece CLI-only |
| Argumento `--executor command` com whitelist vazia | Crítico | Rejeitar `executor=command` sem `whitelist` não-vazia (exit 10 na CLI; `-32602` no MCP) |

### Decisão de escopo pendente (Classe C)

- **Expor `--executor command` via MCP?** Risco maior; alternativa: apenas `executor=local` via MCP.
- **Expor `--dry-run`?** Baixo risco; útil para agentes validarem parâmetros antes.
- **Validação de `db` path:** aceitar apenas caminhos absolutos dentro de `$HOME` ou configuração explícita?

---

## 4. Classificação MoSCoW (proposta, sujeita a threat model)

| Funcionalidade | Classificação | Condição |
|---|---|---|
| Tool `sdlc_run_task` com `executor=local` (US-01) | **Must-have** | Após threat model aprovado |
| Handoff HITL no retorno de tarefa Classe C (US-02) | **Must-have** | Após threat model aprovado |
| Suporte a `executor=command` via MCP (US-03) | **Won't-have** | Sem threat model específico para command injection |
| Suporte a `--dry-run` via MCP (US-04) | **Should-have** | Após threat model aprovado |
| Suporte a `--spec-file` via MCP (US-05) | **Could-have** | Requer PROD-03 (ingestão) como pré-requisito |

---

## 5. User Stories (rascunho)

### US-01: Iniciar tarefa via MCP (executor local)
**Como** agente de IA
**Quero** chamar `sdlc_run_task` com `title`, `autonomy_class` e `db`
**Para** iniciar uma tarefa sem usar o terminal

**Acceptance Criteria:**
- [ ] Tool aceita `title` (obrigatório), `autonomy_class` (enum A/B/C, default A), `db` (opcional), `task_id` (opcional), `task_idempotency_key` (opcional)
- [ ] Retorna JSON com `task_id`, `status`, `correlation_id`, `db_path`
- [ ] Tarefa Classe C → retorna imediatamente com `status: blocked` + `human_action_required` canônico (DEC-039)
- [ ] Delega para `run_task()` de `src/runner.py` (thin adapter)

### US-02: HITL payload estruturado
**Como** agente de IA que recebe tarefa bloqueada
**Quero** receber o bloco `human_action_required` com comando exato
**Para** repassar ao operador humano sem ambiguidade

**Acceptance Criteria:**
- [ ] Mesmo formato do HITL de `sdlc_get_task_status` (DEC-039)
- [ ] Nota canônica presente: `"Operational approval != PO value acceptance (DEC-039)"`

---

## 6. Non-Functional Requirements

| ID | Requisito | Valor |
|----|-----------|-------|
| NFR-01 | Stack | Python 3.12 stdlib; sem dependências externas |
| NFR-02 | Cobertura | ≥ `fail_under` lido de `pyproject.toml` |
| NFR-03 | Gate | `make audit-g2` exit 0 |
| NFR-04 | Thin adapter | Nenhuma lógica de execução no pacote MCP; delegar para `src/runner.py` |
| NFR-05 | Fail-closed | Executor `command` recusado via MCP sem whitelist explícita |

---

## 7. Constraints (Governança)

### PROIBIDO (além das regras gerais)
- Expor `approve-task` via MCP (aprovação operacional é CLI-only, humano no terminal)
- Executor `command` via MCP sem threat model específico aprovado (DEC-040 §b(3))
- Autoaprovação de tarefa Classe C

### OBRIGATÓRIO
- Registrar DEC Classe C dedicada ao threat model **antes** de qualquer código
- Thin adapter: MCP chama `run_task()` de `src/runner.py` ou `main()` de `src/sdlc_cli/run_task.py`

---

## 8. Out of Scope

- `approve-task` via MCP — permanece CLI-only
- Executor `command` sem threat model aprovado
- Polling bloqueante (`--wait-for-approval`) em stdio

---

## 9. Lacunas

- `[LACUNA]` Threat model não aprovado — BLOQUEIO HARD para início de implementação.
- `[LACUNA]` Validação de caminho `db` (scope/sandboxing) não definida.
- `[LACUNA]` Decisão sobre `executor=command` via MCP pende de threat model.

---

## References

- `#[[file:../../src/sdlc_cli/run_task.py]]` — CLI existente a delegar
- `#[[file:../../src/runner.py]]` — Runner determinístico
- `#[[file:../../src/executor.py]]` — Executores (local, command)
- `#[[file:../../.agents/decisions/DEC-040-servidor-mcp-read-only.md]]` — Restrição de escopo §b(3)
- `#[[file:../../.agents/decisions/DEC-039-ratificacao-aprovacao-operacional-classe-c.md]]` — HITL canônico
