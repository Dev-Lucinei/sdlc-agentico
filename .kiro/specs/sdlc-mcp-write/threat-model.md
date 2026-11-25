# Threat Model: PROD-04 (`sdlc_run_task` via MCP)

> **Status:** aprovado (DEC-043, Classe C, 2026-11-24)
> **Fase:** PROD-04 — Write MCP + Paridade Operacional

---

## 1. Ativos Protegidos e Fronteiras de Confiança

- **Banco SQLite (`tasks`, `events`):** Event Log SHA-256 append-only, integridade de cadeia e deduplicação (`idempotency_key`).
- **Governança Classe C (DEC-001 / DEC-039):** Separação estrita entre execução técnica (`done`/`blocked`), operacional (`completed`) e aceite de valor do PO (`approved`).
- **Host Local:** Sistema de arquivos e processos locais (nenhum subprocesso arbitrário exposto via MCP).

```mermaid
flowchart LR
    A["Cliente MCP / Agente IA"] -->|"JSON-RPC 2.0 (stdio)"| B["MCPServer\n(src/sdlc_mcp/server.py)"]
    B -->|"Boundary 1:\nSchema + Path (.db, sem '..')"| C["handle_run_task()\n(src/sdlc_mcp/tools/run_task.py)"]
    C -->|"Boundary 2:\nApenas executor=local"| D["run_task()\n(src/runner.py)"]
    D -->|"Autonomy A/B"| E["status: completed"]
    D -->|"Autonomy C"| F["status: blocked + HITL (DEC-039)"]
    F -->|"Boundary 3:\nCLI-only (Humano)"| G["python3 -m src.sdlc_cli approve-task"]
```

---

## 2. Matriz STRIDE e Controles Fail-Closed

| Categoria STRIDE | Ameaça | Controle Fail-Closed |
|---|---|---|
| **Spoofing / Elevation** | Agente tenta autoaprovar tarefa Classe C | `approve-task` **não existe** no MCP (CLI-only); `run_task()` bloqueia Classe C deterministicamente. |
| **Tampering (Command Injection)** | Cliente MCP tenta executar comando arbitrário | `executor="command"` **proibido** via MCP (rejeitado com `isError: true`); apenas `LocalDeterministicExecutor`. |
| **Tampering (Path Traversal)** | `db` aponta para `../../...` ou arquivo não-`.db` | Rejeitar `..` em `Path(db_path).parts` e exigir sufixo `.db`; sem default `/tmp/` hardcoded (SAST S108). |
| **Repudiation** | Execução sem trilha auditável | `src/runner.py` persiste eventos SHA-256 + `correlation_id` + `idempotency_key` (DEC-033). |
| **Information Disclosure** | Stack trace ou logs contaminando `stdout` | `stdout` exclusivo JSON-RPC 2.0; logs em `stderr`; erros semânticos retornam `isError: true`. |
| **Denial of Service** | Loop de retentativa em tarefa `blocked` | `task_idempotency_key` deduplica + `SKILL.md` proíbe retry em `blocked` sem aprovação humana. |

---

## 3. Decisões Ratificadas (DEC-043)

1. `sdlc_run_task` restrita a `executor="local"`; `executor="command"` permanece bloqueado no MCP.
2. `approve-task` permanece exclusivamente CLI-only.
3. `db_path` obrigatório, extensão `.db`, sem `..`.
4. Payload HITL canônico (DEC-039) anexado sempre que `task_status == "blocked"`.
5. `sdlc_replay_task` (read-only) incluída para paridade total de observabilidade com a CLI.
