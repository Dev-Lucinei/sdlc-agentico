---
title: "PX-09 — Pacote mínimo E4 (DRAFT PRÉ-C, D8, GATE-D8-E4)"
date: "2026-11-22"
project: "sdlc-agentico"
source: "ATA R3 D8/GATE-D8-E4; DEC-030; docs/10-produto-visao-v0.md"
status: "condicional"
classe_autonomia: "B"
px: "PX-09"
---

> **HISTÓRICO/ARQUIVADO — consulta sob demanda.** Não é fonte de verdade vigente; preservado para rastreabilidade. Estado atual: ver `docs/00`, `docs/README.md`, `.agents/DECISIONS.md`, `AGENTS.md`.

# PX-09 — Pacote mínimo E4 (DRAFT PRÉ-C, D8, GATE-D8-E4)

> **Guardrail (obrigatório):** Artefato documental Classe B, `condicional`. **DRAFT PRÉ-C — NÃO APROVA E4.** **Não promove status** a `approved/accepted/completed`. **Não infere decisão Classe C.** Execução ≠ completed ≠ approved. **E4 não aprovado** (DEC-030). Aceite de valor é exclusivo do PO por decisão Classe C explícita.

## 1) Decisão/Contexto

- **D8 = B, `decidido`** (ATA R3, `docs/historico/ata-r3-consenso-d1-d12-2026-11-22.md`, D8): E4 não aprovado; pacote mínimo + gatilho Classe C PO.
- **GATE-D8-E4 = pendente** (ATA R3, §6): E4 não aprovado; pacote mínimo + gatilho Classe C PO.
- **DEC-030** (Classe C, 2026-11-18): aceite de valor E1–E3 aprovado; **E4 fora do escopo e não aprovado**; KPIs não instrumentáveis (lacuna mantida).
- **docs/10**: backlog/escopo E1–E4; E4 permanece não aprovado.

## 2) Escopo

### Incluído
- Preparar pacote mínimo para avaliação futura de E4 pelo PO.
- Definir escopo candidato, fora de escopo, AC G/W/T candidatos, evidência esperada, IDs correlacionáveis/lacunas, dependências e estimativa PERT+30% placeholder bounded.
- Preparar pacote de decisão Classe C (sem aprovação).

### Não-escopo
- Aprovar E4, iniciar implementação por inferência, ou declarar aceite de valor.
- Criar DEC Classe C.
- Promover KPIs/G3/approved.

## 3) Conteúdo principal

### 3.1 Escopo candidato E4 (rascunho, não aprovado)

| Item | Conteúdo candidato | Estado |
|---|---|---|
| Objetivo | `[LACUNA]` — confirmar objetivo de negócio/valor do E4 com PO antes de qualquer aprovação | não aprovado |
| Entregável | `[LACUNA]` — definir artefato/funcionalidade mínima observável | não aprovado |
| Usuário/ator | PO/operador/agente conforme definição do docs/10 (a confirmar) | não aprovado |

### 3.2 Fora de escopo (candidato)

- Qualquer promoção automática de status (`approved/accepted/completed`).
- Aprovação implícita de KPIs/targets.
- Expansão para E5+ ou itens não correlacionados.
- Mudanças de contrato/política/gates sem decisão Classe C.

### 3.3 Critérios de aceite candidatos (G/W/T)

> Candidatos. Não aprovados. Devem ser revisados pelo PO.

| AC | Given | When | Then | Estado |
|---|---|---|---|---|
| AC-E4-01 | `[LACUNA]` contexto inicial definido | `[LACUNA]` ação executada | `[LACUNA]` resultado observável verificável | candidato |
| AC-E4-02 | `[LACUNA]` pré-condições atendidas | `[LACUNA]` fluxo principal | `[LACUNA]` evidência registrada | candidato |
| AC-E4-03 | `[LACUNA]` condição de erro/borda | `[LACUNA]` evento de borda | `[LACUNA]` tratamento verificável | candidato |

### 3.4 Evidência esperada

- Artefato(s) em caminho versionado no repo.
- Testes/validação aplicável com resultado pass/fail rastreável.
- `make audit-g2` verde quando houver código afetado.
- Registro de aceite PO (DEC Classe C) separado da execução.

### 3.5 IDs correlacionáveis e lacunas

| ID | Tipo | Estado | Observação |
|---|---|---|---|
| E4 | Incremento de produto | não aprovado | DEC-030: fora do escopo e não aprovado |
| GATE-D8-E4 | Gate Classe C/PO | pendente | Pacote mínimo + gatilho PO |
| D8 | Decisão R3 | decidido | Sem aprovação E4 |
| `[LACUNA-E4-ID-*]` | IDs de rastreio fino | `[LACUNA]` | Definir no refinamento com PO |

