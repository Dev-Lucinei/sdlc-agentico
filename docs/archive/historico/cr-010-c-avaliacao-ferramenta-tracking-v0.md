---
title: "CR-010-C — Avaliação comparativa de ferramenta de tracking (DRAFT PRÉ-C)"
date: "2026-11-22"
project: "sdlc-agentico"
source: "ATA R3 (CR-010-C citado); DEC-006(vi); DEC-027; AGENTS.md; docs/README.md"
status: "condicional"
classe_autonomia: "B"
px: "CR-010-C"
---

> **HISTÓRICO/ARQUIVADO — consulta sob demanda.** Não é fonte de verdade vigente; preservado para rastreabilidade. Estado atual: ver `docs/00`, `docs/README.md`, `.agents/DECISIONS.md`, `AGENTS.md`.

# CR-010-C — Avaliação comparativa de ferramenta de tracking (DRAFT PRÉ-C)

> **Guardrail (obrigatório):** Artefato documental Classe B, `condicional`. **DRAFT PRÉ-C — NÃO ADOTA FERRAMENTA — NÃO MUDA SoT.** **Não promove status** a `approved/accepted/completed`. **Não infere decisão Classe C.** Execução ≠ completed ≠ approved. `docs/` permanece a **fonte de verdade (SoT)** de tracking enquanto não houver DEC Classe C explícita em contrário. Qualquer adoção externa, se decidida, deve ser espelho aditivo — **nunca SoT externo imediato**.

## 1) Decisão/Contexto

- **CR-010-C** (ATA R3, plano PX/decisões; DEC-027 citada em AGENTS.md): avaliação de ferramenta de tracking para escala; adoção/mudança de SoT é **Classe C**.
- **DEC-006(vi)** e **AGENTS.md**: "PROIBIDO: assumir board/issue tracker externo existente — `docs/` é a trilha vigente (DEC-006(vi)); adoção de ferramenta externa (GitHub Issues/Projects) para escala pende de decisão Classe C (CR-010-C, DEC-027)."
- **Estado vigente:** tracking documental em `docs/` (atas, PXs, painel, DECs). Sem issue tracker externo adotado como SoT.

## 2) Escopo

### Incluído
- Avaliação comparativa de opções de tracking.
- Critérios: rastreabilidade, custo, controle de acesso, exportação/backup, lock-in, auditoria, sincronização.
- Recomendação condicionada PM/TL.
- Pacote de decisão Classe C (sem adoção).

### Não-escopo
- Adotar ferramenta, criar board externo, ou mudar SoT.
- Criar DEC Classe C.
- Integrar automações externas.
- Promover status.

## 3) Conteúdo principal

### 3.1 Opções avaliadas

| Opção | Descrição | Papel potencial |
|---|---|---|
| A. Manter `docs/` (status quo) | Tracking em markdown/atas/PXs/DECs versionados no Git | SoT atual |
| B. GitHub Issues | Issues/labels/milestones no GitHub | Candidato espelho/aditivo |
| C. GitHub Projects | Board/tabela/projetos no GitHub | Candidato espelho/aditivo |
| D. Híbrido `docs/` SoT + espelho externo | `docs/` canônico; Issues/Projects como espelho operacional | Candidato futuro |

### 3.2 Comparativo por critérios

| Critério | A. docs/ (status quo) | B. GitHub Issues | C. GitHub Projects | D. Híbrido docs/+espelho |
|---|---|---|---|---|
| Rastreabilidade | Alta no Git; links manuais; boa para auditoria textual | Boa por issue/PR; depende de disciplina de link | Boa para visão; pode perder detalhe textual | Alta se sincronização disciplinada; risco de drift |
| Custo | Baixo (já existente) | Baixo/incluído no GitHub | Baixo/incluído no GitHub | Médio (custo de sincronização) |
| Controle de acesso | Via repo Git/permissões | Via GitHub/org/repo | Via GitHub/org/repo | Duplo controle; complexidade |
| Exportação/backup | Excelente (Git, texto) | Boa via API/export; formato proprietário parcial | Média; depende de API/views | Boa se docs/ permanece SoT |
| Lock-in | Baixo | Médio (plataforma GitHub) | Médio/alto (views/modelo Projects) | Baixo/médio se docs/ SoT |
| Auditoria | Alta (diff/git/blame/append-only) | Média (histórico issue; edits possíveis) | Média | Alta para SoT docs/; média no espelho |
| Sincronização | N/A (única fonte) | Necessária se espelhar docs/ | Necessária se espelhar docs/ | Custo recorrente; risco de drift |
| Escala operacional | Média/limitada para volume alto | Boa para volume de issues | Boa para visão de portfólio | Boa, com disciplina |

