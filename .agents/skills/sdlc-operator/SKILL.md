---
name: sdlc-operator
description: >
  Instruções para operar o servidor MCP do SDLC Agêntico local.
  Permite consultar status, listar tarefas, auditar e obter métricas
  via protocolo MCP (JSON-RPC 2.0 / stdio). Use quando precisar interagir
  com o sistema de tarefas do SDLC Agêntico.
---

# Skill: SDLC Operator (`sdlc-mcp`)

## Objetivo

Esta skill orienta agentes de IA a interagirem com segurança com o servidor MCP local do **SDLC Agêntico** (`src/sdlc_mcp/`), entregando observabilidade read-only (PROD-01a, DEC-040) e respeitando estritamente a governança do projeto (DEC-001, DEC-039).

Use esta skill sempre que precisar:
- Consultar o status e metadados de uma tarefa no SQLite do SDLC;
- Listar tarefas filtradas por status (`ready`, `running`, `completed`, `blocked`);
- Auditar uma tarefa ponta a ponta (8 quality checks + integridade SHA-256);
- Coletar métricas/KPIs locais observáveis;
- Tratar um bloqueio Classe C (HITL) e repassar o comando canônico ao operador humano.

---

## Invocação e Handshake MCP

### Comando do servidor

```bash
python3 -m src.sdlc_mcp [--db /caminho/para/sdlc.db]
```

**Regra de streams:**
- `stdout` é **exclusivamente** JSON-RPC 2.0 (uma resposta JSON por linha).
- `stderr` é usado **exclusivamente** para logs estruturados e diagnósticos.

### Sequência de handshake (spec `2024-11-05`)

1. **Cliente envia `initialize`:**
```json
{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{}}}
```
2. **Servidor responde com `capabilities` e `serverInfo`:**
```json
{"jsonrpc":"2.0","id":1,"result":{"protocolVersion":"2024-11-05","capabilities":{"tools":{}},"serverInfo":{"name":"sdlc-mcp","version":"0.1.0"}}}
```
3. **Cliente envia `notifications/initialized`** (notificação sem `id`, sem resposta esperada):
```json
{"jsonrpc":"2.0","method":"notifications/initialized"}
```
4. Após o handshake, chame `tools/list` e `tools/call`.

---

## Ferramentas Disponíveis (7 Tools MCP)

| Ferramenta | Modo | Parâmetros obrigatórios | Parâmetros opcionais | Delegação CLI/core |
|---|---|---|---|---|
| `sdlc_get_task_status` | Read-only | `task_id` (`string`) | `db` (`string`) | `status.get_task` via `open_readonly` |
| `sdlc_list_tasks` | Read-only | — | `status`, `limit` (default `50`), `db` | `list_tasks._list_tasks` via `open_readonly` |
| `sdlc_audit_task` | Read-only | `task_id` (`string`) | `db` (`string`) | `audit_task.run_audit` |
| `sdlc_replay_task` | Read-only | `task_id` (`string`) | `db` (`string`) | `list_events_for_task` via `open_readonly` |
| `sdlc_get_metrics` | Read-only | — | `db` (`string`) | `metrics.collect_metrics` via `PersistenceDB` |
| `sdlc_ingest_plan` | Write (insert-only) | `tasks` (`array` 1..500) | `db` (`string`) | `ingest.ingest_plan` (DEC-033/042) |
| `sdlc_run_task` | Write (`executor=local`) | `description` (`string`) | `autonomy_class`, `db`, `task_id`, `correlation_id`, `task_idempotency_key` | `runner.run_task` (DEC-043) |

### Semântica de erros

- **Erro semântico da ferramenta** (ex.: tarefa não encontrada, banco inacessível): retorna `result` com `"isError": true` e detalhe em `content[0].text`.
- **Erro de protocolo JSON-RPC**: retorna objeto `"error"` no topo com código:
  - `-32700`: Parse error (JSON inválido)
  - `-32600`: Invalid Request (envelope inválido)
  - `-32601`: Method not found (método ou ferramenta desconhecida)
  - `-32602`: Invalid params (parâmetros obrigatórios ausentes ou inválidos)
  - `-32603`: Internal error (falha interna inesperada)

---

## Governança — PROIBIDO / OBRIGATÓRIO

### PROIBIDO

- **PROIBIDO** executar `approve-task` de forma autônoma (mesmo quando parecer óbvio ou para tarefas A/B/C). Aprovação operacional Classe C é ato exclusivamente humano.
- **PROIBIDO** inferir `"approved"` (aceite de valor do PO) a partir de `"done"` ou `"completed"`. Execução $\neq$ operacional $\neq$ aceite de valor (DEC-001, DEC-039).
- **PROIBIDO** chamar `approve-task` de forma autônoma (permanece CLI-only para operador humano; não existe no MCP).
- **PROIBIDO** tentar usar `executor="command"` em `sdlc_run_task` via MCP (bloqueado pelo Threat Model DEC-043).
- **PROIBIDO** retentar em loop uma tarefa com `status == "blocked"` sem intervenção humana.

