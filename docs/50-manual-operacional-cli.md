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
