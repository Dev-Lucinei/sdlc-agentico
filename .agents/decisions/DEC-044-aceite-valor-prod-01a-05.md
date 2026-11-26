---
title: "DEC-044 — Aceite de valor PO: PROD-01a, PROD-02, PROD-03, PROD-04, PROD-05"
date: "2026-11-25"
project: "sdlc-agentico"
source: "Mantenedor Lucinei (PO/PM) — sessão Antigravity 2026-11-24/25"
status: "vigente (Classe C)"
dec_id: "DEC-044"
classe: "C"
decided_by: "Lucinei (Mantenedor/PO)"
human_interaction_ref: "sessão Antigravity 2026-11-24 → /plan aprovado...inicie a implementação"
superseded_by: "—"
---

# DEC-044 — Aceite de valor PO: PROD-01a, PROD-02, PROD-03, PROD-04, PROD-05

**Classe de autonomia desta elaboração:** Registro documental de decisão Classe C tomada pelo
Mantenedor humano Lucinei em sessão Antigravity (2026-11-24 → 2026-11-25).

> **Regra de ouro (DEC-001):** Execução ≠ completed ≠ approved. Este registro formaliza o aceite
> de valor PO, ato exclusivo do Mantenedor/PO (Lucinei), explicitado via aprovação humana de plano
> (`/plan aprovado...inicie a implementação`) em sessão interativa.

---

## 1. Decisão

**O Mantenedor/PO (Lucinei)** aceita formalmente o valor entregue pelas seguintes fases de produção,
após implementação técnica concluída e gates `make audit-g2` exit 0 (379 testes, 88,61%):

| Fase | Incremento | Descrição | Commit de evidência |
|---|---|---|---|
| **PROD-01a** | Servidor MCP stdio read-only | 4 tools: `sdlc_get_task_status`, `sdlc_list_tasks`, `sdlc_audit_task`, `sdlc_get_metrics`; separação de streams; handoff HITL alinhado a DEC-039 | `5f7146d` |
| **PROD-02** | Skill Agêntica `sdlc-operator` | `.agents/skills/sdlc-operator/SKILL.md`; skill de operação do servidor MCP para agentes IA | `da54ad5` |
| **PROD-03** | Ingestão em lote `ingest-plan` | Schema `sdlc.ingest.plan.v1`, `src/ingest.py`, CLI `ingest-plan`, tool MCP `sdlc_ingest_plan`; limite 500 tasks; `conflict` explícito | `b5b1a1e` |
| **PROD-04** | `sdlc_run_task` + `sdlc_replay_task` | Sob threat model STRIDE aprovado (DEC-043); `executor=local` restrito; `db_path` validado; HITL DEC-039 obrigatório em Classe C | `db90f1c` |
| **PROD-05** | Hardening MCP + documentação | `.agents/examples/mcp-client-config.json`; seção MCP em `docs/50-manual-operacional-cli.md` | `7bc8c94` |

**Gate final verificado antes deste aceite:**
- `make audit-g2` exit 0: 379 testes passando, cobertura 88,61% (≥ `fail_under=80` lido de `pyproject.toml`)
- `mypy` 39 arquivos ok, 0 erros
- `ruff --select S src/` 0 findings críticos

---

## 2. Escopo do aceite

### ✅ Incluído neste aceite de valor

- PROD-01a: servidor MCP local read-only operacional.
- PROD-02: skill agêntica `sdlc-operator` para agentes IA.
- PROD-03: ingestão em lote com schema versionado.
- PROD-04: execução local de tarefas com guardrails STRIDE.
- PROD-05: hardening e documentação operacional MCP.
- 7 tools MCP ativas: `sdlc_ingest_plan`, `sdlc_run_task`, `sdlc_get_task_status`, `sdlc_list_tasks`, `sdlc_audit_task`, `sdlc_replay_task`, `sdlc_get_metrics`.

### ❌ Explicitamente fora do escopo (não aprovados)

- **E4** — fora do escopo desde DEC-030; requer pacote próprio e nova decisão Classe C do PO.
- **KPIs instrumentáveis** — permanecem como lacuna (proposta mínima pendente de Classe C).
- **G3 (gate de segurança avançado)** — não declarado.
- **CR-009-C (LangGraph)** — dormente.
- **CR-010-C (ferramenta externa de tracking)** — pendente.
- **LAC-IDEMP-02..05** — remanescentes (schema tasks, `list_events` NULL, derivação de key, exceção engolida).
- **Aceite do DRAFT ADR critério `completed`** — promoção = Classe C futura.

---

## 3. Lacunas mantidas

- `gerador_painel_status_ausente` — FECHADA nesta sessão pela implementação de
  `tools/generate_painel_status.py` (Classe B, condicional; tornar gate obrigatório = Classe C futura).
- Demais lacunas de `.agents/schemas/painel-status.json > lacunas_consolidadas` permanecem abertas.

---

## 4. Evidências

| Evidência | Referência |
|---|---|
| Aprovação humana explícita do Mantenedor | `/plan aprovado...inicie a implementação` (sessão Antigravity 2026-11-24) |
| Gate final pre-aceite | `make audit-g2` exit 0 — 379 passed, 88,61%, mypy ok |
| Commits implementados | `5f7146d`, `da54ad5`, `7bc8c94`, `b5b1a1e`, `db90f1c` |
| Spec de referência | `.kiro/specs/sdlc-mcp-production.md` (draft) |
| DECs anteriores | DEC-040, DEC-041, DEC-042, DEC-043 (kickoffs e threat model) |

---

## 5. Efeitos

- Status de PROD-01a..05 passa de `done (execução)` para `accepted (valor PO, DEC-044, Classe C)`.
- `painel-status.json > aggregation_status` deve refletir este aceite na próxima regeneração.
- Próximo incremento de valor (E4, nova fase PROD, etc.) exige nova decisão Classe C do PO.
- Push para `origin/master` autorizado nesta mesma sessão (aprovação do Mantenedor).

---

*Registro append-only. Nunca reescrever.*
