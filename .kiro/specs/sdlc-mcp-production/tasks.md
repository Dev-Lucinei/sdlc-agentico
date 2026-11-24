# Tasks: SDLC Agêntico em Produção para Agentes de IA

> **Status:** done (implementação concluída — aguarda aceite de valor PO, Classe C)
> **Criado:** 2026-11-23
> **Atualizado:** 2026-11-24 (Wave 7: fechamento DoD)
> **Fase:** PROD-01a — Thin Slice MCP Read-Only

---

## Progresso

> Esta tabela é derivada dos checkboxes do DoD. Em caso de divergência, os checkboxes são a fonte da verdade.

| Métrica | Valor |
|---------|-------|
| Total de tarefas | 10 |
| Concluídas | 10 |
| Em progresso | 0 |
| Pendentes | 0 |
| Esforço total estimado (PERT) | ~9.3 dias |

---

## Critério de Pronto (DoR) — válido para toda tarefa

Antes de iniciar qualquer tarefa:
- Possui RF/US rastreável e critério de aceite verificável
- Dependências e decisão Classe C aplicável identificadas (DEC-040 quando aplicável)
- Sem implementação fora do escopo permitido; thin adapter/delegação explícita
- Cobertura ≥ `fail_under` lido de `pyproject.toml` prevista para o módulo (não assumir número fixo)
- Execução técnica não implica `completed` operacional nem `approved` de valor PO

---

## Phase 1: Thin Slice MCP Read-Only (PROD-01a)

---

### Task 1 (T1): Registrar DEC-040 e commit R3 pré-implementação

**RF/US:** Pré-condição de governança (DEC-001, DEC-039)
**Domínio:** Governance
**PERT:** O=0.5d P=0.5d M=1.0d **E≈0.76d**

**Objective:** Formalizar a decisão Classe C de início de PROD-01a. Nenhum código é escrito antes deste commit ser aprovado pelo Mantenedor.

**Implementation:**
- Criar `.agents/decisions/DEC-040-servidor-mcp-read-only.md` com:
  - Contexto: baseline 341 testes / 89.56% / commit `62f9b49`
  - Decisão: implementar thin slice read-only PROD-01a
  - Escopo: 4 tools read-only; sem `run_task`/`ingest_plan`
  - Critérios de aceite: DoD deste tasks.md
  - Evidência: commit R3 (este commit)
- Atualizar índice `.agents/DECISIONS.md` com entrada DEC-040
- Atualizar `docs/00-painel-gerencial-consolidado.md` §0 e regenerar `.agents/schemas/painel-status.json`
- Realizar commit R3: `docs(decisions): registrar DEC-040 kickoff PROD-01a servidor MCP read-only`

**Test:** `grep "DEC-040" .agents/DECISIONS.md` retorna linha com status registrado; commit R3 no `git log`

**Demo:**
```bash
cat .agents/decisions/DEC-040-servidor-mcp-read-only.md
git log --oneline -1
# → docs(decisions): registrar DEC-040 kickoff PROD-01a servidor MCP read-only
```

> **BLOQUEIO HARD:** Tasks T2–T10 não iniciam antes de DEC-040 registrada e aprovada pelo Mantenedor.

---

### Task 2 (T2): Criar estrutura do módulo `src/sdlc_mcp/`

**RF/US:** RF-005, RF-006
**Domínio:** Core
**PERT:** O=0.5d P=1.0d M=1.5d **E≈1.30d**

**Objective:** Montar o esqueleto do pacote Python 3.12 puro com separação stdout/stderr desde o primeiro arquivo.

**Implementation:**
- `src/sdlc_mcp/__init__.py` — versão `0.1.0`, metadados
- `src/sdlc_mcp/__main__.py` — entrypoint `python3 -m src.sdlc_mcp`
- `src/sdlc_mcp/protocol.py` — funções:
  - `parse_message(line: str) -> dict`
  - `make_response(id, result: dict) -> dict`
  - `make_error(id, code: int, message: str, data=None) -> dict`
  - `make_tool_result(content: str, is_error: bool = False) -> dict`
  - Constantes: `PARSE_ERROR=-32700`, `INVALID_REQUEST=-32600`, `METHOD_NOT_FOUND=-32601`, `INVALID_PARAMS=-32602`, `INTERNAL_ERROR=-32603`
