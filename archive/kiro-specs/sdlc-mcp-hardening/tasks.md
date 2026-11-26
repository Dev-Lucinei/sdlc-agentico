# Tasks: Hardening e Configuração de Clientes MCP (PROD-05)

> **Status:** done (implementação concluída — aguarda aceite de valor PO, Classe C)
> **Criado:** 2026-11-24
> **Atualizado:** 2026-11-24 (PROD-05 concluída)
> **Fase:** PROD-05 — Hardening

---

## Progresso

| Métrica | Valor |
|---------|-------|
| Total de tarefas | 4 |
| Concluídas | 4 |
| Em progresso | 0 |
| Pendentes | 0 |
| Esforço total estimado (PERT) | ~0.75d |

---

## Critério de Pronto (DoR)

- DEC-041 registrada em `.agents/decisions/`
- PROD-01a concluída ✅
- `docs/50-manual-operacional-cli.md` existente ✅

---

## Phase 1: Hardening

> [!IMPORTANT]
> **BLOQUEIO HARD (T1):** DEC Classe C de kickoff registrada antes de qualquer mudança.

---

### Task 1 (T1): Registrar DEC Classe C e commit R3

**RF/US:** Pré-condição de governança
**Domínio:** Governance
**PERT:** O=0.1d P=0.2d M=0.3d **E≈0.20d**

**Implementation:**
- Criar `.agents/decisions/DEC-04X-hardening-mcp-prod-05.md` (número sequencial)
- Atualizar `.agents/DECISIONS.md`
- Commit R3: `chore(mcp): registro pre-implementacao prod-05-hardening (DEC-04X)`

---

### Task 2 (T2): Criar `.agents/examples/mcp-client-config.json`

**RF/US:** RF-001 / US-01
**Domínio:** Config/Docs
**PERT:** O=0.1d P=0.2d M=0.4d **E≈0.25d**

**Objective:** Arquivo de referência para configuração de clientes MCP locais.

**Implementation:**
- Criar `.agents/examples/mcp-client-config.json` (ver `design.md` §2.1)
- Cobrir: OpenCode, AGY CLI, formato genérico MCP
- Incluir variáveis de ambiente `SDLC_PROJECT_ROOT`, `SDLC_DB_PATH`
- Incluir nota de segurança (`chmod 0600`)

**Test:**
```bash
python3 -c "import json; json.load(open('.agents/examples/mcp-client-config.json')); print('JSON válido')"
```

---

### Task 3 (T3): Atualizar `docs/50-manual-operacional-cli.md`

**RF/US:** RF-002, RF-003, RF-004 / US-02, US-03, US-04
**Domínio:** Docs
**PERT:** O=0.2d P=0.4d M=0.6d **E≈0.40d**

**Objective:** Adicionar seção MCP ao manual operacional com invocação, tools, configuração e troubleshooting.

**Implementation:**
- Adicionar seção `## 8. Servidor MCP Local (PROD-01a)` ao manual (ver `design.md` §2.2)
- Subseção `Troubleshooting` com 5+ problemas comuns
- Manter status `condicional` no front matter — sem promoção
- Atualizar `docs/README.md` com data de atualização de `docs/50`

**Test:**
```bash
grep "sdlc_get_task_status\|sdlc_list_tasks\|sdlc_audit_task\|sdlc_get_metrics" \
  docs/50-manual-operacional-cli.md | wc -l
# → ≥ 4 (cada tool mencionada ao menos uma vez)
```

---

### Task 4 (T4): Commit de entrega e gate

**RF/US:** NFR-01..NFR-04
**Domínio:** Quality/Gate
**PERT:** O=0.1d P=0.1d M=0.2d **E≈0.13d**

**Objective:** Commitar artefatos e confirmar não-regressão.

**Implementation:**
- `make audit-g2` — confirmar exit 0
- `git add .agents/examples/mcp-client-config.json docs/50-manual-operacional-cli.md docs/README.md .agents/DECISIONS.md`
- `git commit -m "docs(mcp): adiciona config de clientes e atualiza manual operacional (PROD-05)"`

**Test:** `make audit-g2` exit 0; `git log --oneline -1` retorna commit de entrega

---

## Dependencies & Execution Waves

```mermaid
flowchart TD
    T1["T1 · DEC-04X + R3\n[BLOQUEIO HARD]"]
    T2["T2 · mcp-client-config.json"]
    T3["T3 · docs/50 atualizado"]
    T4["T4 · Commit + gate"]

    T1 --> T2
    T1 --> T3
    T2 --> T4
    T3 --> T4
```

| Wave | Tasks | Descrição | Esforço PERT |
|------|-------|-----------|--------------| 
| **Wave 0** | T1 | Governança: DEC + commit R3 | ~0.20d |
| **Wave 1** | T2, T3 | Config de cliente + manual (paralelo) | ~0.25d + ~0.40d |
| **Wave 2** | T4 | Commit de entrega + gate | ~0.13d |

---

## Definition of Done (DoD)

### Governança
- [x] DEC Classe C de kickoff PROD-05 registrada (DEC-041)
- [x] Índice `.agents/DECISIONS.md` atualizado
- [x] Commit R3 pré-implementação no `git log` (`bd4b3c4`)

### Funcional
- [x] `.agents/examples/mcp-client-config.json` existe com seção `mcpServers` para OpenCode/AGY/genérico
- [x] `docs/50-manual-operacional-cli.md` contém seção sobre servidor MCP com as 4 tools
- [x] Manual inclui troubleshooting com ≥ 4 problemas comuns (5 problemas)
- [x] Recomendação de `chmod 0600` documentada

### Qualidade
- [x] `.agents/examples/mcp-client-config.json` parseia como JSON válido
- [x] `docs/README.md` indexa docs/50 com data atualizada
- [x] `make audit-g2` exit 0 (não-regressão; 362 passed, 89.02%)
