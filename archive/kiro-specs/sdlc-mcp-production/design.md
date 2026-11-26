# Design: SDLC Agêntico em Produção para Agentes de IA

> **Status:** draft (consolidado)
> **Criado:** 2026-11-23
> **Atualizado:** 2026-11-24
> **Baseline:** 341 testes, 89.56% cobertura, commit `62f9b49`

---

## 1. Architecture Overview

O design segue o padrão **thin adapter**: o servidor MCP não implementa lógica de domínio nem acessa SQLite com SQL ad-hoc. Ele traduz mensagens JSON-RPC 2.0 sobre `stdio` e delega para as funções reais do core e da CLI existente.

```
┌─────────────────────────────────────────────────────────────┐
│                    Agentes de IA                             │
│  (OpenCode / AGY / Kiro / Cursor / Claude Code)             │
└──────────────┬──────────────────────────────────────────────┘
               │ JSON-RPC 2.0 (stdio)
               ▼
┌─────────────────────────────────────────────────────────────┐
│              Servidor MCP Local                              │
│  (src/sdlc_mcp/server.py & src/sdlc_mcp/protocol.py)        │
│                                                              │
│  • Handshake: initialize / notifications/initialized         │
│  • Dispatch: tools/list, tools/call                          │
│  • stdout: JSON-RPC 2.0 puro (uma resposta por linha)        │
│  • stderr: logs estruturados (logging → StreamHandler)       │
└──────────────┬──────────────────────────────────────────────┘
               │ Delegação (thin adapter)
               ▼
┌─────────────────────────────────────────────────────────────┐
│              Funções Core / CLI (src/sdlc_cli/)              │
│                                                              │
│  • _readonly.py: open_readonly(), get_task(), _list_tasks()  │
│  • audit_task.py: run_audit()                                │
│  • metrics.py: collect_metrics()                             │
└──────────────┬──────────────────────────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────────────────────────┐
│              Persistência (SQLite + Event Log SHA-256)       │
│  (src/persistence.py — PersistenceDB)                        │
└─────────────────────────────────────────────────────────────┘
```

### Diagrama de dependências de camada

```mermaid
graph TD
    A[Agente IA / Cliente MCP] -->|JSON-RPC 2.0 stdio| B[server.py]
    B --> C[protocol.py]
    B --> D[tools/status.py]
    B --> E[tools/list_tasks.py]
    B --> F[tools/audit.py]
    B --> G[tools/metrics.py]
    D --> H["src/sdlc_cli/_readonly.py :: get_task()"]
    E --> I["src/sdlc_cli/_readonly.py :: _list_tasks()"]
    F --> J["src/sdlc_cli/audit_task.py :: run_audit()"]
    G --> K["src/sdlc_cli/metrics.py :: collect_metrics()"]
    H --> L[(SQLite — read-only)]
    I --> L
    J --> L
    K --> L
    D --> M[HITL payload DEC-039]
    B -->|logs| N[stderr]
    B -->|JSON-RPC| O[stdout]
```

**Regra anti-gold-plating:** sem framework MCP externo, sem HTTP server, sem polling bloqueante, sem cache, sem DB novo, sem execução de comandos, sem `sdlc_run_task`.

---

## 2. MCP Protocol Contract (JSON-RPC 2.0)

### 2.1 Handshake (Lifecycle)

```json
// Passo 1: Cliente → Servidor
{
  "jsonrpc": "2.0",
  "id": 1,
  "method": "initialize",
  "params": {
    "protocolVersion": "2024-11-05",
    "capabilities": {},
    "clientInfo": { "name": "kiro-cli", "version": "1.0.0" }
  }
}

// Passo 2: Servidor → Cliente
{
  "jsonrpc": "2.0",
  "id": 1,
  "result": {
    "protocolVersion": "2024-11-05",
    "capabilities": { "tools": {} },
    "serverInfo": { "name": "sdlc-mcp", "version": "0.1.0" }
  }
}

// Passo 3: Cliente → Servidor (notification, sem id, sem resposta)
{
  "jsonrpc": "2.0",
  "method": "notifications/initialized"
}
```

### 2.2 Tools List