- `src/sdlc_mcp/server.py` — loop `while True: line = sys.stdin.readline()`; logger configurado exclusivamente em `sys.stderr`; zero `print()` livre
- `src/sdlc_mcp/tools/__init__.py` — placeholder de registro de tools

**Test:** `python3 -c "import src.sdlc_mcp; print(src.sdlc_mcp.__version__)"` retorna `0.1.0` sem erro

**Demo:**
```bash
python3 -m src.sdlc_mcp --help
```

---

### Task 3 (T3): Implementar handshake MCP e `tools/list`

**RF/US:** RF-005, RF-006
**Domínio:** API/Protocol
**PERT:** O=0.5d P=1.0d M=1.5d **E≈1.30d**

**Objective:** Protocolo MCP funcional do handshake até a descoberta de ferramentas.

**Implementation:**
- Handler `initialize`: valida `protocolVersion == "2024-11-05"`, responde com `capabilities: {tools: {}}` e `serverInfo: {name: "sdlc-mcp", version: "0.1.0"}`
- Handler `notifications/initialized`: descarta silenciosamente (sem resposta)
- Handler `tools/list`: retorna array com as 4 tools e seus `inputSchema` (ver `design.md` §2.2)
- Método desconhecido → `-32601 Method not found`
- JSON malformado → `-32700 Parse error`
- Envelope sem `jsonrpc`/`method` → `-32600 Invalid Request`

**Test:**
```bash
echo '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{}}}' \
  | python3 -m src.sdlc_mcp
# → {"jsonrpc":"2.0","id":1,"result":{"protocolVersion":"2024-11-05","capabilities":{"tools":{}},"serverInfo":{"name":"sdlc-mcp","version":"0.1.0"}}}
```

**Demo:** `tools/list` retorna exatamente 4 tools; `sdlc_run_task` não aparece na lista.

---

### Task 4 (T4): Implementar `sdlc_get_task_status` com HITL

**RF/US:** RF-001, RF-002 / US-01, US-05
**Domínio:** Core/API
**PERT:** O=0.5d P=1.0d M=2.0d **E≈1.41d**

**Objective:** Adapter read-only para consulta de tarefa com handoff estruturado quando `blocked`.

**Implementation:**
- `src/sdlc_mcp/tools/status.py`
- Validar `task_id` (obrigatório); ausência → `-32602 Invalid params`
- `db` opcional, default `/tmp/sdlc.db` `[LACUNA: confirmar path com TL]`
- Consultar via:
  ```python
  from src.sdlc_cli._readonly import open_readonly, get_task
  conn = open_readonly(db_path)
  task = get_task(conn, task_id)
  ```
- Task não encontrada (`task is None`) → `make_tool_result(..., is_error=True)` com payload `{"status": "blocked", "error": "Tarefa não encontrada: <id>", "task_id": "<id>"}`
- DB inacessível → `make_tool_result(..., is_error=True)` com detalhe do erro
- Task com `status == "blocked"` → incluir bloco `human_action_required` (ver `design.md` §3)

**Test:**
```python
def test_get_task_status_not_found():
    response = call_tool("sdlc_get_task_status", {"task_id": "nao-existe"})
    assert response["result"]["isError"] is True

def test_get_task_status_blocked_has_hitl():
    payload = get_tool_payload(call_tool("sdlc_get_task_status", {"task_id": blocked_id}))
    assert "human_action_required" in payload
    assert payload["human_action_required"]["note"] == "Operational approval != PO value acceptance (DEC-039)"
```

**Demo:** Task existente → campos completos; task `blocked` → HITL com comando canônico; task inexistente → `isError: true`.

---

### Task 5 (T5): Implementar payload HITL DEC-039

**RF/US:** RF-002 / US-05
**Domínio:** Core/Security
**PERT:** O=0.5d P=0.8d M=1.5d **E≈1.24d**

