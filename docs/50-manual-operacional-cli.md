---
title: "Manual Operacional da CLI — SDLC Agêntico Local"
date: "2026-11-23"
project: "sdlc-agentico"
source: "orquestrador / implementação CLI"
status: "condicional"
---

# Manual Operacional da CLI — `sdlc_cli`

> **Status:** `condicional` (draft operacional, alinhado à baseline técnica `master`).
> **Regra de Ouro (DEC-001 / DEC-038):** A execução de comandos CLI ou conclusão de tarefas (`done/completed`) **não** constitui aceite de valor do PO (`approved`). A aprovação operacional de tarefas Classe C via CLI é ato de continuidade técnica e **não** promove status de produto sem decisão registrada em `.agents/DECISIONS.md`.

Este documento descreve os subcomandos operacionais disponíveis no entrypoint CLI:
`python3 -m sdlc_cli <subcomando> [opções]`

---

## 1. Visão Geral dos Subcomandos

| Subcomando | Propósito | Modo | Exit Codes Notáveis |
|---|---|---|---|
| `run-task` | Executa uma tarefa determinística local via runner com auditoria | Escrita / Dry-run | 0 (done), 1 (blocked/erro), 10 (args inválidos) |
| `approve-task` | Registra aprovação operacional humana para tarefa Classe C bloqueada | Escrita | 0 (ok/dedupe), 10 (args), 11 (não achada), 12 (conflito status), 13 (conflito dedupe) |
| `audit-task` | Audita uma tarefa ponta-a-ponta (integridade de cadeia SHA-256 e 8 checks) | Read-only | 0 (PASS), 6 (FAIL / violações) |
| `status` | Consulta o status detalhado de uma tarefa no SQLite | Read-only | 0 (sucesso) |
| `list` | Lista tarefas persistidas no SQLite com filtros opcionais | Read-only | 0 (sucesso) |
| `replay` | Exibe a timeline cronológica dos eventos de uma tarefa | Read-only | 0 (sucesso) |
| `metrics` | Agrega e reporta KPIs locais observáveis a partir do banco SQLite | Read-only | 0 (sucesso) |

---

## 2. Fluxos Operacionais Típicos

### Fluxo A: Tarefa Autônoma Local (Classe A ou B)
Para tarefas de rotina (Classe A ou B) que podem ser executadas deterministicamente:

```bash
# 1. Executa a tarefa persistindo eventos no SQLite
python3 -m sdlc_cli run-task \
  --description "Executar suíte rápida de testes unitários" \
  --autonomy-class B \
  --db /tmp/sdlc.db \
  --json

# 2. Audita a execução e valida integridade dos eventos
python3 -m sdlc_cli audit-task \
  --db /tmp/sdlc.db \
  --task-id <TASK_ID>

# 3. Consulta a timeline de eventos da tarefa
python3 -m sdlc_cli replay \
  --db /tmp/sdlc.db \
  --task-id <TASK_ID>
```

---

### Fluxo B: Tarefa Sensível com Revisão Operacional Classe C
Tarefas com classe de autonomia C bloqueiam deterministicamente, aguardando aprovação operacional explícita do operador humano:

```bash
# 1. Dispara a tarefa Classe C (retorna status 'blocked')
python3 -m sdlc_cli run-task \
  --description "Migração ou alteração sensível de schema" \
  --autonomy-class C \
  --db /tmp/sdlc.db

# 2. Operador humano inspeciona o bloqueio e emite aprovação operacional
python3 -m sdlc_cli approve-task \
  --db /tmp/sdlc.db \
  --task-id <TASK_ID> \
  --decided-by "Lucinei (Mantenedor)" \
  --interaction-ref "revisão em terminal 2026-11-23" \
  --evidence "sha256:d41d8cd98f00b204e9800998ecf8427e" \
  --action complete

# 3. Executa a auditoria ponta-a-ponta (Check 7 valida rastreabilidade da aprovação)
python3 -m sdlc_cli audit-task \
  --db /tmp/sdlc.db \
  --task-id <TASK_ID>
```

---

### Fluxo C: Execução de Comando via Whitelist (`CommandExecutor`)
Para executar comandos locais específicos de forma segura:

```bash
python3 -m sdlc_cli run-task \
  --description "Verificação de versão do Python no ambiente" \
  --executor command \
  --whitelist-json '[["python3", "--version"]]' \
  --command-json '["python3", "--version"]' \
  --db /tmp/sdlc.db
```

> **Atenção:** Qualquer comando que não conste exatamente na `--whitelist-json` será bloqueado deterministicamente sem side-effects e sem invocação de shell (`shell=False`).

---

## 3. Servidor MCP Local (`sdlc-mcp`)

> **Fases:** PROD-01a (DEC-040) / PROD-02 & PROD-05 (DEC-041) / PROD-03 (DEC-042) / PROD-04 (DEC-043) — 7 ferramentas via JSON-RPC 2.0 / `stdio`.

### Invocação

```bash
# Iniciar o servidor MCP (stdin/stdout ficam reservados exclusivamente para JSON-RPC 2.0)
python3 -m src.sdlc_mcp [--db /caminho/sdlc.db]
```

### Handshake obrigatório (spec `2024-11-05`)

```text
Cliente  → {"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{}}}
Servidor → {"jsonrpc":"2.0","id":1,"result":{"protocolVersion":"2024-11-05","capabilities":{"tools":{}},"serverInfo":{"name":"sdlc-mcp","version":"0.1.0"}}}
Cliente  → {"jsonrpc":"2.0","method":"notifications/initialized"}
```

### Ferramentas disponíveis

