# Design: Skill Agêntica SDLC Operator (PROD-02)

> **Status:** draft
> **Criado:** 2026-11-24
> **Atualizado:** 2026-11-24
> **Fase:** PROD-02 — Skill Agêntica

---

## 1. Architecture Overview

PROD-02 não produz código Python. Produz um único artefato: `.agents/skills/sdlc-operator/SKILL.md`.

```
.agents/
└── skills/
    └── sdlc-operator/          ← PROD-02 cria este diretório
        └── SKILL.md            ← instruções operacionais para agentes
```

**Padrão de skill (derivado do ecossistema AGY):**
- Front matter YAML com `name`, `description`
- Corpo em Markdown com seções: objetivo, invocação, tools, governança, exemplos

---

## 2. Estrutura do SKILL.md

### 2.1 Front Matter

```yaml
---
name: sdlc-operator
description: >
  Instruções para operar o servidor MCP do SDLC Agêntico local.
  Permite consultar status, listar tarefas, auditar e obter métricas
  via protocolo MCP (JSON-RPC 2.0 / stdio). Use quando precisar interagir
  com o sistema de tarefas do SDLC Agêntico.
---
```

### 2.2 Seções Obrigatórias

| Seção | Conteúdo |
|-------|----------|
| `## Objetivo` | O que o servidor MCP faz; quando usar esta skill |
| `## Invocação` | Comando de início + handshake MCP |
| `## Ferramentas Disponíveis` | 4 tools com parâmetros e exemplos |
| `## Governança — PROIBIDO / OBRIGATÓRIO` | Regras de Classe C, HITL, distinção `done`≠`approved` |
| `## Interpretação do HITL` | O que fazer quando `human_action_required` aparece |
| `## Exemplos Completos` | 3+ exemplos de chamada/resposta |
| `## Glossário` | Estados e semântica do sistema |

---

## 3. Conteúdo Detalhado de Cada Seção

### 3.1 Invocação

```bash
# Iniciar servidor (pipe de stdin/stdout)
python3 -m src.sdlc_mcp [--db /caminho/para/sdlc.db]

# Handshake obrigatório (3 passos):
# 1. Cliente → initialize (com protocolVersion: "2024-11-05")
# 2. Servidor → result com capabilities e serverInfo
# 3. Cliente → notifications/initialized (sem resposta esperada)
# Após handshake: tools/list e tools/call estão disponíveis
```

### 3.2 Ferramentas Disponíveis

Todas as 4 tools são **read-only** nesta fase. Derivadas de `src/sdlc_mcp/tools/__init__.py`:

| Tool | Obrigatórios | Opcionais |
|------|-------------|-----------|
| `sdlc_get_task_status` | `task_id: string` | `db: string` |
| `sdlc_list_tasks` | — | `status: enum`, `limit: int`, `db: string` |
| `sdlc_audit_task` | `task_id: string` | `db: string` |
| `sdlc_get_metrics` | — | `db: string` |

### 3.3 Semântica de Erros

```
result.isError: true  → erro semântico (task não encontrada, DB inacessível)
error.code: -32XXX    → erro de protocolo (JSON inválido, método desconhecido)
```

### 3.4 Protocolo HITL

Quando `sdlc_get_task_status` retorna uma task `blocked`:

```json
{
  "status": "blocked",
  "human_action_required": {
    "approval_command": "python3 -m src.sdlc_cli approve-task ...",
    "note": "Operational approval != PO value acceptance (DEC-039)",
    "required_fields": { ... }
  }
}
```

**Ação do agente:**
1. Extrair `human_action_required.approval_command`
2. Apresentar ao operador humano **sem modificar**
3. Aguardar confirmação do operador antes de continuar
4. Nunca executar `approve-task` automaticamente

### 3.5 Regras de Governança

```
PROIBIDO:
- Executar approve-task de forma autônoma (mesmo em Classe A/B)
- Inferir "tarefa aprovada" a partir de status "done" ou "completed"
- Chamar sdlc_run_task (tool não existe em PROD-01a)
- Retentar uma tarefa "blocked" sem intervenção humana

OBRIGATÓRIO:
- Apresentar approval_command ao operador sem modificação
- Aguardar confirmação humana para tarefas Classe C
- Distinguir: done (execução) ≠ completed (operacional) ≠ approved (valor PO)
```

---

## 4. Teste de Consistência

Antes do commit, verificar que a skill não contradiz o código:

```bash
# Verificar que as 4 tools documentadas existem no código
python3 -c "from src.sdlc_mcp.tools import READONLY_TOOLS_SCHEMAS; \
  names = [t['name'] for t in READONLY_TOOLS_SCHEMAS]; \
  print(names)"
# → ['sdlc_get_task_status', 'sdlc_list_tasks', 'sdlc_audit_task', 'sdlc_get_metrics']

# Verificar que o handshake documentado funciona
printf '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2024-11-05"}}\n' \
  | python3 -m src.sdlc_mcp | python3 -c "import sys,json; d=json.load(sys.stdin); assert d['result']['protocolVersion']=='2024-11-05'"
```

---

## References

- `#[[file:../../src/sdlc_mcp/tools/__init__.py]]` — 4 tools e schemas (fonte de verdade)
- `#[[file:../../src/sdlc_mcp/tools/status.py]]` — HITL payload gerado
- `#[[file:../../.agents/decisions/DEC-039-...]]` — Contrato HITL canônico
