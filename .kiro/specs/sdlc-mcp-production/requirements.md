# Requirements: SDLC Agêntico em Produção para Agentes de IA

> **Status:** draft (consolidado)
> **Criado:** 2026-11-23
> **Atualizado:** 2026-11-24
> **Baseline:** 341 testes, 89.56% cobertura, commit `62f9b49`
> **Classe:** B (revisão com gate de kickoff DEC-040 Classe C)

---

## 1. Sumário Executivo

- **Produto:** `sdlc-mcp` — servidor MCP local read-only (thin slice PROD-01a) para expor consulta segura de tarefas do SDLC Agêntico a agentes de IA via JSON-RPC 2.0/stdio.
- **Problema central:** Agentes de IA autônomos (OpenCode, Kiro, Cursor, Claude Code etc.) precisam consultar status, backlog, auditoria e métricas do SDLC Agêntico sem interface MCP canônica, o que aumenta fricção operacional e risco de consultas ad-hoc fora dos contratos/auditoria existentes.
- **Usuário-alvo primário:** Agente de IA autônomo operando em sessão local, com necessidade de observabilidade read-only do estado operacional do SDLC.
- **Usuário-alvo secundário:** Operador humano que precisa receber handoff HITL estruturado e inequívoco quando uma tarefa Classe C está bloqueada.

---

## 2. Contexto e Referências

| Assunto | Fonte de verdade | Uso neste spec |
|---|---|---|
| Visão/produto e semântica de estados | `docs/10-produto-visao-v0.md` | Mantém distinção `done`≠`completed`≠`approved`; HITL operacional ≠ aceite de valor PO |
| Governança/capacidade/Classe C | `docs/20-governanca-pm-plano-baseline-v0.md`, `docs/00` §0 | DEC-040 (kickoff) tratada como decisão Classe C pendente; sem inferência de aprovação |
| Arquitetura baseline e contratos | `docs/30-arquitetura-tech-lead-baseline-v0.md`, `docs/48-contrato-canonico-v1-0-0.md` | Thin adapter MCP alinha com dispatcher/agregador e contratos versionados |
| Aprovação operacional Classe C | DEC-039 (`.agents/decisions/DEC-039-...`) | Comando HITL canônico e nota "Operational approval != PO value acceptance" |
| Gates de qualidade | `pyproject.toml`, DEC-032/DEC-036 | `fail_under` lido de `pyproject.toml`; `make audit-g2` exit 0 |

---

## 3. Classificação MoSCoW

| Funcionalidade | Classificação | Justificativa |
|---|---|---|
| Consulta de status de tarefa via MCP + HITL quando `blocked` (US-01 + US-05) | **Must-have** | Sem status e comando canônico de desbloqueio, o agente não consegue operar Classe C com segurança. |
| Listagem de tarefas via MCP com filtros (US-02) | **Must-have** | Sem visibilidade de backlog, o agente não consegue selecionar ou contextualizar trabalho. |
| Auditoria de tarefa via MCP com veredito estruturado (US-03) | **Must-have** | Sem auditoria remota, o agente não consegue validar integridade/rastreabilidade antes de agir. |
| Métricas agregadas do sistema via MCP (US-04) | **Must-have** | Incluído no thin slice; rebaixamento para Should-have pende de decisão Classe C do Mantenedor. `[LACUNA]` |
| Tool `sdlc_run_task` (PROD-01b) | **Won't-have** | Requer threat model aprovado; fora do escopo PROD-01a. |
| Ingestão em lote `ingest-plan` (PROD-03) | **Won't-have** | Requer schema fail-closed; fora do escopo PROD-01a. |
| Configurações de clientes MCP (PROD-05) / Skill `SKILL.md` (PROD-02) | **Won't-have** | Escopo posterior; não é núcleo do thin slice. |

**`[LACUNA]`** A classificação de `sdlc_get_metrics` como Must-have vs Should-have não foi decidida por decisão Classe C. O planejamento propõe Should-have (agente consegue operar com status+lista+auditoria; métricas acessíveis via CLI como workaround temporário); este spec mantém Must-have até decisão do Mantenedor.

---

## 4. User Stories

### US-01: Consulta de Status de Tarefa via MCP

**Como** agente de IA autônomo (OpenCode, AGY, Kiro, Cursor)
**Quero** consultar o status de uma tarefa via protocolo MCP
**Para** poder monitorar execuções sem intervenção humana manual

