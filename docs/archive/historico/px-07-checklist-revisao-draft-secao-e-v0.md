---
title: "PX-07 — Checklist de revisão cruzada do DRAFT §e (D6/D9, LAC-D9-NUMERACAO)"
date: "2026-11-22"
project: "sdlc-agentico"
source: "ATA R3 D6/D9; docs/adr/core/DRAFT-criterio-completed-e-dod-g2-g3.md; DEC-032; ADR-005; ADR-006; docs/48"
status: "condicional"
classe_autonomia: "B"
px: "PX-07"
---

> **HISTÓRICO/ARQUIVADO — consulta sob demanda.** Não é fonte de verdade vigente; preservado para rastreabilidade. Estado atual: ver `docs/00`, `docs/README.md`, `.agents/DECISIONS.md`, `AGENTS.md`.

# PX-07 — Checklist de revisão cruzada do DRAFT §e (D6/D9, LAC-D9-NUMERACAO)

> **Guardrail (obrigatório):** Artefato documental Classe B, `condicional`. **Não promove status** a `approved/accepted/completed`. **Não infere decisão Classe C.** Execução ≠ completed ≠ approved. Este checklist apoia revisão; não promove o DRAFT a ADR aceito.

## 1) Decisão/Contexto

- **D6 = B, `decidido_com_ressalva`** (ATA R3, `docs/historico/ata-r3-consenso-d1-d12-2026-11-22.md`, D6): sem promoção; revisão cruzada PO+TL+PM; lacunas §e; DEC promoção; sincronização; `completed!=approved!=aceite!=E4`.
- **D9 = B, `decidido_com_ressalva`** (ATA R3, D9): não executar promoção; numeração ADR `[LACUNA]` até verificação no ato; depende D6.
- **LAC-D9-NUMERACAO = aberta** (ATA R3, §6): numeração ADR `[LACUNA]` até verificação no ato de promoção.
- **Artefato alvo:** `docs/adr/core/DRAFT-criterio-completed-e-dod-g2-g3.md` — `draft — não aprovado` (DEC-032 F2.7-téc, 2026-11-18); NÃO numerado; promoção a ADR `accepted` = Classe C futura; não altera ADR-005/ADR-006 nem o Contrato v1.0.0 (docs/README.md).

## 2) Escopo

### Incluído
- Checklist objetiva para revisão cruzada PO+TL+PM do DRAFT §e.
- Verificação de lacunas §e, conflitos com ADR-005/006 e Contrato v1.0.0, e condição de numeração ADR.
- Condições para encaminhamento a pacote de decisão Classe C de promoção (sem executar promoção).

### Não-escopo
- Promover o DRAFT a ADR aceito/numerado.
- Criar DEC Classe C.
- Editar ADR-005, ADR-006, Contrato v1.0.0 ou outros canônicos.
- Inferir numeração ADR.
- Declarar `completed/approved/accepted/E4`.

## 3) Conteúdo principal

### 3.1 Checklist de revisão cruzada

| ID | Item | Dono primário | Evidência esperada | Resultado (pass/fail/lacuna) | Observação |
|---|---|---|---|---|---|
| CK-01 | DRAFT permanece marcado como `draft — não aprovado`, sem numeração ADR final | PM | Cabeçalho/status do DRAFT; ausência de `ADR-NNN` definitivo | `[PENDENTE]` | LAC-D9-NUMERACAO |
| CK-02 | Semântica `completed != approved != aceite != E4` explícita e consistente | PO/PM | Texto do DRAFT + cruzamento com `docs/48` §(iii), `docs/10`, AGENTS.md | `[PENDENTE]` | |
| CK-03 | Lacunas da seção §e identificadas, listadas e tratadas (fechadas ou explicitamente `[LACUNA]`) | TL/PM | Lista de lacunas §e com status/evidência | `[PENDENTE]` | D6 exige lacunas §e tratadas |
| CK-04 | Sem conflito com ADR-005 (verificar escopo exato do ADR) | TL | Matriz de compatibilidade DRAFT x ADR-005 | `[PENDENTE]` | Não editar ADR-005 |
| CK-05 | Sem conflito com ADR-006 (verificar escopo exato do ADR) | TL | Matriz de compatibilidade DRAFT x ADR-006 | `[PENDENTE]` | Não editar ADR-006 |
| CK-06 | Sem conflito com Contrato Canônico v1.0.0 (`docs/48`) | TL/PM | Matriz de compatibilidade DRAFT x `docs/48` (estados, exit codes, schema) | `[PENDENTE]` | Não editar docs/48 |
| CK-07 | Critérios DoD/G2/G3 propostos são verificáveis e não relaxam gates vigentes | TL | Critérios objetivos, evidência, relação com `make audit-g2`/`fail_under`/pyproject | `[PENDENTE]` | |
| CK-08 | Numeração ADR verificada **apenas no ato de promoção** | PM | Registro de verificação no ato; sem número pré-reservado nesta PX | `[PENDENTE]` | LAC-D9-NUMERACAO |
| CK-09 | Revisão cruzada PO+TL+PM registrada | PO/TL/PM | Comentário/ata/registro com papéis e conclusão | `[PENDENTE]` | |
| CK-10 | Pacote de promoção Classe C preparado (se aplicável) | PM | DEC proposta, evidências, impactos, rollback | `[PENDENTE]` | Não executar |

