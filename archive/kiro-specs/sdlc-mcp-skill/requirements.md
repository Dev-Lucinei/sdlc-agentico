# Requirements: Skill Agêntica SDLC Operator (PROD-02)

> **Status:** draft
> **Criado:** 2026-11-24
> **Atualizado:** 2026-11-24
> **Baseline:** 362 testes, 89.02% cobertura, commit `5f7146d`
> **Classe:** B (revisão; kickoff requer DEC-041 Classe C)
> **Fase:** PROD-02 — Skill Agêntica

---

## 1. Sumário Executivo

- **Produto:** `sdlc-operator` — skill agêntica para clientes MCP que operam o servidor `sdlc-mcp`.
- **Problema central:** O servidor MCP exposto em PROD-01a não possui instruções formais para agentes de IA: cada agente deve inferir por tentativa e erro quais tools existem, como usá-las, quais restrições de governança se aplicam e como interpretar o handoff HITL. Isso cria fricção e risco de operações incorretas (ex.: interpretar `done` como `approved`).
- **Usuário-alvo:** Agente de IA autônomo (OpenCode, AGY, Kiro, Cursor, Claude Code) que carrega a skill antes de operar o servidor MCP.
- **Escopo:** Apenas documentação estruturada (`SKILL.md`); sem código Python novo; sem mudança de protocolo.

---

## 2. Contexto e Referências

| Assunto | Fonte de verdade |
|---|---|
| Protocolo MCP implementado | `src/sdlc_mcp/` (PROD-01a, DEC-040) |
| Tools disponíveis | `src/sdlc_mcp/tools/__init__.py` (4 tools read-only) |
| Contrato HITL canônico | DEC-039 (`.agents/decisions/DEC-039-...`) |
| Regra de ouro (execução ≠ aprovação) | DEC-001 (`.agents/DECISIONS.md`) |
| Manual operacional CLI | `docs/50-manual-operacional-cli.md` |

---

## 3. Classificação MoSCoW

| Funcionalidade | Classificação | Justificativa |
|---|---|---|
| Instruções de invocação do servidor MCP (US-01) | **Must-have** | Sem entrypoint documentado, agentes não conseguem iniciar o servidor. |
| Documentação das 4 tools e parâmetros (US-02) | **Must-have** | Agentes precisam saber quais tools existem e seus contratos. |
| Regras de governança e proibições (US-03) | **Must-have** | Sem regras explícitas, agentes podem tentar autoaprovação Classe C. |
| Interpretação do bloco HITL (US-04) | **Must-have** | Sem instruções, agentes podem ignorar o handoff estruturado. |
| Exemplos de payload (US-05) | **Should-have** | Facilita onboarding; não bloqueia operação básica. |
| Glossário de estados e semântica (US-06) | **Should-have** | Reforça distinção `done`≠`completed`≠`approved`. |

---

## 4. User Stories

### US-01: Inicialização do Servidor MCP
**Como** agente de IA
**Quero** saber como iniciar o servidor `sdlc-mcp`
**Para** poder enviar mensagens JSON-RPC sem configuração manual

**Acceptance Criteria:**
- [ ] Skill documenta o comando de invocação: `python3 -m src.sdlc_mcp [--db <caminho>]`
- [ ] Skill documenta a sequência de handshake: `initialize` → `notifications/initialized` → `tools/list`
- [ ] Skill menciona que `stdout` é exclusivamente JSON-RPC e `stderr` é log

### US-02: Descoberta e Uso das Tools
**Como** agente de IA
**Quero** conhecer as tools disponíveis e seus parâmetros
**Para** chamar as ferramentas corretamente sem tentativa e erro

**Acceptance Criteria:**
- [ ] Skill lista as 4 tools com descrição, parâmetros obrigatórios/opcionais e exemplo de chamada
- [ ] Skill documenta os error codes MCP relevantes (`-32700`, `-32600`, `-32601`, `-32602`, `-32603`)
- [ ] Skill esclarece que `isError: true` no `result` indica erro semântico, não de protocolo

### US-03: Regras de Governança
**Como** agente de IA
**Quero** saber quais ações são proibidas
**Para** não violar a governança do projeto (DEC-001, DEC-039)