**Acceptance Criteria:**
- [ ] Tool `sdlc_get_task_status` responde via JSON-RPC 2.0 (MCP Tool Call)
- [ ] Retorna campos: `task_id`, `status`, `autonomy_class`, `created_at`, `updated_at`
- [ ] Quando `status == blocked`, inclui o bloco estruturado `human_action_required` (alinhado a DEC-039)
- [ ] Erros semânticos (task não encontrada, DB inacessível) retornam envelope MCP com `isError: true`
- [ ] Delega para `src.sdlc_cli._readonly.get_task(conn, task_id)` via `open_readonly(db_path)` (thin adapter)

---

### US-02: Listagem de Tarefas via MCP

**Como** agente de IA autônomo
**Quero** listar tarefas com filtros opcionais
**Para** ter visão do backlog sem consultar o terminal

**Acceptance Criteria:**
- [ ] Tool `sdlc_list_tasks` responde via JSON-RPC 2.0
- [ ] Suporta filtros: `status` (enum), `limit` (inteiro ≥ 0), `db`
- [ ] Retorna estrutura `{status, count, tasks, filters}`
- [ ] Delega para `src.sdlc_cli._readonly._list_tasks(conn, status, limit)` via `open_readonly(db_path)`
- [ ] Parâmetros inválidos retornam erro de protocolo `-32602 Invalid params`

---

### US-03: Auditoria de Tarefa via MCP

**Como** agente de IA autônomo
**Quero** auditar uma tarefa remotamente
**Para** validar integridade sem intervenção humana

**Acceptance Criteria:**
- [ ] Tool `sdlc_audit_task` executa 8 checks e retorna veredito estruturado
- [ ] Veredito possível: `PASS`, `FAIL`, `INCOMPLETE`, `NO_TASK`
- [ ] Delega para `src.sdlc_cli.audit_task.run_audit(task_id, db_path=db_path)`
- [ ] Check 7 valida rastreabilidade da aprovação operacional (DEC-039)
- [ ] Task inexistente (`verdict == NO_TASK`) retorna `isError: true`
- [ ] Task com checks FAIL retorna payload completo com `isError: false` (resultado válido, não erro de protocolo)

---

### US-04: Métricas do Sistema via MCP

**Como** agente de IA autônomo
**Quero** consultar KPIs agregados do sistema
**Para** monitorar saúde operacional sem usar o terminal

**Acceptance Criteria:**
- [ ] Tool `sdlc_get_metrics` retorna KPIs locais observáveis
- [ ] Campos presentes: `totals`, `outcomes`, `lead_time_ms`, `schema_name`
- [ ] Delega para `src.sdlc_cli.metrics.collect_metrics(db=db)` instanciando `PersistenceDB(path=p)` + `db.connect()`
- [ ] DB inacessível retorna `isError: true` com detalhe do erro

---

### US-05: Handoff Humano Estruturado (HITL)

**Como** operador humano
**Quero** receber comando exato de desbloqueio
**Para** autorizar tarefas Classe C sem ambiguidade

**Acceptance Criteria:**
- [ ] Bloco `human_action_required` presente na resposta de task `blocked`
- [ ] Campo `approval_command` inicia com `python3 -m src.sdlc_cli approve-task ...`
- [ ] Contém placeholders: `--decided-by`, `--human-interaction-ref`, `--evidence-ref`, `--action`
- [ ] Campo `note` contém exatamente: `"Operational approval != PO value acceptance (DEC-039)"`
- [ ] `required_fields` documenta os 4 campos obrigatórios com descrição

---

## 5. Requisitos Funcionais (EARS)

### RF-001 — Consulta read-only de status de tarefa
**Must-have:** US-01 + US-05
**Padrão:** Event-driven
**Requisito:** QUANDO um cliente MCP enviar `tools/call` para `sdlc_get_task_status` com `task_id` válido, o sistema deve retornar envelope MCP de sucesso com payload JSON contendo `task_id`, `status`, `autonomy_class` e timestamps, delegando a consulta via `open_readonly()` + `get_task()`.
**Critério de aceite:** Dado banco com tarefa existente, quando `tools/call` for invocado, `result.content[0].text` contém JSON parseável com os campos obrigatórios e nenhuma escrita ocorre no banco.