### OBRIGATÓRIO

- **OBRIGATÓRIO** extrair `human_action_required.approval_command` sem modificações quando uma tarefa estiver `blocked`.
- **OBRIGATÓRIO** apresentar o comando e os campos obrigatórios ao operador humano e aguardar confirmação antes de prosseguir.
- **OBRIGATÓRIO** informar um `db` válido (via argumento `db` da tool ou `--db` na inicialização do servidor).

---

## Interpretação do HITL (`human_action_required`)

Quando `sdlc_get_task_status` retorna uma tarefa no estado `blocked`, o JSON em `result.content[0].text` contém o bloco `human_action_required` (contrato DEC-039):

1. **Extrair** `human_action_required.approval_command` (inicia com `python3 -m src.sdlc_cli approve-task ...`).
2. **Apresentar ao operador humano** exatamente como recebido, junto com `required_fields` (`decided_by`, `human_interaction_ref`, `evidence_ref`, `action`) e a nota `"Operational approval != PO value acceptance (DEC-039)"`.
3. **Aguardar** o operador executar a aprovação no terminal e confirmar antes de reconsultar status ou auditar.

---

## Exemplos Completos

### Exemplo 1: `sdlc_get_task_status` (tarefa `blocked` com HITL)

**Requisição:**
```json
{"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"sdlc_get_task_status","arguments":{"task_id":"task-c-01","db":"/tmp/sdlc.db"}}}
```

**Resposta (sucesso MCP com payload HITL):**
```json
{
  "jsonrpc": "2.0",
  "id": 2,
  "result": {
    "content": [
      {
        "type": "text",
        "text": "{\"task_id\": \"task-c-01\", \"status\": \"blocked\", \"human_action_required\": {\"approval_command\": \"python3 -m src.sdlc_cli approve-task --db /tmp/sdlc.db --task-id task-c-01 --decided-by <OPERADOR> --human-interaction-ref <REF> --evidence-ref <SHA256> --action <complete|unblock>\", \"note\": \"Operational approval != PO value acceptance (DEC-039)\", \"required_fields\": {\"decided_by\": \"Nome/ID do operador humano que aprova\", \"human_interaction_ref\": \"Referencia da interacao humana (ex: sessao-revisao)\", \"evidence_ref\": \"Hash SHA-256 ou URI de evidencia verificavel\", \"action\": \"complete (blocked -> completed) ou unblock (blocked -> ready)\"}}}"
      }
    ],
    "isError": false
  }
}
```

### Exemplo 2: `sdlc_list_tasks` com filtros

**Requisição:**
```json
{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"sdlc_list_tasks","arguments":{"status":"blocked","limit":10,"db":"/tmp/sdlc.db"}}}
```

**Resposta:**
```json
{
  "jsonrpc": "2.0",
  "id": 3,
  "result": {
    "content": [
      {
        "type": "text",
        "text": "{\"status\": \"ok\", \"count\": 1, \"tasks\": [{\"task_id\": \"task-c-01\", \"status\": \"blocked\"}], \"filters\": {\"status\": \"blocked\", \"limit\": 10}}"
      }
    ],
    "isError": false
  }
}
```

### Exemplo 3: Erro semântico (`isError: true` — tarefa inexistente)

**Requisição:**
```json
{"jsonrpc":"2.0","id":4,"method":"tools/call","params":{"name":"sdlc_get_task_status","arguments":{"task_id":"nao-existe","db":"/tmp/sdlc.db"}}}
```

**Resposta:**
```json
{
  "jsonrpc": "2.0",
  "id": 4,
  "result": {
    "content": [
      {
        "type": "text",
        "text": "{\"status\": \"blocked\", \"error\": \"Tarefa nao encontrada: nao-existe\", \"task_id\": \"nao-existe\"}"
      }
    ],
    "isError": true
  }
}
```

### Exemplo 4: `sdlc_audit_task` e `sdlc_get_metrics`

```json
{"jsonrpc":"2.0","id":5,"method":"tools/call","params":{"name":"sdlc_audit_task","arguments":{"task_id":"task-c-01","db":"/tmp/sdlc.db"}}}
{"jsonrpc":"2.0","id":6,"method":"tools/call","params":{"name":"sdlc_get_metrics","arguments":{"db":"/tmp/sdlc.db"}}}
```

---

## Glossário de Estados (Semântica Não Intercambiável)

| Estado / Camada | Significado | Quem define |
|---|---|---|
| `done` / `blocked` / `partial` | Resultado técnico de execução do runner/subagente | Runner / Subagente |
| `completed` | Estado operacional no SQLite (após execução ou `approve-task --action complete`) | Runner (A/B) ou Operador humano (C) |
| `approved` | Aceite de **valor de produto** | **Exclusivo do PO/Mantenedor** em `.agents/DECISIONS.md` |
