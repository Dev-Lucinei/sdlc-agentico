---
title: "Painel Gerencial Consolidado — SDLC Agêntico (kernel)"
date: "2026-11-29"
project: "sdlc-agentico"
source: "orchestrator (agregação)"
status: "vigente"
last_reviewed: "2026-11-29"
---

> **O que é:** painel canônico vigente — fonte única de telemetria volátil (DEC-029; ratificado DEC-036). **O que NÃO é:** aceite de valor/promoção de status — execução ≠ completed ≠ approved. **Quem muda:** Mantenedor/PO, Classe C, via `.agents/DECISIONS.md`.

# Painel Gerencial (kernel)

## 0) Status dinâmico (telemetria volátil) — fonte única (DEC-029)

> **Regra SoT:** esta seção é a **única fonte** de telemetria volátil. Demais canônicos não carregam valores voláteis; apontam para cá. Atualizar esta seção + `.agents/schemas/painel-status.json` (derivado de `.agents/DECISIONS.md` + `docs/archive/decisions/`; ver `derivation_note` no JSON; regenerar a cada DEC) com data e referência DEC/PREMISSA.

| Telemetria volátil | Valor vigente | Fonte / status |
|---|---|---|
| Capacidade do Mantenedor | **~4–8 h/semana** (projeto paralelo), sob demanda, **sem SLA** | [PREMISSA-P10] confirmada (DEC-027/DEC-032, Classe C) |
| Capacidade histórica | 40h/sem full-time | [PREMISSA-P7] **DEPRECIADA/HISTÓRICA** (DEC-029); não usar para novos compromissos |
| Alocação | Mantenedor único (Lucinei); bus factor = 1 (R10) | DEC-006(iv), DEC-027 |
| Buffer de estimativa | PERT+30% | DEC-014/DEC-027 |
| Orçamento monetário | Zero | DEC-014 |
| Tracking | `docs/` vigente; ferramenta externa para escala pendente | DEC-006(vi), DEC-027, CR-010-C |
| Governança | Escalonada (DEC-029): Classe C humana e registrada; Classe B sem cerimônia adicional | DEC-029 |

## 1) Semáforo consolidado

| Dimensão | Status | Leitura |
|---|---|---|
| Produto (PO) | 🟡 condicional/parcial | E1–E3 aceite de valor **aprovado** (DEC-030, Classe C). E4/KPIs-valor instrumentados/visão-como-um-todo não aprovados; contrato mínimo de KPIs **aprovado** (DEC-046/ADR-009, 3A), KPIs humanos/valor `null` até schema estruturado. |
| Governança (PM) | 🟡 condicional/parcial | Baseline publicada (DEC-024); telemetria em §0 (DEC-029); D-V0-02 resolvido para escala atual (DEC-027). |
| Arquitetura (TL) | 🟢 consolidado | ADR-001..009 accepted (DEC-020, DEC-046); contrato v1.0.0 adotado (DEC-021); gates G0-G2 executados com evidência disponível (G3 verde pendente de auditoria). |
| Baseline v0 | 🟢 publicada | 6/6 critérios (DEC-024). |
| Execução | 🟡 em andamento (F-ÚNICO-2) | PROD-01a..05 aceite PO aprovado (DEC-044); LAC-IDEMP-02..05, ADR-009 e contrato de KPIs mínimos aprovados (DEC-046). E4, G3 verde, CR-009-C e CR-010-C pendentes/bloqueados. |

## 2) Estado atual verificável (evidência)

- **Gates:** `make audit-g2` exit 0; `make lint` PASS; `python3 tools/generate_painel_status.py --check` PASS.
- **Suíte (evidência pinada 2026-11-29, commit base `584aabf`, ambiente Linux local):** `python3 -m pytest tests/test_status_drift.py tests/test_generate_painel_status.py tests/test_idempotency_e2e.py tests/test_task_idempotency_d4.py tests/test_kpi_metrics.py -v` PASS (77 passed); `make audit` exit 0; `make audit-g2` exit 0. Suíte completa: **489 passed, cobertura 88.36%** (≥ `fail_under=80` lido de `pyproject.toml`).
- **MCP:** 7 tools ativas (status, list, audit, metrics, ingest, run_task, replay_task).
- **Kernel ativo:** `AGENTS.md`, `docs/README.md`, `docs/00-painel-gerencial-consolidado.md`, `.agents/DECISIONS.md`, `.agents/schemas/`.
- **Archive sob demanda:** `docs/archive/historico/`, `docs/archive/legacy/`, `docs/archive/adr/`, `docs/archive/decisions/`, `archive/kiro-specs/`.

## 3) Decisões e limites (resumo)

- **Aceites de valor aprovados (Classe C):** E1–E3 (DEC-030); PROD-01a..05 (DEC-044). **Não aprovados:** E4, KPIs-valor instrumentados/targets humanos, G3 verde, visão/MVP-como-um-todo, promoção por inferência.
- **Decisão recente:** DEC-046 (2026-11-29, Classe C) — 1A LAC-IDEMP-02..05 fechadas com evidência nominal; 2A ADR-009 accepted (critério `completed` + DoD G2→G3, sem declarar G3 verde); 3A contrato mínimo de KPIs aprovado (humanos/valor `null` até schema estruturado); 4B E4/G3 verde/CR-009-C/CR-010-C mantidos fora de escopo. DEC-045 hardening arquitetural A1/B1/C1 (vigente).
- **Bloqueios/gates humanos:** promoção `approved/accepted/completed`, novas DECs/ADRs Classe C, push, destrutivo irreversível, ambiguidade semântica.

## 4) Lacunas operacionais (ativas)

| Lacuna | Status | Próxima ação |
|---|---|---|
| LAC-IDEMP-02..05 (idempotência remanescente) | **resolvida (DEC-046 1A, Classe C)** | manter evidência nominal em DEC-046/ADR-009; sem reabrir sem regressão |
| Critério operacional `completed` / DoD G2→G3 | **aceito como contrato (DEC-046 2A, ADR-009)** | aplicar em auditorias; **G3 verde não declarado** |
| Contrato mínimo de KPIs (DEC-035 §d) | **aprovado como contrato (DEC-046 3A, ADR-009)** | KPIs humanos/valor `null` até schema/fonte estruturada; sem inferência por texto livre |
| E4 (aceite de valor) | aberta/bloqueada | decisão Classe C do PO com pacote próprio |
| G3 verde / marco verde | não declarado | auditoria G3 com evidência; promoção somente Classe C |
| CR-009-C (LangGraph) | bloqueado | decisão Classe C futura |
| CR-010-C (tracking externo para escala) | pendente | decisão Classe C futura |

## 5) Estado machine-readable

Estado derivado: `.agents/schemas/painel-status.json` (derivado de `.agents/DECISIONS.md` + `docs/archive/decisions/`; regenerar a cada DEC; `--check` para drift). Última referência de decisão: **DEC-046**.

## 6) Histórico

Adendos históricos 8.1–8.8 e detalhes anteriores foram removidos do kernel ativo para redução de carga; conteúdo preservado em git history e em `docs/archive/historico/` / `docs/archive/legacy/`. Consultar sob demanda; não carregar por padrão.