```json
// Cliente → Servidor
{ "jsonrpc": "2.0", "id": 2, "method": "tools/list" }

// Servidor → Cliente
{
  "jsonrpc": "2.0",
  "id": 2,
  "result": {
    "tools": [
      {
        "name": "sdlc_get_task_status",
        "description": "Consulta status detalhado de uma tarefa no SDLC Agêntico (inclui comando HITL se bloqueada)",
        "inputSchema": {
          "type": "object",
          "properties": {
            "task_id": { "type": "string", "description": "ID da tarefa a consultar" },
            "db": { "type": "string", "description": "Caminho do banco SQLite (opcional, default: /tmp/sdlc.db)" }
          },
          "required": ["task_id"]
        }
      },
      {
        "name": "sdlc_list_tasks",
        "description": "Lista tarefas persistidas no SQLite com filtros opcionais",
        "inputSchema": {
          "type": "object",
          "properties": {
            "status": {
              "type": "string",
              "enum": ["ready", "running", "completed", "blocked"],
              "description": "Filtrar por status"
            },
            "limit": { "type": "integer", "default": 50, "description": "Limite de resultados" },
            "db": { "type": "string", "description": "Caminho do banco SQLite" }
          }
        }
      },
      {
        "name": "sdlc_audit_task",
        "description": "Executa auditoria de 8 checks em uma tarefa (integridade SHA-256, rastreabilidade, aprovação operacional)",
        "inputSchema": {
          "type": "object",
          "properties": {
            "task_id": { "type": "string", "description": "ID da tarefa a auditar" },
            "db": { "type": "string", "description": "Caminho do banco SQLite" }
          },
          "required": ["task_id"]
        }
      },
      {
        "name": "sdlc_get_metrics",
        "description": "Retorna KPIs agregados do sistema (totals, outcomes, lead time)",
        "inputSchema": {
          "type": "object",
          "properties": {
            "db": { "type": "string", "description": "Caminho do banco SQLite" }
          }
        }
      }
    ]
  }
}
```

### 2.3 Tool Call — Formato de Resposta

Conforme a especificação do Model Context Protocol:

- **Sucesso de execução:** `result.content` com payload serializado em JSON.
- **Falha semântica** (task não encontrada, `verdict == NO_TASK`, DB inacessível): `result.content` com detalhe + `isError: true`.
- **Erros de protocolo/transporte:** campo `error` de nível superior com código JSON-RPC.

```json
// Sucesso
{
  "jsonrpc": "2.0",
  "id": 3,
  "result": {
    "content": [
      {
        "type": "text",
        "text": "{\"task_id\": \"task-demo-01\", \"status\": \"completed\", \"autonomy_class\": \"B\", \"created_at\": \"2026-11-23T10:30:00Z\", \"updated_at\": \"2026-11-23T10:35:00Z\"}"
      }
    ]
  }
}

// Falha semântica: task não encontrada
{
  "jsonrpc": "2.0",
  "id": 3,
  "result": {
    "content": [
      {
        "type": "text",
        "text": "{\"status\": \"blocked\", \"error\": \"Tarefa não encontrada: task-inexistente\", \"task_id\": \"task-inexistente\"}"
      }
    ],
    "isError": true
  }
}
```

### 2.4 Error Codes JSON-RPC (Nível de Protocolo)

| Code | Meaning | Quando usar |
|------|---------|-------------|
| -32700 | Parse error | JSON malformado na entrada (stdin) |
| -32600 | Invalid Request | Envelope sem `jsonrpc` ou `method` |
| -32601 | Method not found | Método desconhecido |
| -32602 | Invalid params | `tools/call` sem `name` ou parâmetro obrigatório ausente |
| -32603 | Internal error | Exceção não tratada no servidor |

---

## 3. HITL Payload (Human-in-the-Loop)

Quando uma tarefa está `blocked` (Classe C), `sdlc_get_task_status` anexa o bloco `human_action_required` conforme DEC-039.

```json
{
  "task_id": "task-classe-c",
  "status": "blocked",
  "autonomy_class": "C",
  "created_at": "2026-11-23T10:30:00Z",
  "human_action_required": {
    "approval_command": "python3 -m src.sdlc_cli approve-task --db /tmp/sdlc.db --task-id task-classe-c --decided-by <OPERADOR> --human-interaction-ref <REF> --evidence-ref <EVIDENCIA_SHA256> --action <complete|unblock>",
    "note": "Operational approval != PO value acceptance (DEC-039)",
    "required_fields": {
      "decided_by": "Nome/ID do operador humano que aprova",
      "human_interaction_ref": "Referência da interação humana (ex: sessao-revisao-2026-11-24)",
      "evidence_ref": "Hash SHA-256 ou URI de evidência verificável",
      "action": "complete (blocked → completed) ou unblock (blocked → ready)"
    }
  }
}
```

---

## 4. Implementation Strategy

### 4.1 Thin Adapter Pattern — Funções Reais de Delegação

O servidor MCP **não implementa lógica de domínio**. Delega diretamente para as funções reais existentes:

