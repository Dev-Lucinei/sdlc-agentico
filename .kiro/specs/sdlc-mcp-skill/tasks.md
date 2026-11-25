# Tasks: Skill Agêntica SDLC Operator (PROD-02)

> **Status:** done (implementação concluída — aguarda aceite de valor PO, Classe C)
> **Criado:** 2026-11-24
> **Atualizado:** 2026-11-24 (PROD-02 concluída)
> **Fase:** PROD-02 — Skill Agêntica

---

## Progresso

> Esta tabela é derivada dos checkboxes do DoD. Em caso de divergência, os checkboxes são a fonte da verdade.

| Métrica | Valor |
|---------|-------|
| Total de tarefas | 5 |
| Concluídas | 5 |
| Em progresso | 0 |
| Pendentes | 0 |
| Esforço total estimado (PERT) | ~1.0d |

---

## Critério de Pronto (DoR)

- DEC-041 registrada em `.agents/decisions/`
- PROD-01a concluída (servidores MCP com 4 tools ativas) ✅
- Sem implementação de código Python

---

## Phase 1: Skill Agêntica SDLC Operator

> [!IMPORTANT]
> **BLOQUEIO HARD (T1):** Registrar DEC-041 e commit R3 antes de qualquer criação de arquivo.

---

### Task 1 (T1): Registrar DEC-041 e commit R3 pré-implementação

**RF/US:** Pré-condição de governança (DEC-001)
**Domínio:** Governance
**PERT:** O=0.2d P=0.3d M=0.5d **E≈0.37d**

**Objective:** Formalizar a decisão Classe C de início de PROD-02.

**Implementation:**
- Criar `.agents/decisions/DEC-041-skill-agentica-sdlc-operator.md` com:
  - Contexto: baseline 362 testes / 89.02% / commit `5f7146d`
  - Decisão: implementar skill agêntica PROD-02
  - Escopo: apenas `SKILL.md`; sem código Python
  - Critérios de aceite: DoD deste tasks.md
- Atualizar índice `.agents/DECISIONS.md` com entrada DEC-041
- Realizar commit R3: `chore(mcp): registro pre-implementacao prod-02-skill-agentica (DEC-041)`

**Test:** `grep "DEC-041" .agents/DECISIONS.md` retorna linha com status registrado

---

### Task 2 (T2): Criar estrutura do diretório da skill

**RF/US:** RF-001
**Domínio:** Docs/Skill
**PERT:** O=0.1d P=0.2d M=0.3d **E≈0.20d**

**Objective:** Criar o diretório `.agents/skills/sdlc-operator/` com `SKILL.md` esqueleto.

**Implementation:**
- `mkdir -p .agents/skills/sdlc-operator/`
- Criar `.agents/skills/sdlc-operator/SKILL.md` com front matter YAML e seções vazias

**Test:** `ls .agents/skills/sdlc-operator/SKILL.md` retorna o arquivo

---

### Task 3 (T3): Preencher seções de invocação, tools e exemplos

**RF/US:** RF-001, RF-002, RF-005
**Domínio:** Docs/Skill
**PERT:** O=0.2d P=0.4d M=0.6d **E≈0.40d**

**Objective:** Documentar invocação do servidor, as 4 tools com parâmetros e 3+ exemplos de chamada/resposta.

**Implementation:**
- Seção `## Invocação` com comando e handshake
- Seção `## Ferramentas Disponíveis` com tabela e exemplo JSON-RPC por tool
- Seção `## Exemplos Completos` com: `sdlc_get_task_status` (sucesso e blocked), `sdlc_list_tasks`, `isError: true`

**Test (consistência):**
```bash
python3 -c "
from src.sdlc_mcp.tools import READONLY_TOOLS_SCHEMAS
names = {t['name'] for t in READONLY_TOOLS_SCHEMAS}
skill = open('.agents/skills/sdlc-operator/SKILL.md').read()
for n in names:
    assert n in skill, f'Tool {n} ausente na skill'
print('OK: todas as tools documentadas')
"
```

