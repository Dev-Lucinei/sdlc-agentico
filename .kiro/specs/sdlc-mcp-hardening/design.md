# Design: Hardening e Configuração de Clientes MCP (PROD-05)

> **Status:** draft
> **Criado:** 2026-11-24
> **Atualizado:** 2026-11-24
> **Fase:** PROD-05 — Hardening

---

## 1. Architecture Overview

PROD-05 é puramente documental e de configuração. Nenhum código Python novo.

```
Artefatos criados/modificados:
.agents/examples/
└── mcp-client-config.json          ← NOVO

docs/
└── 50-manual-operacional-cli.md    ← MODIFY (nova seção MCP)
```

---

## 2. Configuração de Clientes MCP

### 2.1 Arquivo `.agents/examples/mcp-client-config.json`

```json
{
  "_comment": "Configuração de referência do servidor sdlc-mcp para clientes MCP locais.",
  "_nota_governanca": "Operational approval via MCP != PO value acceptance (DEC-039). Ver AGENTS.md.",
  "mcpServers": {
    "sdlc-mcp": {
      "_descricao": "Servidor MCP local do SDLC Agêntico (PROD-01a, 4 tools read-only)",
      "command": "python3",
      "args": [
        "-m", "src.sdlc_mcp",
        "--db", "${SDLC_DB_PATH:-/tmp/sdlc.db}"
      ],
      "cwd": "${SDLC_PROJECT_ROOT}",
      "env": {
        "PYTHONPATH": "${SDLC_PROJECT_ROOT}"
      }
    }
  },
  "_exemplos_por_cliente": {
    "opencode": {
      "_arquivo": "~/.opencode/config.json ou $OPENCODE_CONFIG",
      "_formato": "Copiar o bloco 'mcpServers' acima para o arquivo de config do OpenCode"
    },
    "agy_cli": {
      "_arquivo": "~/.gemini/antigravity-cli/config.json (ou equivalente)",
      "_formato": "Copiar o bloco 'mcpServers' acima para o arquivo de config do AGY"
    },
    "generico": {
      "_descricao": "Qualquer cliente compatível com MCP 2024-11-05 stdio",
      "_requisito": "O cliente deve suportar transporte stdio (stdin/stdout JSON-RPC 2.0)"
    }
  },
  "_variaveis": {
    "SDLC_PROJECT_ROOT": "Caminho absoluto para /home/<usuario>/projetos/sdlc-agentico",
    "SDLC_DB_PATH": "Caminho absoluto para o banco SQLite (ex: /home/<usuario>/.local/sdlc/sdlc.db)"
  },
  "_seguranca": {
    "permissoes_db": "chmod 0600 $SDLC_DB_PATH  # proteger banco de outros usuários",
    "sem_auth": "O servidor MCP stdio não implementa autenticação; confie apenas no processo local"
  }
}
```

### 2.2 Seção MCP em `docs/50-manual-operacional-cli.md`

Adicionar após a seção existente de subcomandos:

```markdown
---

## N. Servidor MCP Local (`sdlc-mcp`)

> **Fase:** PROD-01a (DEC-040) — 4 ferramentas read-only via JSON-RPC 2.0 / stdio.

### Invocação

```bash
# Iniciar o servidor MCP (stdin/stdout ficam reservados para o protocolo)
python3 -m src.sdlc_mcp [--db /caminho/sdlc.db]
```

### Handshake obrigatório

```
Cliente → {"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2024-11-05"}}
Servidor → {"jsonrpc":"2.0","id":1,"result":{"protocolVersion":"2024-11-05","capabilities":{"tools":{}},"serverInfo":{"name":"sdlc-mcp","version":"0.1.0"}}}
Cliente → {"jsonrpc":"2.0","method":"notifications/initialized"}
```

### Ferramentas disponíveis

| Tool | Obrigatórios | Opcionais |
|------|-------------|-----------|
| `sdlc_get_task_status` | `task_id` | `db` |
| `sdlc_list_tasks` | — | `status`, `limit`, `db` |
| `sdlc_audit_task` | `task_id` | `db` |
| `sdlc_get_metrics` | — | `db` |

### Configuração de clientes

Ver `.agents/examples/mcp-client-config.json` para templates de configuração.

### Regra de Ouro

Aprovação operacional via MCP (`human_action_required`) **NÃO** equivale a aceite de valor do PO.
Ver DEC-039 e Skill agêntica (`.agents/skills/sdlc-operator/SKILL.md` — PROD-02).

### Troubleshooting

| Sintoma | Causa provável | Solução |
|---------|---------------|---------|
| Servidor não inicia | Python 3.12 ausente ou `src/sdlc_mcp` não encontrado | Verificar `python3 --version` ≥ 3.12 e `PYTHONPATH` |
| JSON inválido na resposta | Contaminação de stdout por logs | Verificar que nenhum `print()` foi adicionado em `src/sdlc_mcp/` |
| `{"error":{"code":-32601}}` | Método desconhecido | Verificar nome do método (`tools/list`, `tools/call`, `initialize`) |
| Banco não encontrado | `--db` aponta para caminho incorreto ou banco não criado | Rodar `run-task` primeiro para criar o banco |
| `isError: true` na resposta de tool | Erro semântico (task não existe, DB corrompido) | Ver campo `content[0].text` para detalhe |
```

---

## 3. Verificação de Permissões SQLite

Recomendação documentada (não automatizada nesta fase):

```bash
# Verificar permissões do banco
ls -la /caminho/para/sdlc.db

# Corrigir para apenas o dono ter acesso
chmod 0600 /caminho/para/sdlc.db

# Verificar que apenas o usuário atual pode ler/escrever
stat -c "%a %n" /caminho/para/sdlc.db
# → 600 /caminho/para/sdlc.db
```

---

## References

- `#[[file:../../src/sdlc_mcp/server.py]]` — Entrypoint e argparse
- `#[[file:../../docs/50-manual-operacional-cli.md]]` — Manual a modificar
- `#[[file:../../.agents/examples/]]` — Exemplos existentes
