# Spec: SDLC Agêntico em Produção para Agentes de IA

> **Status:** `draft`
> **Criado:** 2026-11-23
> **Baseline:** 341 testes, 89.56% cobertura, commit `62f9b49`
> **Classe:** B (revisão aguardando aprovação Classe C)

---

## 1. Contexto e Motivação

### 1.1 Situação Atual

O núcleo de execução do SDLC Agêntico está implementado e validado:

- **Persistência:** SQLite com Event Log SHA-256
- **Deduplicação:** DEC-033 (idempotência por `idempotency_key`)
- **Auditoria:** 8 checks com veredito detalhado
- **CLI:** Comandos `run-task`, `approve-task`, `audit-task`, `status`, `list`, `replay`, `metrics`
- **Governança:** DEC-039 ratificado (aprovação operacional ≠ aceite de valor PO)

### 1.2 Problema

O sistema depende exclusivamente de um humano digitando comandos manuais no terminal. Para que agentes de IA autônomos (OpenCode, AGY, Kiro, Cursor, Claude Code) possam operar o SDLC, é necessário expor interfaces de protocolo (MCP), skills de contexto e ciclos estruturados de handoff humano.

### 1.3 Objetivo

Transformar o SDLC Agêntico em um sistema de produção local para agentes de IA, mantendo governança fail-closed (regra de ouro DEC-001) e baseline técnica (Python 3.12 stdlib, DEC-018).

---

## 2. Requisitos

### 2.1 Requisitos Funcionais

| ID | Requisito | Prioridade | Dependência |
|----|-----------|------------|-------------|
| RF-01 | Servidor MCP Local expor tools via JSON-RPC 2.0 sobre stdio | Alta | - |
| RF-02 | Skill agêntica (`SKILL.md`) com instruções operacionais | Média | RF-01 |
| RF-03 | Ingestão em lote de tarefas (`ingest-plan`) | Média | RF-01 |
| RF-04 | Protocolo estruturado de handoff humano (HITL) | Alta | RF-01 |
| RF-05 | Configurações de clientes MCP | Baixa | RF-01, RF-04 |

### 2.2 Requisitos Não-Funcionais

| ID | Requisito | Valor Alvo |
|----|-----------|------------|
| RNF-01 | Stack tecnológica | Python 3.12 stdlib (DEC-018) |
| RNF-02 | Cobertura de testes | ≥ 80% (`fail_under` lido de `pyproject.toml`) |
| RNF-03 | Gate de qualidade | `make audit-g2` exit 0 |
| RNF-04 | Pureza de stdout | JSON-RPC 2.0 puro (logs em stderr) |
| RNF-05 | Idempotência | Fail-closed com deduplicação determinística |

### 2.3 Restrições de Governança

- **PROIBIDO:** Autoaprovação de tarefas Classe C por agentes (DEC-001, DEC-039)
- **PROIBIDO:** Promover `done`/`completed` para `approved` sem decisão Classe C explícita
- **OBRIGATÓRIO:** Manter trilha de auditoria em `.agents/DECISIONS.md`
- **OBRIGATÓRIO:** Handoff estruturado com comando canônico para tarefas bloqueadas

---

## 3. Design

### 3.1 Arquitetura

```
┌─────────────────────────────────────────────────────────────┐
│                    Agentes de IA                             │
│  (OpenCode / AGY / Kiro / Cursor / Claude Code)             │
└──────────────┬──────────────────────────────────────────────┘
               │ JSON-RPC 2.0 (stdio)
               ▼
┌─────────────────────────────────────────────────────────────┐
│              Servidor MCP Local                              │
│  (src/sdlc_mcp/server.py)                                   │
│                                                              │
│  Tools:                                                      │
│  • sdlc_get_task_status (read-only)                         │
│  • sdlc_list_tasks (read-only)                              │
│  • sdlc_audit_task (read-only)                              │
│  • sdlc_run_task (write, threat model pendente)             │
│  • sdlc_get_metrics (read-only)                             │
└──────────────┬──────────────────────────────────────────────┘
               │ Delegação
               ▼
┌─────────────────────────────────────────────────────────────┐
│              CLI Existente (src/sdlc_cli/)                   │
│  run_task.py, status.py, audit_task.py, etc.                │
└──────────────┬──────────────────────────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────────────────────────┐
│              Persistência (SQLite + Event Log SHA-256)       │
└─────────────────────────────────────────────────────────────┘
```

### 3.2 Contrato MCP (JSON-RPC 2.0)

#### Handshake

```json
// Cliente → Servidor
{"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {
  "protocolVersion": "2024-11-05",
  "capabilities": {}
}}

// Servidor → Cliente
{"jsonrpc": "2.0", "id": 1, "result": {
  "protocolVersion": "2024-11-05",
  "capabilities": {"tools": {}},
  "serverInfo": {"name": "sdlc-mcp", "version": "0.1.0"}
}}

// Cliente → Servidor
{"jsonrpc": "2.0", "method": "notifications/initialized"}
```

