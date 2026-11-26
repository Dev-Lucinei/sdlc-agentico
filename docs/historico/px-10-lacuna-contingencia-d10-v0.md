---
title: "PX-10 — LAC-D10-CONTINGENCIA (suplência/contingência Mantenedor)"
date: "2026-11-22"
project: "sdlc-agentico"
source: "Ata R3 D10; docs/40-operacao-raci-repo-v0.md"
status: "condicional"
classe_autonomia: "B"
px: "PX-10"
---

> **HISTÓRICO/ARQUIVADO — consulta sob demanda.** Não é fonte de verdade vigente; preservado para rastreabilidade. Estado atual: ver `docs/00`, `docs/README.md`, `.agents/DECISIONS.md`, `AGENTS.md`.

# PX-10 — LAC-D10-CONTINGENCIA (suplência/contingência Mantenedor)

> **Guardrail (obrigatório):** Registro factual de lacuna, Classe B, `condicional`. **Não formaliza contingência. Não inventa contato/suplente/cadência.** Não promove status a `approved/accepted/completed`. Execução ≠ completed ≠ approved.

## 1) Contexto

- **D10 = B, `decidido_com_ressalva`** (Ata R3): formalizar somente o evidenciado (Mantenedor = Lucinei).
- `[LACUNA]` contato/suplente/contingência com owner/impacto/trigger — **não formalizado**.

Fonte: `docs/historico/ata-r3-consenso-d1-d12-2026-11-22.md` (D10, BLK/LAC-D10-CONTINGENCIA); `docs/40-operacao-raci-repo-v0.md` (identidade/contingência não verificada como `[LACUNA]` operacional).

## 2) Lacuna registrada

| Item | Estado | Observação |
|---|---|---|
| Identidade do Mantenedor | Evidenciado (nome) | "Lucinei" conforme ata/RACI; demais dados de contato não evidenciados nesta tarefa. |
| Contato operacional | `[LACUNA]` | Não inventar. |
| Suplente/delegado formal | `[LACUNA]` | Não inventar. |
| Contingência (trigger, owner, ação) | `[LACUNA]` | Não inventar. |
| Cadência/SLA de contingência | `[LACUNA]` | Não inventar; sem SLA implícito. |

## 3) Impacto

- Risco operacional de indisponibilidade do Mantenedor para decisões Classe C/ratificações.
- Bloqueio potencial de governança quando houver dependência de confirmação explícita do Mantenedor (ex.: D12 ratificação canônica quando exigida).

## 4) Próxima ação

- **Mantenedor**: fornecer/confirmar evidência de contato/suplente/contingência (ou confirmar que permanece `[LACUNA]`).
- **PM**: registrar em canônico adequado após decisão e evidência; pode exigir Classe C ao formalizar.
- **Orchestrator**: não assumir suplência/contingência; escalar ao Mantenedor quando necessário.