### 3.3 Recomendação PM/TL (condicionada, não decisória)

- **Recomendação:** manter `docs/` como SoT até gatilho de escala.
- **Gatilhos de reavaliação (candidatos):** volume de itens simultâneos acima da capacidade de gestão documental; necessidade de workflow multi-ator externo; exigência operacional de SLA/automação (observando que SLA não é padrão vigente).
- **Se adoção futura for decidida em C:** adotar modelo híbrido com `docs/` como SoT e espelho externo aditivo; **nunca SoT externo imediato**.
- **Não recomendação:** migração imediata de SoT para GitHub Issues/Projects.

### 3.4 Riscos

| Risco | Impacto | Mitigação |
|---|---|---|
| Drift entre docs/ e espelho | Perda de confiabilidade | docs/ SoT; sincronização rastreada; `--check`/processo |
| Lock-in de plataforma | Custo de saída | Manter docs/ canônico; exportação periódica |
| Adoção prematura | Overhead sem benefício | Aguardar gatilho de escala; DEC C |
| Mudança de SoT implícita | Violação governança | Guardrail: docs/ SoT até DEC C explícita |

## 4) Lacunas/riscos

- `[LACUNA]` Gatilhos quantitativos de escala não definidos.
- `[LACUNA]` Política de sincronização (se híbrido) não especificada.
- `[LACUNA]` Dono operacional de espelho externo não definido.

## 5) Próximas ações

| Ação | Responsável sugerido | Classe | Condição |
|---|---|---|---|
| Manter docs/ como SoT | PM/Todos | B/vigente | Contínuo |
| Definir gatilhos de escala mensuráveis | PM/TL | B | Antes de eventual C |
| Submeter adoção/mudança de SoT | Mantenedor | C | CR-010-C/DEC-027 |

## 6) Resumo de evidência

| Item | Evidência | Estado |
|---|---|---|
| ATA R3 (CR-010-C citado) | `docs/historico/ata-r3-consenso-d1-d12-2026-11-22.md` | condicional |
| DEC-006(vi) / DEC-027 | `.agents/DECISIONS.md` e corpos em `.agents/decisions/` (ver índice) | vigentes |
| AGENTS.md regra tracker | `AGENTS.md` "PROIBIDO: assumir board/issue tracker externo existente..." | vigente |
| CR-010-C (este draft) | este arquivo | condicional, pré-C, não adota |

## 7) Pacote de decisão Classe C

```json
{
  "decisao_solicitada": "Decidir manter docs/ como SoT de tracking ou adotar modelo híbrido com docs/ SoT + espelho externo aditivo (GitHub Issues/Projects), sem mudança imediata de SoT para ferramenta externa.",
  "decidido_por_sugerido": "Mantenedor (Lucinei) com parecer PM+TL+PO; Classe C obrigatória",
  "evidencias_minimas": [
    "docs/historico/cr-010-c-avaliacao-ferramenta-tracking-v0.md",
    "docs/historico/ata-r3-consenso-d1-d12-2026-11-22.md",
    ".agents/DECISIONS.md (DEC-006(vi), DEC-027, CR-010-C)",
    "AGENTS.md regra de board/issue tracker externo",
    "Gatilhos de escala documentados (se houver)",
    "Análise de custo/sincronização/lock-in atualizada"
  ],
  "criterios_verificaveis": [
    "docs/ permanece SoT salvo DEC Classe C explícita em contrário",
    "Nenhuma adoção externa sem DEC Classe C",
    "Se híbrido: política de sincronização, dono, exportação e anti-drift definidos",
    "Espelho externo nunca é SoT imediato",
    "Critérios de rastreabilidade, acesso, backup, lock-in e auditoria avaliados"
  ],
  "tradeoffs": [
    "docs/ apenas: baixo lock-in e alta auditoria, menor ergonomia em escala",
    "GitHub Issues/Projects: melhor workflow, maior lock-in/risco de drift",
    "Híbrido: equilíbrio, custo recorrente de sincronização"
  ],
  "nao_bloqueia_desenvolvimento_porque": "Tracking em docs/ já é a trilha vigente e suficiente no estado atual; adoção externa é otimização de escala, não pré-requisito para execução B autorizada.",
  "rollback_condicao": "Se adoção híbrida/externa causar drift, perda de rastreabilidade ou custo excessivo, suspender espelho externo, retornar a docs/ como única fonte operacional e registrar adendo append-only; dados externos devem ser exportáveis.",
  "prazo_sugerido_sem_SLA": "Sem SLA. Sugerido: reavaliar quando gatilho de escala for observado ou quando custo de coordenação documental superar benefício."
}
```