| Tool | Obrigatórios | Opcionais |
|---|---|---|
| `sdlc_get_task_status` | `task_id` | `db` |
| `sdlc_list_tasks` | — | `status`, `limit`, `db` |
| `sdlc_audit_task` | `task_id` | `db` |
| `sdlc_replay_task` | `task_id` | `db` |
| `sdlc_get_metrics` | — | `db` |
| `sdlc_ingest_plan` | `tasks` | `db` |
| `sdlc_run_task` | `description` | `autonomy_class`, `db`, `task_id`, `correlation_id`, `task_idempotency_key` |

### Configuração de clientes e permissões SQLite

- Ver `.agents/examples/mcp-client-config.json` para templates de configuração (OpenCode, AGY CLI e genérico).
- Ver a skill agêntica `.agents/skills/sdlc-operator/SKILL.md` (PROD-02) para regras de operação por agentes.
- **Permissões recomendadas do banco SQLite:** restringir leitura/escrita apenas ao operador dono do arquivo:

```bash
chmod 0600 /caminho/para/sdlc.db
stat -c "%a %n" /caminho/para/sdlc.db
# → 600 /caminho/para/sdlc.db
```

### Regra de Ouro

Aprovação operacional via MCP (`human_action_required`) **NÃO** equivale a aceite de valor do PO (`approved`). Ver DEC-039 e `.agents/DECISIONS.md`.

### Troubleshooting MCP

| Sintoma | Causa provável | Solução |
|---|---|---|
| Servidor não inicia | Python 3.12 ausente ou `src/sdlc_mcp` fora do `PYTHONPATH` | Verificar `python3 --version` ≥ 3.12 e definir `cwd`/`PYTHONPATH` para a raiz do repo |
| JSON inválido na resposta | Contaminação de `stdout` por logs ou `print()` | Garantir que nenhum `print()` foi adicionado em `src/sdlc_mcp/`; logs vão apenas para `stderr` |
| `{"error":{"code":-32601}}` | Método ou ferramenta desconhecida | Verificar nome (`initialize`, `tools/list`, `tools/call`) e que a tool pertence às 4 read-only |
| Banco não encontrado | `--db` não informado ou caminho inexistente | Passar `--db` na inicialização/chamada ou criar o banco antes via `run-task` |
| `isError: true` na resposta da tool | Erro semântico (`task_id` inexistente ou DB inacessível) | Ler o JSON em `result.content[0].text` para detalhes do erro |

---

## 5. Runbook SQLite — Manutenção e Integridade do Banco

> **Status:** `condicional` (complemento operacional, DEC-045/T13).

### 5.1 Localização do banco

O banco SQLite (`*.db`) é passado via `--db <caminho>` em todos os subcomandos.
Não existe banco padrão global — cada pipeline define seu path explicitamente.

```bash
# Exemplo de uso com path explícito
python3 -m sdlc_cli run-task --description "Tarefa X" --db /tmp/sdlc.db
python3 -m sdlc_cli status --db /tmp/sdlc.db --task-id <TASK_ID>
```

### 5.2 WAL e concorrência

O banco é configurado automaticamente em toda conexão com:

| PRAGMA | Valor | Efeito |
|--------|-------|--------|
| `journal_mode` | `WAL` | Leituras concorrentes sem bloquear escritas |
| `busy_timeout` | `5000` ms | Retry automático em lock contention (5 s) |
| `foreign_keys` | `ON` | Integridade referencial obrigatória |

### 5.3 Backup e restore

```bash
# Backup via CLI SQLite (modo online, WAL-safe)
sqlite3 /caminho/sdlc.db ".backup /caminho/sdlc-backup.db"

# Restore via script Python (valida integridade antes de copiar)
python3 -c "
from src.persistence import restore_backup
restore_backup('/caminho/sdlc-backup.db', '/caminho/sdlc-novo.db', overwrite=False)
print('Restore concluído.')
"
```

> **Nota:** `restore_backup()` valida `PRAGMA integrity_check` **e** a cadeia SHA-256
> antes de copiar. Se a cadeia estiver inválida, levanta `PersistenceIntegrityError`
> sem copiar nada.

### 5.4 Verificação de integridade

```bash
# Verificar integridade estrutural do SQLite
sqlite3 /caminho/sdlc.db "PRAGMA integrity_check"
# Resultado esperado: ok

# Verificar cadeia de eventos e metadados via audit-task (Check 2)
python3 -m sdlc_cli audit-task --db /caminho/sdlc.db --task-id <TASK_ID>
# "chain_integrity": {"pass": true}

# Ou via MCP (sdlc_audit_task tool)
# {"schema_version": "1.0", "verdict": "PASS", ...}
```

### 5.5 Checklist operacional

| Situação | Ação |
|----------|------|
| Banco corrompido | `restore_backup()` a partir do último backup válido |
| Banco cresceu muito | `sqlite3 <db> VACUUM` (apenas fora de operação com WAL fechado) |
| WAL não aplicado | `sqlite3 <db> "PRAGMA wal_checkpoint(FULL)"` |
| Tarefa travada em `blocked` | `python3 -m sdlc_cli approve-task ... --action unblock` |
| Auditoria falhou em `chain_integrity` | Revisar eventos com `replay`; restaurar backup se necessário |
| Banco inacessível via MCP | Verificar permissão (`chmod 0600 <db>`), path e extensão `.db` |

### 5.6 Segurança de path (MCP)

O servidor MCP rejeita automaticamente caminhos de banco inseguros via `validate_db_path()` (DEC-045/T3):

- **Bloqueado:** caminhos com `..` (path traversal)
- **Bloqueado:** extensões diferentes de `.db`
- **Permitido:** caminhos absolutos com extensão `.db`

```json
// Exemplo de erro de segurança MCP
{"status": "blocked", "error": "Path traversal ('..') não permitido"}
```