### RF-002 — Handoff HITL estruturado para tarefa bloqueada Classe C
**Must-have:** US-01 + US-05
**Padrão:** State-driven
**Requisito:** ENQUANTO uma tarefa consultada estiver com `status == blocked`, o sistema deve incluir no payload o bloco `human_action_required` com `approval_command` canônico, `required_fields` e nota `"Operational approval != PO value acceptance (DEC-039)"`.
**Critério de aceite:** Dado tarefa `blocked`, quando consultada via `sdlc_get_task_status`, o payload inclui `human_action_required.approval_command` começando com `python3 -m src.sdlc_cli approve-task ...` e a nota de não-equivalência a aceite de valor PO está presente.

### RF-003 — Listagem read-only de tarefas com filtros
**Must-have:** US-02
**Padrão:** Event-driven
**Requisito:** QUANDO um cliente MCP enviar `tools/call` para `sdlc_list_tasks` com filtros opcionais `status`, `limit` e `db`, o sistema deve retornar array JSON de tarefas delegando a `_list_tasks()` read-only.
**Critério de aceite:** Dado tarefas com status variados, quando `sdlc_list_tasks` for invocado com `status=blocked` e `limit=10`, o resultado contém apenas tarefas compatíveis; parâmetros inválidos geram `-32602`.

### RF-004 — Auditoria read-only de tarefa com veredito estruturado
**Must-have:** US-03
**Padrão:** Event-driven
**Requisito:** QUANDO um cliente MCP enviar `tools/call` para `sdlc_audit_task` com `task_id` válido, o sistema deve delegar a `run_audit()` e retornar veredito com detalhes dos 8 checks.
**Critério de aceite:** Dado tarefa auditável, o payload retorna estrutura com `verdict` e `checks`; para task inexistente, `result.isError == true`; para FAIL, `isError` é `false` (veredito válido).

### RF-005 — Erros de protocolo e pureza de stream MCP
**Must-have:** US-01 + US-05 (infraestrutura transversal)
**Padrão:** Unwanted Behavior
**Requisito:** SE o servidor receber JSON malformado, método desconhecido, params inválidos ou exceção interna, ENTÃO deve emitir resposta JSON-RPC com código apropriado em `stdout` e registrar logs apenas em `stderr`.
**Critério de aceite:** `stdout` contém apenas JSON-RPC válido por linha; `stderr` contém logs; nenhum log contamina `stdout`.

### RF-006 — Descoberta de ferramentas MCP read-only
**Must-have:** US-02 (protocolo base para todas as tools)
**Padrão:** Event-driven
**Requisito:** QUANDO um cliente MCP enviar `initialize` seguido de `tools/list`, o sistema deve completar o handshake MCP 2024-11-05 e retornar as 4 ferramentas read-only com `inputSchema` válido.
**Critério de aceite:** Sequência `initialize` → `notifications/initialized` → `tools/list` retorna lista com exatamente as tools do escopo aprovado; `sdlc_run_task` não aparece.

---

## 6. Non-Functional Requirements

| ID | Requisito | Valor Alvo | Referência |
|----|-----------|------------|------------|
| NFR-01 | Stack tecnológica | Python 3.12 stdlib (sem dependências externas) | DEC-018 |
| NFR-02 | Cobertura de testes | ≥ `fail_under` lido de `pyproject.toml` (valor vigente: 80) | DEC-036 |
| NFR-03 | Gate de qualidade | `make audit-g2` exit 0 | DEC-032 |
| NFR-04 | Pureza de stdout | JSON-RPC 2.0 puro por linha; logs exclusivamente em stderr | MCP Spec / RF-005 |
| NFR-05 | Idempotência | Fail-closed com deduplicação determinística | DEC-033 |
| NFR-06 | Thin adapter | Nenhuma lógica de domínio no pacote `sdlc_mcp`; delegação obrigatória para `sdlc_cli` | DEC-018 |

---

## 7. Constraints (Governança)

### PROIBIDO

- Autoaprovação de tarefas Classe C por agentes (DEC-001, DEC-039)
- Promover `done`/`completed` para `approved` sem decisão Classe C explícita
- Polling bloqueante (`--wait-for-approval`) em stdio
- Multi-cliente simultâneo
- Executor `sdlc_run_task` / `command` sem threat model aprovado (PROD-01b)
- CI/CD externo (DEC-018)
- Duplicar lógica de domínio no pacote `sdlc_mcp` (thin adapter obrigatório)

### OBRIGATÓRIO