**Objective:** Garantir que o bloco `human_action_required` segue o contrato canônico DEC-039 de forma isolada e testável.

**Implementation:**
- Extrair a construção do payload para função dedicada em `tools/status.py`:
  ```python
  def build_hitl_payload(task_id: str, db_path: str) -> dict:
      return {
          "approval_command": f"python3 -m src.sdlc_cli approve-task --db {db_path} --task-id {task_id} --decided-by <OPERADOR> --human-interaction-ref <REF> --evidence-ref <EVIDENCIA_SHA256> --action <complete|unblock>",
          "note": "Operational approval != PO value acceptance (DEC-039)",
          "required_fields": {
              "decided_by": "Nome/ID do operador humano que aprova",
              "human_interaction_ref": "Referência da interação humana",
              "evidence_ref": "Hash SHA-256 ou URI de evidência verificável",
              "action": "complete (blocked → completed) ou unblock (blocked → ready)"
          }
      }
  ```
- Testar isoladamente (sem depender do server loop)

**Test:**
```python
def test_hitl_payload_note_exact():
    payload = build_hitl_payload("task-x", "/tmp/sdlc.db")
    assert payload["note"] == "Operational approval != PO value acceptance (DEC-039)"
    assert "--decided-by" in payload["approval_command"]
    assert "--human-interaction-ref" in payload["approval_command"]
    assert "--evidence-ref" in payload["approval_command"]
    assert "--action" in payload["approval_command"]
```

**Demo:** Payload gerado com todos os campos DEC-039; nota canônica presente.

---

### Task 6 (T6): Implementar mapeamento de erros de protocolo e pureza stdout/stderr

**RF/US:** RF-005
**Domínio:** Core/Protocol
**PERT:** O=0.5d P=0.8d M=1.5d **E≈1.24d**

**Objective:** Nenhum log contamina o stream JSON-RPC; exceções não tratadas viram erros de protocolo.

**Implementation:**
- Auditar `src/sdlc_mcp/` por `print()` solto — zero permitido
- Logger raiz do pacote com único handler `StreamHandler(sys.stderr)`
- Loop de `server.py` captura toda exceção não tratada → emite `-32603 Internal error` em stdout + traceback em stderr
- Validar mapeamento completo: `-32700`, `-32600`, `-32601`, `-32602`, `-32603`
- Documentar em `src/sdlc_mcp/README.md`: "stdout = JSON-RPC 2.0 exclusivo; stderr = logs"

**Test:**
```python
def test_stdout_purity_on_valid_input():
    stdout, _ = run_server_with_input(HANDSHAKE_SEQUENCE)
    for line in stdout.strip().split("\n"):
        json.loads(line)  # não lança exceção

def test_internal_error_to_stdout():
    stdout, _ = run_server_with_input(TRIGGER_INTERNAL_ERROR)
    response = json.loads(stdout.strip())
    assert response["error"]["code"] == -32603
```

**Demo:** Toda saída de `stdout` parseia como JSON válido; logs aparecem apenas em `stderr`.

---

### Task 7 (T7): Implementar `sdlc_list_tasks`

**RF/US:** RF-003 / US-02
**Domínio:** Core/API
**PERT:** O=0.5d P=0.8d M=1.5d **E≈1.24d**

**Objective:** Adapter read-only para listagem de tarefas com filtros opcionais.

**Implementation:**
- `src/sdlc_mcp/tools/list_tasks.py`
- Validar `status` (opcional, enum `ready/running/completed/blocked`), `limit` (opcional, inteiro ≥ 0, default 50), `db`
- `limit < 0` → `-32602 Invalid params`
- Consultar via:
  ```python
  from src.sdlc_cli._readonly import open_readonly
  from src.sdlc_cli._readonly import list_tasks as _list_tasks
  conn = open_readonly(db_path)
  tasks = _list_tasks(conn, status=status, limit=limit)
  ```
- Retornar `{"status": "ok", "count": len(tasks), "tasks": tasks, "filters": {"status": status, "limit": limit}}`