#### Tools List

```json
// Cliente → Servidor
{"jsonrpc": "2.0", "id": 2, "method": "tools/list"}

// Servidor → Cliente
{"jsonrpc": "2.0", "id": 2, "result": {
  "tools": [
    {
      "name": "sdlc_get_task_status",
      "description": "Consulta status detalhado de uma tarefa",
      "inputSchema": {
        "type": "object",
        "properties": {
          "task_id": {"type": "string", "description": "UUID da tarefa"},
          "db": {"type": "string", "description": "Caminho do banco SQLite"}
        },
        "required": ["task_id"]
      }
    },
    {
      "name": "sdlc_list_tasks",
      "description": "Lista tarefas com filtros opcionais",
      "inputSchema": {
        "type": "object",
        "properties": {
          "status": {"type": "string", "enum": ["ready", "running", "completed", "blocked"]},
          "limit": {"type": "integer", "default": 50},
          "db": {"type": "string"}
        }
      }
    },
    {
      "name": "sdlc_audit_task",
      "description": "Executa auditoria de 8 checks em uma tarefa",
      "inputSchema": {
        "type": "object",
        "properties": {
          "task_id": {"type": "string"},
          "db": {"type": "string"}
        },
        "required": ["task_id"]
      }
    },
    {
      "name": "sdlc_get_metrics",
      "description": "Retorna KPIs agregados do sistema",
      "inputSchema": {
        "type": "object",
        "properties": {
          "db": {"type": "string"}
        }
      }
    }
  ]
}}
```

#### Tool Call

```json
// Cliente → Servidor
{"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {
  "name": "sdlc_get_task_status",
  "arguments": {"task_id": "abc123", "db": "/tmp/sdlc.db"}
}}

// Servidor → Cliente
{"jsonrpc": "2.0", "id": 3, "result": {
  "content": [{
    "type": "text",
    "text": "{\"task_id\": \"abc123\", \"status\": \"completed\", \"autonomy_class\": \"B\", ...}"
  }]
}}
```

#### Error Codes

| Code | Meaning | Quando usar |
|------|---------|-------------|
| -32700 | Parse error | JSON inválido |
| -32600 | Invalid Request | `jsonrpc` ou `id` ausente |
| -32601 | Method not found | Método desconhecido |
| -32602 | Invalid params | Parâmetros obrigatórios ausentes |
| -32603 | Internal error | Erro inesperado no servidor |
| -32001 | Task not found | `task_id` não existe no banco |
| -32002 | Database error | SQLite inacessível/corrompido |

### 3.3 Handoff Humano (HITL)

Quando uma tarefa é bloqueada (Classe C), o sistema retorna:

```json
{
  "status": "blocked",
  "reason": "Class C task requires human authorization",
  "human_action_required": {
    "approval_command": "python3 -m sdlc_cli approve-task --db /tmp/sdlc.db --task-id <ID> --decided-by <OPERATOR> --interaction-ref <REF> --evidence <EVID> --action <complete|unblock>",
    "note": "Operational approval ≠ PO value acceptance",
    "required_fields": {
      "decided_by": "Nome/ID do operador humano",
      "interaction_ref": "Referência da interação (ex: sessão, ticket)",
      "evidence": "Hash ou URI de evidência",
      "action": "complete (finalizar) ou unblock (reexecutar)"
    }
  }
}
```

### 3.4 Artefatos-Alvo (Inexistentes)

| Artefato | Caminho | Propósito |
|----------|---------|-----------|
| Servidor MCP | `src/sdlc_mcp/server.py` | Loop JSON-RPC stdio |
| Entry point | `src/sdlc_mcp/__main__.py` | `python3 -m src.sdlc_mcp` |
| Skill agêntica | `.agents/skills/sdlc-operator/SKILL.md` | Instruções para LLMs |
| Config exemplo | `.agents/examples/mcp-client-config.json` | Templates de cliente |

---

## 4. Tarefas

### Fase 1: Thin Slice MCP Read-Only (PROD-01a)

| ID | Tarefa | Estimativa | Dependência |
|----|--------|------------|-------------|
| T-01 | Criar módulo `src/sdlc_mcp/` com `__init__.py` | 5min | - |
| T-02 | Implementar handshake `initialize`/`initialized` | 30min | T-01 |
| T-03 | Implementar `tools/list` com 4 tools read-only | 1h | T-02 |
| T-04 | Implementar `tools/call` para `sdlc_get_task_status` | 1h | T-03 |
| T-05 | Implementar `tools/call` para `sdlc_list_tasks` | 30min | T-03 |
| T-06 | Implementar `tools/call` para `sdlc_audit_task` | 1h | T-03 |
| T-07 | Implementar `tools/call` para `sdlc_get_metrics` | 30min | T-03 |
| T-08 | Garantir pureza stdout/stderr | 30min | T-04..T-07 |
| T-09 | Criar testes de contrato MCP | 2h | T-08 |
| T-10 | Validar `make audit-g2` exit 0 | 15min | T-09 |
| T-11 | Registrar DEC-040 (kickoff) | 15min | T-10 |

