---
title: "PX-04 — Revisão Cruzada PM/TL (especificabilidade D4, BLK-R2-02)"
date: "2026-11-22"
project: "sdlc-agentico"
source: "PX-04; revisão TL ses_dfca5f234ffev4xrJeJM9qecNW; revisão PM ses_dfca2a3cfffepTNch8CI3jOXTK; ata R3 docs/historico/ata-r3-consenso-d1-d12-2026-11-22.md"
status: "condicional"
classe_autonomia: "B"
---

> **HISTÓRICO/ARQUIVADO — consulta sob demanda.** Não é fonte de verdade vigente; preservado para rastreabilidade. Estado atual: ver `docs/00`, `docs/README.md`, `.agents/DECISIONS.md`, `AGENTS.md`.

# PX-04 — Revisão Cruzada PM/TL (especificabilidade D4, BLK-R2-02)

> **Guardrail (obrigatório):** Este artefato consolida a revisão cruzada PM/TL da PX-04 (D4/BLK-R2-02). **Não autoriza** implementação de D4. **Não infere** DEC Classe C. **Não promove** status a `approved/accepted/completed`. Execução ≠ completed ≠ approved. A direção técnica aditiva mencionada na R3 (`tasks.idempotency_key TEXT NULL + UNIQUE parcial WHERE NOT NULL`) permanece **não autorizada** até: definição PO consolidada/revisada, DEC Classe C formal, migração aditiva/backward-compatible, compatibilidade verificada, R5 atendido e `make audit-g2` verde no baseline.

## 1) Contexto e base

- **Base PO:** `docs/historico/px-04-definicao-mesma-task-v0.md` (PX-04, `condicional`, Classe B) — define semântica de "mesma task" para especificação de D4; não autoriza implementação.
- **Decisão/ressalva R3:** D4 `decidido_com_ressalva` (B); BLK-R2-02 ativo — implementação bloqueada até semântica "mesma task" definida + DEC Classe C + migração/verificação R5. Ver `docs/historico/ata-r3-consenso-d1-d12-2026-11-22.md`.
- **Revisões cruzadas:** TL `ses_dfca5f234ffev4xrJeJM9qecNW`; PM `ses_dfca2a3cfffepTNch8CI3jOXTK`.

## 2) Veredito TL

- **Veredito:** `especificavel_com_lacunas` (Classe A).
- **BLK-R2-02:** mitigado documentalmente, **não fechado** para implementação.
- **Autorização de implementação D4:** **NÃO autorizada**. Pré-condições explícitas: DEC Classe C + migração aditiva/backward-compatible + compatibilidade verificada + R5 + `make audit-g2` verde no baseline.
- **Lacunas identificadas:** PX04-01..PX04-05 (herdadas da PX-04) + TL-D4-06..TL-D4-09 (lacunas técnicas adicionais; detalhe no resumo TL da sessão `ses_dfca5f234ffev4xrJeJM9qecNW`).
- **Cobertura GWT:** GWT-1..GWT-5 mapeados pela revisão TL (positiva, negativa, fronteira de mudança material, fronteira/ambígua de janela, negativa de conflito de aceite).
- **Candidato técnico:** alto nível, sem código; direção aditiva compatível com a R3 permanece condicionada aos guardrails acima (sem autorização implícita).
- **Checklist pré-DEC Classe C:** identificado pelo TL como artefato necessário antes de encaminhamento para decisão formal.

## 3) Veredito PM

- **Veredito:** `concordo_com_ressalva`.
- **Suficiência da PX-04:** suficiente para **iniciar especificação**; **insuficiente** para implementação/baseline.
- **BLK-R2-02:** permanece **ativo para implementação**.
- **Condições faltantes para avançar além de especificação (a)-(i):**
  - (a) Revisão cruzada completa com lacunas fechadas ou bounded;
  - (b) Semântica operacionalizada sem inferência de valor;
  - (c) Especificação técnica aprovada para encaminhamento;
  - (d) DEC Classe C formal aprovada;
  - (e) Migração aditiva/backward-compatible definida;
  - (f) Compatibilidade verificada;
  - (g) R5 atendido;
  - (h) `make audit-g2` verde no baseline;
  - (i) TL-D4-06..TL-D4-09 endereçadas.

## 4) Lacunas consolidadas

| ID | Lacuna (síntese) | Dono | Origem | Impacto |
|---|---|---|---|---|
| PX04-01 | Modelo formal de "janela de planejamento/incremento acordado" não canonizado. | PM + PO | PX-04 | Alto — afeta GWT-4 e risco de dedupe incorreto entre ciclos. |
| PX04-02 | Critério objetivo de "mudança material" em objetivo/escopo/critério de aceite. | PO | PX-04 | Alto — determina fronteira mesma task vs. nova versão/task distinta. |
| PX04-03 | Política de reabertura de task encerrada/aprovada vs. criação de nova task de regressão. | PO + PM | PX-04 | Médio/Alto — afeta rastreabilidade de valor e semântica done/completed/approved. |
| PX04-04 | Representação técnica da chave de identidade (normalização, hash, campos, colisão). | TL | PX-04 | Alto para implementação; não bloqueia definição de valor. |
| PX04-05 | Comportamento em lote/importação/migração de tasks legadas sem chave de identidade. | TL + PM | PX-04 | Médio — risco de duplicatas históricas ou falsa equivalência. |
| TL-D4-06..TL-D4-09 | Lacunas técnicas adicionais identificadas na revisão TL (detalhe no resumo TL da sessão `ses_dfca5f234ffev4xrJeJM9qecNW`). | TL | Revisão TL | A endereçar antes de encaminhamento para DEC Classe C (condição (i) do PM). |

## 5) Decisão pendente

- **Pacote D4 Spec Readiness + DEC Classe C** antes de qualquer implementação D4.
- **Sem autorização implícita:** nem o veredito TL `especificavel_com_lacunas`, nem o veredito PM `concordo_com_ressalva`, nem este consolidado autorizam implementação, promoção de status ou inferência de DEC Classe C.

## 6) Próxima ação

1. **PO:** fechar PX04-01..PX04-03 (janela, materialidade, reabertura) com critérios objetivos/bounded.
2. **TL:** detalhar PX04-04/PX04-05/TL-D4-06..TL-D4-09 e produzir especificação técnica D4 (sem implementar).
3. **PM:** montar pacote D4 Spec Readiness e pacote de DEC Classe C, consolidando evidências, lacunas bounded/fechadas e condições (a)-(i).
4. **Mantenedor/PO (Classe C):** decidir DEC Classe C formal antes de qualquer implementação D4.

## 7) Rastreabilidade

| Artefato | Papel |
|---|---|
| `docs/historico/px-04-definicao-mesma-task-v0.md` | Definição PO base (PX-04). |
| `docs/historico/ata-r3-consenso-d1-d12-2026-11-22.md` | Ata R3; D4 `decidido_com_ressalva`; BLK-R2-02 ativo. |
| Sessão TL `ses_dfca5f234ffev4xrJeJM9qecNW` | Revisão cruzada TL (fonte do veredito e TL-D4-06..09). |
| Sessão PM `ses_dfca2a3cfffepTNch8CI3jOXTK` | Revisão cruzada PM (fonte do veredito e condições a-i). |
| `.agents/DECISIONS.md` | Log canônico de decisões Classe C — consultar antes de qualquer promoção. |