**Test:**
```python
def test_list_tasks_filter_by_status():
    payload = get_tool_payload(call_tool("sdlc_list_tasks", {"status": "completed", "limit": 5}))
    assert all(t["status"] == "completed" for t in payload["tasks"])
    assert len(payload["tasks"]) <= 5

def test_list_tasks_invalid_limit():
    response = call_tool("sdlc_list_tasks", {"limit": -1})
    assert response["error"]["code"] == -32602
```

**Demo:** Listar com e sem filtros; filtro inválido retorna erro de protocolo.

---

### Task 8 (T8): Implementar `sdlc_audit_task` e `sdlc_get_metrics`

**RF/US:** RF-004 / US-03; RF suporte / US-04
**Domínio:** Core/API
**PERT (audit):** O=0.5d P=1.0d M=1.5d **E≈1.30d** | **PERT (metrics):** O=0.5d P=1.0d M=2.0d **E≈1.41d**

**Objective:** Adapters read-only para auditoria de integridade e KPIs do sistema.

**Implementation — `sdlc_audit_task`:**
- `src/sdlc_mcp/tools/audit.py`
- Validar `task_id` (obrigatório); ausência → `-32602`
- `db` opcional
- Invocar:
  ```python
  from src.sdlc_cli.audit_task import run_audit
  result, exit_code = run_audit(task_id, db_path=db_path)
  ```
- `verdict == "NO_TASK"` → `make_tool_result(..., is_error=True)`
- `verdict in ("PASS", "FAIL", "INCOMPLETE")` → `make_tool_result(..., is_error=False)` (resultado válido)

**Implementation — `sdlc_get_metrics`:**
- `src/sdlc_mcp/tools/metrics.py`
- `db` opcional, default `/tmp/sdlc.db`
- Instanciar e conectar:
  ```python
  from pathlib import Path
  from src.persistence import PersistenceDB
  from src.sdlc_cli.metrics import collect_metrics

  db = PersistenceDB(path=Path(db_path))
  db.connect()
  try:
      result = collect_metrics(db=db)
  finally:
      db.close()
  ```
  > **Nota:** `PersistenceDB` **não possui** parâmetro `readonly=True`; usar `PersistenceDB(path=p)` diretamente.
- DB inacessível → `make_tool_result(..., is_error=True)`

**Test:**
```python
def test_audit_task_returns_8_checks():
    payload = get_tool_payload(call_tool("sdlc_audit_task", {"task_id": valid_id}))
    assert len(payload["checks"]) == 8
    assert payload["verdict"] in ("PASS", "FAIL", "INCOMPLETE")

def test_audit_task_not_found_is_error():
    response = call_tool("sdlc_audit_task", {"task_id": "nao-existe"})
    assert response["result"]["isError"] is True

def test_get_metrics_structure():
    payload = get_tool_payload(call_tool("sdlc_get_metrics", {}))
    assert "totals" in payload
    assert "outcomes" in payload
    assert payload["schema_name"] == "sdlc.metrics.local"
```

**Demo:** Task válida → veredito com 8 checks; task inexistente → `isError: true`; métricas → `totals`, `outcomes`, `lead_time_ms`.

---

### Task 9 (T9): Suíte de testes de contrato MCP (`tests/test_mcp_contract.py`)

**RF/US:** RF-001..RF-006 (cobertura end-to-end)
**Domínio:** Tests
**PERT:** O=0.5d P=1.0d M=1.5d **E≈1.30d**

**Objective:** Cobertura end-to-end do protocolo MCP integrando as 4 tools com banco de testes.

**Implementation:**
- Criar `tests/test_mcp_contract.py`
- Fixtures: banco temporário com tasks em estados variados (ready, blocked, completed); banco `:memory:`
- Cobrir:
  - Handshake completo (`initialize` → `notifications/initialized` → `tools/list`)
  - `tools/list` retorna exatamente 4 tools; `sdlc_run_task` **ausente**
  - Cada tool: sucesso, parâmetro inválido (`-32602`) e erro semântico (`isError: true`)
  - HITL: task `blocked` → `human_action_required` com todos os campos DEC-039 e nota canônica
  - Pureza de streams: assert linha a linha em stdout

**Test:** `pytest tests/test_mcp_contract.py -v` — 100% verde