**DoD:**
- [ ] Handshake MCP funcional
- [ ] 4 tools read-only delegando para CLI existente
- [ ] stdout JSON-RPC puro, logs em stderr
- [ ] Testes de contrato passando
- [ ] Cobertura ≥ 80%
- [ ] `make audit-g2` exit 0

### Fase 2: Skill Agêntica (PROD-02)

| ID | Tarefa | Estimativa | Dependência |
|----|--------|------------|-------------|
| T-12 | Criar `.agents/skills/sdlc-operator/SKILL.md` | 1h | T-10 |
| T-13 | Documentar ciclo de vida da tarefa | 30min | T-12 |
| T-14 | Documentar proibição de autoaprovação Classe C | 15min | T-12 |
| T-15 | Criar exemplos de payload | 30min | T-12 |
| T-16 | Teste de consistência com schemas canônicos | 30min | T-12 |

### Fase 3: Ingestão em Lote (PROD-03)

> **Pré-requisito:** Especificar schema fail-closed e semântica DEC-033

| ID | Tarefa | Estimativa | Dependência |
|----|--------|------------|-------------|
| T-17 | Definir schema `tasks.json` versionado | 1h | T-10 |
| T-18 | Definir `task_idempotency_key` por item | 30min | T-17 |
| T-19 | Implementar `ingest-plan` com transação atômica | 2h | T-17, T-18 |
| T-20 | Implementar relatório `inserted/deduplicated/conflict/error` | 1h | T-19 |
| T-21 | Criar tool `sdlc_ingest_plan` no MCP | 1h | T-19 |

### Fase 4: HITL Estruturado (PROD-04)

| ID | Tarefa | Estimativa | Dependência |
|----|--------|------------|-------------|
| T-22 | Alinhar bloco `human_action_required` com DEC-039 | 30min | T-10 |
| T-23 | Atualizar `sdlc_run_task` para retornar HITL payload | 1h | T-22 |
| T-24 | Criar tool `sdlc_run_task` no MCP (com threat model) | 2h | T-22 |

### Fase 5: Hardening (PROD-05)

| ID | Tarefa | Estimativa | Dependência |
|----|--------|------------|-------------|
| T-25 | Criar `.agents/examples/mcp-client-config.json` | 30min | T-10 |
| T-26 | Atualizar `docs/50-manual-operacional-cli.md` | 30min | T-10 |
| T-27 | Validar permissões SQLite (0600) | 15min | T-10 |

---

## 5. Não-Objetivos

Este spec **NÃO** inclui:

- Aceite de valor PO (ato exclusivo do PO via `.agents/DECISIONS.md`)
- Autoaprovação de tarefas Classe C por agentes
- Polling bloqueante (`--wait-for-approval`) em stdio
- Multi-cliente simultâneo
- Executor `command` sem threat model aprovado
- CI/CD externo (GitHub Actions etc., por DEC-018)

---

## 6. Riscos e Mitigações

| Risco | Probabilidade | Impacto | Mitigação |
|-------|---------------|---------|-----------|
| Duplicar lógica de domínio no MCP | Média | Alto | Delegar para CLI existente (thin adapter) |
| Drift entre CLI e MCP | Média | Alto | Testes de contrato compartilhados |
| HITL mal interpretado por agentes | Baixa | Crítico | Skill explícita + exemplos claros |
| Stdout contaminado com logs | Alta | Médio | Logger em stderr desde T-01 |

---

## 7. Critérios de Aceite

### Gate de Entrada (DoR)

- [x] Baseline verificada (341 testes, 89.56% cobertura)
- [x] `make audit-g2` exit 0
- [x] Governança DEC-039 ratificada
- [ ] Aprovação Classe C para início da implementação

### Gate de Saída (DoD) — Por Fase

**Fase 1:**
- [ ] `make audit-g2` exit 0
- [ ] Testes de contrato MCP passando
- [ ] 4 tools read-only funcionais

**Fases 2-5:**
- Definir DoD específico após Fase 1 validada

---

## 8. Referências

- `#[[file:../.agents/DECISIONS.md]]` — Log de decisões Classe C
- `#[[file:../.agents/decisions/DEC-039-ratificacao-aprovacao-operacional-classe-c.md]]` — Contrato de aprovação operacional
- `#[[file:../docs/50-manual-operacional-cli.md]]` — Manual da CLI canônico
- `#[[file:../pyproject.toml]]` — Gates de qualidade (fail_under=80)