**Acceptance Criteria:**
- [ ] Skill proíbe explicitamente autoaprovação de tarefas Classe C por agentes
- [ ] Skill distingue aprovação operacional (CLI `approve-task`) de aceite de valor PO
- [ ] Skill define que `done/completed` ≠ `approved` (valor)
- [ ] Skill proíbe inferência de aprovação a partir de execução bem-sucedida

### US-04: Interpretação do HITL
**Como** agente de IA
**Quero** saber o que fazer quando `human_action_required` aparece na resposta
**Para** acionar o operador humano corretamente

**Acceptance Criteria:**
- [ ] Skill instrui o agente a apresentar o `approval_command` ao operador humano sem modificá-lo
- [ ] Skill instrui o agente a aguardar confirmação antes de continuar
- [ ] Skill esclarece que o comando começa com `python3 -m src.sdlc_cli approve-task ...`

### US-05: Exemplos de Payload
**Como** agente de IA
**Quero** ver exemplos de chamadas completas
**Para** validar minha integração rapidamente

**Acceptance Criteria:**
- [ ] Skill contém exemplo de `tools/call` para `sdlc_get_task_status` (sucesso e task blocked)
- [ ] Skill contém exemplo de `tools/call` para `sdlc_list_tasks`
- [ ] Skill contém exemplo de resposta com `isError: true`

---

## 5. Requisitos Funcionais

### RF-001 — Instrução de invocação e handshake MCP
**Must-have:** US-01
**Requisito:** A skill deve documentar o comando de invocação do servidor, a sequência de handshake MCP 2024-11-05 e a separação de streams stdout/stderr.

### RF-002 — Contrato das 4 tools read-only
**Must-have:** US-02
**Requisito:** A skill deve documentar cada tool com nome, descrição, parâmetros (obrigatórios e opcionais) e exemplo de chamada JSON-RPC.

### RF-003 — Regras de governança PROIBIDO/OBRIGATÓRIO
**Must-have:** US-03
**Requisito:** A skill deve conter seção explícita com ações PROIBIDAS (autoaprovação Classe C, inferência de `approved`, promover `done` para `approved`) e OBRIGATÓRIAS (apresentar HITL ao operador, aguardar confirmação humana).

### RF-004 — Protocolo de handoff HITL
**Must-have:** US-04
**Requisito:** A skill deve descrever o protocolo de handoff: quando `human_action_required` aparece, o agente extrai `approval_command` e o apresenta ao operador sem modificação.

### RF-005 — Exemplos de payload e respostas
**Should-have:** US-05
**Requisito:** A skill deve incluir pelo menos 3 exemplos de chamada/resposta completos.

---

## 6. Non-Functional Requirements

| ID | Requisito | Valor |
|----|-----------|-------|
| NFR-01 | Formato | Markdown compatível com o padrão de Skills AGY (SKILL.md com front matter YAML) |
| NFR-02 | Rastreabilidade | Referências explícitas a DEC-039, DEC-001, DEC-040 e ao spec MCP |
| NFR-03 | Consistência | Nenhuma instrução pode contradizer o código implementado em PROD-01a |
| NFR-04 | Teste de consistência | Checklist de verificação cruzada com `src/sdlc_mcp/tools/__init__.py` |

---

## 7. Out of Scope

- Código Python (zero código novo para PROD-02)
- Tool `sdlc_run_task` (PROD-04)
- Ingestão em lote (PROD-03)
- Configuração de clientes MCP (PROD-05)

---

## 8. Lacunas

- `[LACUNA]` Formato canônico do SKILL.md para o ecossistema AGY/Kiro local não está documentado — inferir do padrão observado em `.agents/skills/` existentes (diretório atualmente vazio; usar estrutura de skills AGY builtin como referência).

---

## References

- `#[[file:../../src/sdlc_mcp/tools/__init__.py]]` — 4 tools e schemas
- `#[[file:../../.agents/decisions/DEC-039-ratificacao-aprovacao-operacional-classe-c.md]]` — HITL canônico
- `#[[file:../../.agents/DECISIONS.md]]` — Log de decisões
- `#[[file:../../docs/50-manual-operacional-cli.md]]` — Manual CLI