**Demo:**
```bash
pytest tests/test_mcp_contract.py -v
# 15+ passed
```

---

### Task 10 (T10): Validar gate `make audit-g2`

**RF/US:** NFR-02, NFR-03
**Domínio:** Quality/Gate
**PERT:** O=0.3d P=0.5d M=1.0d **E≈0.72d**

**Objective:** Nenhuma regressão; gates de qualidade do projeto respeitados para o módulo novo.

**Implementation:**
- Executar `make audit-g2`; corrigir em ordem: Ruff → Mypy → Cobertura → SAST
- Mypy: anotar todos os parâmetros e retornos em `src/sdlc_mcp/`; sem `Any` não justificado
- Cobertura: cobertura global ≥ `fail_under` lido de `pyproject.toml` (valor vigente: 80); módulo `sdlc_mcp` não pode puxar para baixo
- SAST `ruff --select S`: documentar falsos positivos se necessário

**Test:** `make audit-g2` exit 0

**Demo:**
```bash
make audit-g2
# audit-g2: G2 concluído (lint+typecheck+testes verdes; cobertura >= 80; SAST S limpo/documentado).
```

---

### Task 11 (T11): Fechamento formal do DoD de PROD-01a (Wave 7)

**RF/US:** NFR-01..NFR-03 (completude da fase)
**Domínio:** Governance/Docs
**PERT:** O=0.1d P=0.2d M=0.5d **E≈0.25d**

**Objective:** Atualizar o spec com o estado real de execução; criar walkthrough para o Mantenedor; confirmar não-regressão final.

**Implementation:**
- Atualizar `tasks.md`: status `done`, tabela de progresso (10/10 concluídas), DoD checkboxes `[x]`, adicionar Wave 7 na tabela de waves
- Criar/atualizar walkthrough em `brain/<session>/walkthrough.md`
- Confirmar `make audit-g2` exit 0 (não-regressão)
- Commit de fechamento: `docs(mcp): atualiza DoD do tasks.md marcando PROD-01a como concluida (Wave 7: Task 11)`

**Test:** `git log --oneline -1` retorna o commit de fechamento

**Demo:**
```bash
grep "Status" .kiro/specs/sdlc-mcp-production/tasks.md
# → Status: done (implementação concluída — aguarda aceite de valor PO, Classe C)
make audit-g2 && echo "GATE: OK"
```

> **Nota de governança:** "done" aqui refere-se à execução técnica. Aceite de valor PO e status operacional `completed` requerem aprovação explícita Classe C (DEC-030 et al.).

---

## Dependencies & Execution Waves

```mermaid
flowchart TD
    T1["T1 · Kickoff DEC-040 & R3\n[BLOQUEIO HARD]"]
    T2["T2 · Esqueleto src/sdlc_mcp/"]
    T3["T3 · Handshake + tools/list"]
    T4["T4 · sdlc_get_task_status"]
    T5["T5 · HITL payload DEC-039"]
    T6["T6 · Erros protocolo + pureza streams"]
    T7["T7 · sdlc_list_tasks"]
    T8["T8 · sdlc_audit_task + sdlc_get_metrics"]
    T9["T9 · Testes de contrato"]
    T10["T10 · Gate audit-g2"]

    T1 -->|"aprovação Classe C"| T2
    T2 --> T3
    T3 --> T4
    T3 --> T7
    T3 --> T8
    T4 --> T5
    T4 --> T6
    T5 --> T9
    T6 --> T9
    T7 --> T9
    T8 --> T9
    T9 --> T10
```

| Wave | Tasks | Descrição | Esforço PERT |
|------|-------|-----------|--------------|
| **Wave 0** | T1 | Governança: DEC-040 registrada e commit R3 | ~0.76d |
| **Wave 1** | T2 | Esqueleto do pacote e protocolo | ~1.30d |
| **Wave 2** | T3 | Handshake MCP e `tools/list` | ~1.30d |
| **Wave 3** | T4, T7, T8 | 4 adapters read-only (paralelo) | ~1.41–1.30d |
| **Wave 4** | T5, T6 | HITL payload + pureza de streams | ~1.24d cada |
| **Wave 5** | T9 | Suíte de testes de contrato | ~1.30d |
| **Wave 6** | T10 | Gate `make audit-g2` | ~0.72d |
| **Wave 7** | T11 | Fechamento DoD: walkthrough + status do spec | ~0.25d |