### 3.6 Dependências

- DEC-030 (contexto de aceite E1–E3 e não aprovação E4).
- D4/BLK-R2-02/LAC-IDEMP-02 se E4 depender de idempotência de task (avaliar no refinamento; não assumir).
- D7/GATE-D7-KPI se E4 depender de KPI aprovado (não assumir).
- Disponibilidade/capacidade PO para aceite Classe C.

### 3.7 Estimativa PERT+30% (placeholder bounded)

| Item | O | M | P | PERT | PERT+30% | Observação |
|---|---:|---:|---:|---:|---:|---|
| Refinamento pacote E4 | 0,5d | 1d | 2d | 1,08d | 1,41d | Placeholder bounded; não compromisso |
| Implementação E4 | `[LACUNA]` | `[LACUNA]` | `[LACUNA]` | `[LACUNA]` | `[LACUNA]` | Depende de escopo aprovado |
| Validação/aceite PO | 0,5d | 1d | 2d | 1,08d | 1,41d | Placeholder bounded; Classe C |

> Estimativas são placeholders bounded, não compromisso, não target aprovado.

## 4) Lacunas/riscos

- `[LACUNA]` Objetivo, ACs e escopo detalhado de E4 não definidos/aprovados.
- `[LACUNA]` Dependências reais de E4 não fechadas.
- Risco: iniciar E4 por inferência; mitigação: gate PO Classe C.

## 5) Próximas ações

| Ação | Responsável sugerido | Classe | Condição |
|---|---|---|---|
| Refinar escopo/ACs E4 com PO | PO/PM | B | Antes de C |
| Confirmar dependências (D4/D7/outros) | PM/TL/PO | B | Antes de C |
| Submeter aceite/decisão E4 | PO/Mantenedor | C | GATE-D8-E4 |

## 6) Resumo de evidência

| Item | Evidência | Estado |
|---|---|---|
| ATA R3 D8/GATE-D8-E4 | `docs/historico/ata-r3-consenso-d1-d12-2026-11-22.md` | condicional |
| DEC-030 | `.agents/decisions/DEC-030-*.md` (ver índice) | accepted |
| docs/10 | `docs/10-produto-visao-v0.md` | partial/condicional |
| PX-09 (este pacote) | este arquivo | condicional, pré-C, não aprova |

## 7) Pacote de decisão Classe C

```json
{
  "decisao_solicitada": "Aprovar ou rejeitar escopo mínimo de E4 para execução, incluindo ACs G/W/T, evidência esperada, dependências e estimativa bounded; aceite de valor permanece exclusivo do PO.",
  "decidido_por_sugerido": "PO (aceite de valor) com ratificação Classe C pelo Mantenedor (Lucinei) conforme governança; PM/TL apoio",
  "evidencias_minimas": [
    "docs/historico/ata-r3-consenso-d1-d12-2026-11-22.md (D8, GATE-D8-E4)",
    "docs/historico/px-09-pacote-minimo-e4-draft-v0.md",
    ".agents/decisions/DEC-030-*.md (E4 não aprovado)",
    "docs/10-produto-visao-v0.md",
    "Escopo E4 refinado com AC G/W/T verificáveis",
    "Dependências e lacunas fechadas ou explicitamente bounded"
  ],
  "criterios_verificaveis": [
    "E4 com escopo, fora de escopo e AC G/W/T verificáveis aprovados pelo PO",
    "Evidência esperada e IDs correlacionáveis definidos",
    "Dependências críticas (D4/D7/outros) avaliadas",
    "Estimativa PERT+30% bounded registrada como não-compromisso",
    "DEC Classe C explícita antes de declarar E4 aprovado"
  ],
  "tradeoffs": [
    "Aprovar E4 cedo: valor potencial, risco de escopo/dependências indefinidas",
    "Adiar E4: reduz risco, mantém capacidade para lacunas/gates pendentes",
    "Escopo mínimo: entrega controlável; escopo amplo: maior risco de retrabalho"
  ],
  "nao_bloqueia_desenvolvimento_porque": "E4 não aprovado não impede manutenção, PXs Classe B, ou fechamento de lacunas/gates já autorizados; apenas impede execução/aceite de E4.",
  "rollback_condicao": "Se E4 for rejeitado ou escopo mudar, não iniciar implementação; se iniciado sob autorização futura e falhar critérios, reverter change set, registrar adendo append-only e manter E4 como não aprovado.",
  "prazo_sugerido_sem_SLA": "Sem SLA. Sugerido: submeter quando PO tiver intenção explícita e dependências críticas avaliadas."
}
```