---

### Task 4 (T4): Preencher seções de governança e HITL

**RF/US:** RF-003, RF-004
**Domínio:** Docs/Skill/Governance
**PERT:** O=0.1d P=0.2d M=0.4d **E≈0.25d**

**Objective:** Documentar regras PROIBIDO/OBRIGATÓRIO e protocolo de handoff HITL.

**Implementation:**
- Seção `## Governança — PROIBIDO / OBRIGATÓRIO` com lista explícita
- Seção `## Interpretação do HITL` com protocolo de 3 passos
- Seção `## Glossário` com `done`/`completed`/`approved`

**Test:** `grep "PROIBIDO" .agents/skills/sdlc-operator/SKILL.md` retorna pelo menos 3 itens

---

### Task 5 (T5): Commit de entrega e verificação final

**RF/US:** NFR-01..NFR-04
**Domínio:** Quality/Gate
**PERT:** O=0.1d P=0.2d M=0.3d **E≈0.20d**

**Objective:** Commitar a skill e verificar que `make audit-g2` continua verde (não-regressão).

**Implementation:**
- `make audit-g2` — confirmar exit 0
- `git add .agents/skills/ .agents/DECISIONS.md`
- `git commit -m "feat(mcp): adiciona skill agentica sdlc-operator (PROD-02)"`

**Test:** `make audit-g2` exit 0; `git log --oneline -1` retorna commit de entrega

**Demo:**
```bash
head -20 .agents/skills/sdlc-operator/SKILL.md
make audit-g2 && echo "GATE: OK"
```

---

## Dependencies & Execution Waves

```mermaid
flowchart TD
    T1["T1 · DEC-041 + R3\n[BLOQUEIO HARD]"]
    T2["T2 · Estrutura diretório"]
    T3["T3 · Invocação + tools + exemplos"]
    T4["T4 · Governança + HITL"]
    T5["T5 · Commit + gate"]

    T1 -->|"aprovação Classe C"| T2
    T2 --> T3
    T2 --> T4
    T3 --> T5
    T4 --> T5
```

| Wave | Tasks | Descrição | Esforço PERT |
|------|-------|-----------|--------------| 
| **Wave 0** | T1 | Governança: DEC-041 + commit R3 | ~0.37d |
| **Wave 1** | T2 | Estrutura do diretório da skill | ~0.20d |
| **Wave 2** | T3, T4 | Conteúdo completo (paralelo) | ~0.40d + ~0.25d |
| **Wave 3** | T5 | Commit de entrega + gate | ~0.20d |

---

## Definition of Done (DoD)

### Governança
- [x] DEC-041 registrada em `.agents/decisions/`
- [x] Índice `.agents/DECISIONS.md` atualizado com entrada DEC-041
- [x] Commit R3 pré-implementação no `git log` (`bd4b3c4`)

### Funcional
- [x] `.agents/skills/sdlc-operator/SKILL.md` existe com front matter YAML
- [x] Skill documenta invocação e handshake MCP
- [x] Skill lista as 4 tools com parâmetros e exemplos
- [x] Skill contém seção PROIBIDO/OBRIGATÓRIO alinhada a DEC-001 e DEC-039
- [x] Skill descreve protocolo de handoff HITL (3 passos)
- [x] Pelo menos 3 exemplos completos de chamada/resposta (4 exemplos)

### Consistência
- [x] Nenhuma tool documentada que não exista em `src/sdlc_mcp/tools/__init__.py`
- [x] Handshake documentado coincide com implementação real

### Qualidade
- [x] `make audit-g2` exit 0 (não-regressão; 362 passed, 89.02%)

---

## Lacunas

- `[LACUNA]` Formato canônico do SKILL.md para o ecossistema AGY — inferir de builtin skills; confirmar com Mantenedor se necessário.