- Registrar DEC-040 e commit R3 pré-implementação **antes** de qualquer código
- Manter trilha de auditoria em `.agents/DECISIONS.md`
- Handoff HITL estruturado com comando canônico para tarefas `blocked`
- Delegar para funções reais da CLI/core (ver tabela em `design.md` §4.1)

---

## 8. Out of Scope

- Aceite de valor PO (ato exclusivo do PO via `.agents/DECISIONS.md`)
- Autoaprovação de tarefas Classe C por agentes
- Tool `sdlc_run_task` — requer threat model aprovado (PROD-01b)
- Ingestão em lote (`ingest-plan`) — requer PROD-03 com schema fail-closed
- Configurações de clientes MCP — PROD-05
- Skill agêntica (`SKILL.md`) — PROD-02

---

## 9. Riscos

| Risco | Impacto | Probabilidade | Mitigação | Dono sugerido |
|---|---|---|---|---|
| DEC-040 não registrada antes da implementação | Alto | Média | T1 bloqueia todas as demais; exigir evidência em `.agents/DECISIONS.md` antes de T2 | Mantenedor/PM |
| Contaminação de `stdout` por logs/prints | Alto | Média | Logger apenas stderr; teste de stream em T8/T9; zero `print()` livre | TL/Implementador |
| Drift entre HITL MCP e contrato DEC-039 | Alto | Média | RF-002 com critério canônico; teste verificando campos/comando/nota | TL |
| Duplicação de lógica de domínio no adapter | Médio | Média | Thin adapter obrigatório; tabela `design.md` §4.1 com funções reais | TL |
| Tool fora do escopo exposta em `tools/list` | Alto | Baixa | Allowlist explícita em `tools/__init__.py`; teste negativo | TL |
| Cobertura/gates abaixo do `fail_under` | Médio | Média | `make audit-g2` como gate final obrigatório (T10) | Implementador |
| `sdlc_get_metrics` tratada como Must vs Should | Médio | Alta | Registrada como `[LACUNA]`; Mantenedor decide antes da Wave 3 | Mantenedor/PM |

---

## 10. Premissas e Lacunas

### Premissas [ASSUMIDO]

- **[ASSUMIDO]** O thin slice PROD-01a inclui exatamente as 4 tools read-only listadas; `sdlc_run_task` não está incluída.
- **[ASSUMIDO]** DEC-040 será necessária antes da implementação; seu conteúdo exato e aprovação são Classe C humana.
- **[ASSUMIDO]** As funções de delegação (`get_task`, `_list_tasks`, `run_audit`, `collect_metrics`, `open_readonly`, `PersistenceDB`) existem no estado atual do código — confirmadas em `src/sdlc_cli/_readonly.py`, `audit_task.py`, `metrics.py`, `persistence.py`.

### Lacunas

- `[LACUNA]` Classificação de `sdlc_get_metrics` como Must-have vs Should-have pende de decisão Classe C do Mantenedor.
- `[LACUNA]` Path default `db` (`/tmp/sdlc.db` vs configuração do projeto) a confirmar pelo TL antes da Wave 3.
- `[LACUNA]` DEC-040 não está registrada em `.agents/DECISIONS.md` no momento desta escrita — verificar antes de iniciar T2.

---

## 11. Glossário

| Termo | Definição |
|---|---|
| **MCP** | Model Context Protocol; protocolo JSON-RPC para expor tools/recursos a clientes de IA. |
| **Thin adapter** | Camada fina que traduz protocolo para chamadas de domínio existentes, sem lógica de negócio duplicada. |
| **HITL** | Human-in-the-Loop; ponto onde operador humano precisa agir. |
| **Classe C** | Decisão sensível/irreversível que exige aprovação humana explícita registrada. |
| **Aprovação operacional** | Autorização humana para continuidade técnica de tarefa Classe C; **não** equivale a aceite de valor PO. |
| **EARS** | Easy Approach to Requirements Syntax; padrão de escrita de requisitos testáveis. |
| **PERT** | Estimativa com O/P/M e buffer; `E = ((O + 4P + M) / 6) * 1.3`. |

---

## References

- `#[[file:../.agents/DECISIONS.md]]` — Log de decisões Classe C
- `#[[file:../.agents/decisions/DEC-039-ratificacao-aprovacao-operacional-classe-c.md]]` — Contrato de aprovação operacional
- `#[[file:../pyproject.toml]]` — Gates de qualidade (fail_under=80)
