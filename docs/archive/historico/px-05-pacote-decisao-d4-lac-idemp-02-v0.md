---
title: "PX-05 — Pacote de decisão D4 + LAC-IDEMP-02 (DRAFT PRÉ-C)"
date: "2026-11-22"
project: "sdlc-agentico"
source: "ATA R3 D4/BLK-R2-02; PX-04; px-04-revisao-cruzada-pm-tl-v0.md; DEC-033; docs/48"
status: "condicional"
classe_autonomia: "B"
px: "PX-05"
---

> **HISTÓRICO/ARQUIVADO — consulta sob demanda.** Não é fonte de verdade vigente; preservado para rastreabilidade. Estado atual: ver `docs/00`, `docs/README.md`, `.agents/DECISIONS.md`, `AGENTS.md`.

# PX-05 — Pacote de decisão D4 + LAC-IDEMP-02 (DRAFT PRÉ-C)

> **Guardrail (obrigatório):** Artefato documental Classe B, `condicional`. **DRAFT PRÉ-C — NÃO É DEC — NÃO AUTORIZA IMPLEMENTAÇÃO.** **Não promove status** a `approved/accepted/completed`. **Não infere decisão Classe C.** Execução ≠ completed ≠ approved. A direção aditiva `tasks.idempotency_key TEXT NULL + UNIQUE parcial WHERE NOT NULL` **NÃO está autorizada** até DEC Classe C explícita. Dedupe em app rejeitada como direção canônica (ver §3.3).

## 1) Decisão/Contexto

- **D4 = B, `decidido_com_ressalva`** (ATA R3, `docs/historico/ata-r3-consenso-d1-d12-2026-11-22.md`, D4): **implementação bloqueada** por semântica "mesma task" indefinida (BLK-R2-02) + necessidade de DEC Classe C + migração/verificação R5.
- **BLK-R2-02 = ativo** (ATA R3, §6): semântica "mesma task" indefinida; implementação bloqueada até definição + DEC Classe C + migração/verificação R5.
- **LAC-IDEMP-02**: lacuna de idempotência em nível de task/persistência (conforme dossiê LAC-IDEMP-03/05 e PX-04). Este pacote trata D4+LAC-IDEMP-02 como pacote único de decisão.
- **PX-04** (`docs/historico/px-04-definicao-mesma-task-v0.md`, condicional): definiu semântica candidata de "mesma task".
- **Revisão cruzada PX-04** (`docs/historico/px-04-revisao-cruzada-pm-tl-v0.md`, condicional): TL `especificavel_com_lacunas`; PM `concordo_com_ressalva`; D4 não autorizada; lacunas PX04-01..05/TL-D4-06..09 abertas/bounded.
- **DEC-033** (accepted) já tratou dedupe atômico em camada específica; não autoriza extensão automática para D4/LAC-IDEMP-02.

## 2) Escopo

### Incluído
- Consolidar lacunas abertas/bounded de D4+LAC-IDEMP-02.
- Registrar direção técnica candidata (aditiva) e restrições.
- Preparar pacote de decisão Classe C para ratificação humana.

### Não-escopo
- Autorizar implementação, migração ou mudança de schema.
- Criar DEC Classe C.
- Fechar lacunas por inferência.
- Editar canônicos, contratos, ADRs aceitos ou código.

## 3) Conteúdo principal

### 3.1 Lacunas consolidadas (abertas/bounded)

As lacunas abaixo permanecem **abertas/bounded** até fechamento em pacote C com evidência:

| ID | Origem | Descrição resumida | Estado |
|---|---|---|---|
| PX04-01 | PX-04/revisão | Semântica operacional completa de "mesma task" ainda requer consolidação verificável ponta a ponta | aberta/bounded |
| PX04-02 | PX-04/revisão | Chave canônica/campos obrigatórios para identidade de task precisam fechamento formal | aberta/bounded |
| PX04-03 | PX-04/revisão | Comportamento em colisão/conflito de chave/retentativa não totalmente fechado | aberta/bounded |
| PX04-04 | PX-04/revisão | Migração/backfill/compatibilidade de dados existentes não especificada | aberta/bounded |
| PX04-05 | PX-04/revisão | Observabilidade/auditoria da idempotência de task não fechada | aberta/bounded |
| TL-D4-06 | Revisão TL | Critério de unicidade/índice e semântica NULL/NOT NULL bounded | aberta/bounded |
| TL-D4-07 | Revisão TL | Impacto em leitores/escritores e contrato de persistência | aberta/bounded |
| TL-D4-08 | Revisão TL | Estratégia de verificação R5/migração segura | aberta/bounded |
| TL-D4-09 | Revisão TL | Plano de rollback/migração reversível | aberta/bounded |

> Nota: descrições são consolidação de alto nível para pacote pré-C; os textos normativos de cada lacuna permanecem nos artefatos PX-04 e revisão cruzada. Não fechar por inferência.

### 3.2 Direção técnica candidata (NÃO AUTORIZADA)

Direção aditiva proposta para avaliação em Classe C:

- `tasks.idempotency_key TEXT NULL + UNIQUE parcial WHERE NOT NULL`
- Abordagem aditiva/backward-compatible, sem quebra de dados existentes.
- Aplicável apenas após semântica consolidada e DEC Classe C explícita.