### 3.2 Matriz de conflito (a preencher na revisão)

| Artefato canônico | Ponto potencial | Compatível? | Evidência | Ação |
|---|---|---|---|---|
| ADR-005 | `[A VERIFICAR NA REVISÃO]` | `[PENDENTE]` | caminho/seção | bloquear/esclarecer |
| ADR-006 | `[A VERIFICAR NA REVISÃO]` | `[PENDENTE]` | caminho/seção | bloquear/esclarecer |
| Contrato v1.0.0 (`docs/48`) | Estados/exit codes/schema/dedupe | `[PENDENTE]` | seção | bloquear/esclarecer |

### 3.3 Condição de encaminhamento para pacote Classe C de promoção

Encaminhar somente quando:

1. CK-01..CK-09 em `pass` ou lacunas remanescentes explicitamente registradas e aceitas para escalonamento.
2. Não houver conflito não resolvido com ADR-005/ADR-006/docs/48.
3. Numeração ADR verificada no ato (CK-08).
4. Revisão cruzada PO+TL+PM concluída.
5. Pacote C incluir: decisão solicitada, evidências mínimas, critérios verificáveis, tradeoffs, rollback, e declaração de não-promoção implícita.

## 4) Lacunas/riscos

- `[LACUNA]` LAC-D9-NUMERACAO: numeração ADR não verificada/reservada.
- `[LACUNA]` Conteúdo detalhado das lacunas §e deve ser preenchido na revisão do DRAFT.
- Risco: promoção acidental por linguagem ambígua; mitigação: guardrail e CK-01/CK-02.
- Risco: conflito silencioso com ADR/Contrato; mitigação: matriz CK-04/05/06.

## 5) Próximas ações

| Ação | Responsável | Classe | Condição |
|---|---|---|---|
| Executar revisão cruzada PO+TL+PM com checklist | PO+TL+PM | B | Pode iniciar |
| Preencher matriz de conflito e lacunas §e | TL/PM | B | Durante revisão |
| Preparar pacote DEC de promoção (se elegível) | PM | C (preparação B, decisão C) | Após CK-01..CK-09 |
| Verificar numeração ADR no ato | PM/TL | B (no ato) | Imediatamente antes da promoção |

## 6) Resumo de evidência

| Item | Evidência | Estado |
|---|---|---|
| ATA R3 D6/D9 | `docs/historico/ata-r3-consenso-d1-d12-2026-11-22.md` | condicional |
| DRAFT alvo | `docs/adr/core/DRAFT-criterio-completed-e-dod-g2-g3.md` | draft — não aprovado |
| DEC-032 | `.agents/decisions/DEC-032-*.md` (ver índice) | accepted (Classe C) |
| ADR-005/006 | `docs/adr/core/ADR-005-*.md`, `ADR-006-*.md` | accepted |
| Contrato v1.0.0 | `docs/48-contrato-canonico-v1-0-0.md` | condicional (adotado por DEC-021) |
| PX-07 (este checklist) | este arquivo | condicional |