| Tool MCP | Módulo | Função real | Conexão | RF |
|----------|--------|-------------|---------|-----|
| `sdlc_get_task_status` | `src.sdlc_cli._readonly` | `get_task(conn, task_id)` | `open_readonly(db_path)` | RF-001, RF-002 |
| `sdlc_list_tasks` | `src.sdlc_cli._readonly` | `_list_tasks(conn, status, limit)` | `open_readonly(db_path)` | RF-003 |
| `sdlc_audit_task` | `src.sdlc_cli.audit_task` | `run_audit(task_id, db_path=db_path)` | gerenciada internamente | RF-004 |
| `sdlc_get_metrics` | `src.sdlc_cli.metrics` | `collect_metrics(db=db)` | `PersistenceDB(path=p); db.connect()` | RF suporte |

**Notas de implementação:**
- `open_readonly()`, `get_task()` e `_list_tasks()` estão em `src/sdlc_cli/_readonly.py`
- `run_audit()` retorna `(result_dict, exit_code)` — assinatura: `run_audit(task_id, db=None, db_path=None, replay=False)`
- `PersistenceDB` **não possui** parâmetro `readonly` no construtor — usar `PersistenceDB(path=p)` + `db.connect()` diretamente

### 4.2 stdout/stderr Separation

```python
import sys
import logging
import json

# Logs vão EXCLUSIVAMENTE para stderr
logger = logging.getLogger("sdlc_mcp")
handler = logging.StreamHandler(sys.stderr)
handler.setFormatter(logging.Formatter(
    '{"level": "%(levelname)s", "time": "%(asctime)s", "msg": "%(message)s"}'
))
logger.addHandler(handler)
logger.setLevel(logging.INFO)

# stdout reservado exclusivamente para JSON-RPC 2.0
def send_response(response: dict) -> None:
    payload = json.dumps(response, ensure_ascii=False)
    sys.stdout.write(payload + "\n")
    sys.stdout.flush()
```

Regra: **zero `print()` livre** em qualquer módulo de `src/sdlc_mcp/`.

### 4.3 Estrutura de Arquivos

```
src/sdlc_mcp/
├── __init__.py          # Versão 0.1.0 e metadados
├── __main__.py          # Entrypoint: python3 -m src.sdlc_mcp
├── server.py            # Loop stdin → dispatch → stdout; logger → stderr
├── protocol.py          # parse_message(), make_response(), make_error(), make_tool_result()
└── tools/
    ├── __init__.py      # Allowlist de tools e schemas de tools/list
    ├── status.py        # sdlc_get_task_status + HITL payload
    ├── list_tasks.py    # sdlc_list_tasks
    ├── audit.py         # sdlc_audit_task
    └── metrics.py       # sdlc_get_metrics
```

### 4.4 Test Strategy

| Tipo | Escopo | Ferramenta |
|------|--------|------------|
| Contrato MCP | Handshake, tools/list, tools/call, isError, HITL | `pytest` com mock de IO e banco temporário |
| Pureza de stream | Assert stdout = JSON linha a linha; stderr = logs | `pytest` capturando `subprocess.Popen` |
| Integração | MCP → CLI → SQLite com banco `:memory:` | `pytest` com fixture de banco real |
| Gate G2 | lint (ruff), typecheck (mypy), cobertura, SAST | `make audit-g2` |

---

## 5. Risks and Mitigations

| Risco | Probabilidade | Impacto | Mitigação |
|-------|---------------|---------|-----------|
| DEC-040 não registrada antes da implementação | Média | Alto | T1 bloqueia todas as demais (BLOQUEIO HARD) |
| Contaminação de stdout por logs/prints | Média | Alto | Logger apenas stderr desde T2; teste de pureza em T8/T9 |
| Drift entre HITL MCP e contrato DEC-039 | Média | Alto | RF-002 com critério canônico; teste verificando campos/nota |
| Duplicação de lógica de domínio no adapter | Média | Médio | Thin adapter obrigatório; tabela §4.1 com funções reais |
| Uso de `PersistenceDB(readonly=True)` inexistente | Baixa | Alto | Corrigido em §4.1; usar `PersistenceDB(path=p)` + `db.connect()` |
| Tool fora do escopo exposta em tools/list | Baixa | Alto | Allowlist explícita em `tools/__init__.py`; teste negativo |
| Cobertura abaixo de `fail_under` | Média | Médio | `make audit-g2` como gate final obrigatório |

---

## 6. References

- `#[[file:../.agents/DECISIONS.md]]` — Log de decisões Classe C
- `#[[file:../.agents/decisions/DEC-039-ratificacao-aprovacao-operacional-classe-c.md]]` — Contrato de aprovação operacional
- `#[[file:../src/sdlc_cli/_readonly.py]]` — Funções read-only reutilizadas
- `#[[file:../src/sdlc_cli/audit_task.py]]` — run_audit()
- `#[[file:../src/sdlc_cli/metrics.py]]` — collect_metrics()
- `#[[file:../src/persistence.py]]` — PersistenceDB (sem parâmetro readonly)
- `#[[file:../pyproject.toml]]` — Thresholds de qualidade (fail_under=80)