**Status:** **NÃO AUTORIZADA até DEC Classe C explícita**. Nenhuma migração/DDL/código deve ser implementado com base nesta PX.

### 3.3 Alternativas consideradas

| Alternativa | Posição | Motivo |
|---|---|---|
| Dedupe em app (somente memória/código) | **Rejeitada** como direção canônica | Insuficiente para garantias de persistência/concorrência/restart; não substitui restrição persistente |
| Constraint única total imediata em campo obrigatório | Não selecionada nesta fase | Risco de incompatibilidade com dados legados; requer migração/backfill cuidadoso |
| Aditiva com `TEXT NULL + UNIQUE parcial WHERE NOT NULL` | Candidata para C | Backward-compatible; permite rollout controlado; depende de semântica e migração |

### 3.4 Pré-condições para decisão/implementação Classe C

1. Semântica "mesma task" consolidada (PX04-01..05/TL-D4-06..09 fechadas ou aceitas com risco explícito).
2. DEC Classe C explícita autorizando mudança.
3. Migração aditiva/backward-compatible especificada.
4. Compatibilidade verificada (leitores/escritores/dados existentes).
5. R5 (risco de regressão/rollback) tratado com plano verificável.
6. `make audit-g2` verde antes e após implementação (quando houver implementação autorizada).

## 4) Lacunas/riscos

- BLK-R2-02 ativo: implementação bloqueada.
- LAC-IDEMP-02 aberta/bounded no escopo D4.
- Risco de colisão semântica de "mesma task" se implementado prematuramente.
- Risco de migração incompatível com dados legados.

## 5) Próximas ações

| Ação | Responsável sugerido | Classe | Condição |
|---|---|---|---|
| Fechar lacunas PX04-01..05/TL-D4-06..09 com evidência | PO/TL/PM | B (preparação) | Antes de C |
| Submeter pacote C para ratificação | PM/Mantenedor | C | Lacunas bounded tratadas |
| Somente após C: migração aditiva + testes + audit-g2 | TL | B/C conforme decisão | DEC C explícita |

## 6) Resumo de evidência

| Item | Evidência | Estado |
|---|---|---|
| ATA R3 D4/BLK-R2-02 | `docs/historico/ata-r3-consenso-d1-d12-2026-11-22.md` | condicional |
| PX-04 | `docs/historico/px-04-definicao-mesma-task-v0.md` | condicional |
| Revisão PX-04 PM/TL | `docs/historico/px-04-revisao-cruzada-pm-tl-v0.md` | condicional |
| DEC-033 | `.agents/decisions/DEC-033-dedupe-atomico-e-alinhamento-contrato.md` | accepted |
| PX-05 (este pacote) | este arquivo | condicional, pré-C, não autoriza |

## 7) Pacote de decisão Classe C

```json
{
  "decisao_solicitada": "Autorizar ou rejeitar pacote D4+LAC-IDEMP-02 para idempotência de task com direção aditiva candidata (tasks.idempotency_key TEXT NULL + UNIQUE parcial WHERE NOT NULL), somente após semântica consolidada e pré-condições atendidas.",
  "decidido_por_sugerido": "Mantenedor (Lucinei) com parecer PO+PM+TL; Classe C obrigatória",
  "evidencias_minimas": [
    "docs/historico/ata-r3-consenso-d1-d12-2026-11-22.md (D4, BLK-R2-02)",
    "docs/historico/px-04-definicao-mesma-task-v0.md",
    "docs/historico/px-04-revisao-cruzada-pm-tl-v0.md",
    "docs/historico/px-05-pacote-decisao-d4-lac-idemp-02-v0.md",
    "Matriz PX04-01..05/TL-D4-06..09 com estado fechado/bounded e evidência",
    "Especificação de migração aditiva/backward-compatible e plano R5"
  ],
  "criterios_verificaveis": [
    "Semântica 'mesma task' consolidada e sem lacunas abertas críticas",
    "DEC Classe C explícita registrada antes de qualquer implementação",
    "Migração aditiva/backward-compatible especificada e revisada",
    "Compatibilidade com leitores/escritores/dados existentes verificada",
    "R5 tratado: rollback, backfill/compatibilidade e verificação definidos",
    "make audit-g2 verde antes e após implementação autorizada"
  ],
  "tradeoffs": [
    "Aditiva NULL+UNIQUE parcial: menor risco a legado, mas exige disciplina de preenchimento e semântica clara",
    "Dedupe em app: simples no curto prazo, rejeitada por não garantir persistência/concorrência/restart",
    "Constraint rígida imediata: forte garantia, maior risco de migração/backfill"
  ],
  "nao_bloqueia_desenvolvimento_porque": "BLK-R2-02 bloqueia apenas implementação de D4/LAC-IDEMP-02; demais trabalhos B não dependentes podem seguir, desde que não reivindiquem idempotência de task fechada.",
  "rollback_condicao": "Se decisão C rejeitada, suspender implementação; se implementação autorizada falhar em migração/compatibilidade/R5/audit-g2, reverter migração/código em change set controlado, registrar adendo append-only e manter BLK-R2-02 ativo.",
  "prazo_sugerido_sem_SLA": "Sem SLA. Sugerido: submeter à ratificação humana quando PX04-01..05/TL-D4-06..09 estiverem consolidados e houver janela de revisão PO+PM+TL."
}
```