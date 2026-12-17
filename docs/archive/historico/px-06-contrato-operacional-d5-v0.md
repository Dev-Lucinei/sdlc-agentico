---
title: "PX-06 — Contrato Operacional D5 (event_id estável)"
date: "2026-11-22"
project: "sdlc-agentico"
source: "Ata R3 D5; aval delegado R3 D1-D12"
status: "condicional"
classe_autonomia: "B"
px: "PX-06"
---

> **HISTÓRICO/ARQUIVADO — consulta sob demanda.** Não é fonte de verdade vigente; preservado para rastreabilidade. Estado atual: ver `docs/00`, `docs/README.md`, `.agents/DECISIONS.md`, `AGENTS.md`.

# PX-06 — Contrato Operacional D5 (event_id estável)

> **Guardrail (obrigatório):** Registro documental Classe B, `condicional`. **Não promove status** a `approved/accepted/completed`. **Não altera contrato/código/gates. Não infere DEC/ADR.** Execução ≠ completed ≠ approved.

## 1) Contrato operacional D5 (R3, `decidido_com_ressalva`)

- Reentrega idempotente exige `event_id` estável.
- `transition:{task_id}:{eid}`, com `eid = event_id or uuid4()`, permanece conforme evidência em `src/state.py` (registro operacional; sem alteração de código nesta tarefa).
- Mudança de derivação/semântica de `event_id`/chave de idempotência exige **DEC/ADR + migração + verificação** antes de implementação.

Fonte: `docs/historico/ata-r3-consenso-d1-d12-2026-11-22.md` (D5, decidido_com_ressalva).

## 2) Separação de camadas

- **Execução ≠ decisão ≠ aceite.**
- Registro operacional não constitui promoção de contrato, ADR, DEC Classe C, nem aceite de valor.

## 3) Ajuste de local (ressalva PM)

A ata R3 (PX-06) citou `docs/riscos/`, mas o diretório **não existe** no repositório. Para evitar mudança estrutural/top-level não autorizada, este registro foi criado em `docs/historico/`.

`[LACUNA]` — Local canônico definitivo para riscos operacionais (`docs/riscos/` vs `docs/historico/` vs canônico existente) **pendente de decisão**. Não criar `docs/riscos/` nesta tarefa.

## 4) Evidência esperada para uso operacional

- Produtor registra e reutiliza `event_id` estável em retries/reentregas da mesma operação lógica.
- Logs/auditoria preservam correlação por `event_id`/chave idempotente.
- Em caso de mudança de semântica, evidenciar DEC/ADR, plano de migração e verificação (`make audit-g2` verde e testes aplicáveis).

## 5) Próxima ação

- **PM/TL**: registrar em canônico de risco/operação somente após decisão de local canônico (resolver `[LACUNA]` de local).
- **TL**: qualquer proposta de mudança de derivação/semântica deve seguir DEC/ADR + migração + verificação.
- **Orchestrator/Mantenedor**: decidir local canônico para registros de risco operacional antes de promoção estrutural.