---

## Definition of Done (DoD)

### Governança
- [x] DEC-040 registrada em `.agents/decisions/`
- [x] Índice `.agents/DECISIONS.md` atualizado com entrada DEC-040
- [x] Commit R3 pré-implementação no `git log`
- [x] Aprovação Classe C do Mantenedor registrada (DEC-040, 2026-11-24)

### Funcional
- [x] Handshake MCP funcional (`initialize` / `notifications/initialized`)
- [x] `tools/list` retorna exatamente 4 tools com `inputSchema` válido; `sdlc_run_task` ausente
- [x] `sdlc_get_task_status` delega para `get_task()` via `open_readonly()` e retorna campos corretos
- [x] `sdlc_get_task_status` com task `blocked` retorna `human_action_required` canônico (DEC-039)
- [x] `sdlc_list_tasks` delega para `_list_tasks()` via `open_readonly()` e aplica filtros
- [x] `sdlc_audit_task` delega para `run_audit()` e retorna veredito com 8 checks
- [x] `sdlc_get_metrics` delega para `collect_metrics()` via `PersistenceDB(path=p)` + `db.connect()`

### Protocolo e Streams
- [x] Erros semânticos retornam `result.isError: true` (não `error` JSON-RPC)
- [x] Erros de protocolo retornam `error` JSON-RPC com código correto (`-32700/600/601/602/603`)
- [x] `stdout` contém exclusivamente JSON-RPC 2.0 (uma resposta por linha)
- [x] `stderr` contém logs estruturados; zero `print()` livre em `src/sdlc_mcp/`

### Qualidade
- [x] `pytest tests/test_mcp_contract.py` verde (21 testes)
- [x] Cobertura global ≥ `fail_under` de `pyproject.toml` (89.02% ≥ 80%; evidência: Wave 6)
- [x] `make audit-g2` exit 0 (evidência: Wave 6, commit `12a3da9`)

---

## Riscos do Backlog

| Risco | Tarefa(s) | Mitigação |
|-------|-----------|-----------|
| DEC-040 não registrada antes de implementação | T1, T2 | T1 bloqueia início; exigir evidência em `.agents/DECISIONS.md` antes de T2 |
| Contaminação de stdout quebra clientes MCP | T2, T6, T9 | Logger apenas stderr; teste de stream assertion em T9 |
| Contrato HITL diverge de DEC-039 | T5, T9 | Teste de contrato valida comando canônico, campos e nota |
| Adapter duplica lógica de domínio | T4, T7, T8 | Delegação obrigatória para CLI/core; `design.md` §4.1 como referência |
| Exposição acidental de tool fora de escopo | T3, T9 | `tools/__init__.py` allowlist explícita; teste negativo |

---

## Lacunas

- `[LACUNA]` Classificação de `sdlc_get_metrics` como Must-have vs Should-have pende de decisão Classe C do Mantenedor.
- `[LACUNA]` Path default `db` (`/tmp/sdlc.db` vs configuração do projeto) a confirmar pelo TL antes da Wave 3.
- `[LACUNA]` DEC-040 não registrada no momento da consolidação deste spec — verificar antes de T2.

---

## References

- `#[[file:requirements.md]]` — Requisitos, MoSCoW e user stories
- `#[[file:design.md]]` — Arquitetura, contrato MCP e funções reais de delegação
- `#[[file:../.agents/DECISIONS.md]]` — Log de decisões Classe C
- `#[[file:../src/sdlc_cli/_readonly.py]]` — Funções reais: open_readonly, get_task, _list_tasks
- `#[[file:../src/sdlc_cli/audit_task.py]]` — run_audit()
- `#[[file:../src/sdlc_cli/metrics.py]]` — collect_metrics()
- `#[[file:../src/persistence.py]]` — PersistenceDB (sem parâmetro readonly)
