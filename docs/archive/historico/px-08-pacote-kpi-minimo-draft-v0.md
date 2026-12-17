---
title: "PX-08 — Pacote mínimo de KPIs (DRAFT PRÉ-C, D7, GATE-D7-KPI)"
date: "2026-11-22"
project: "sdlc-agentico"
source: "ATA R3 D7/GATE-D7-KPI; DEC-030; docs/10-produto-visao-v0.md"
status: "condicional"
classe_autonomia: "B"
px: "PX-08"
---

> **HISTÓRICO/ARQUIVADO — consulta sob demanda.** Não é fonte de verdade vigente; preservado para rastreabilidade. Estado atual: ver `docs/00`, `docs/README.md`, `.agents/DECISIONS.md`, `AGENTS.md`.

# PX-08 — Pacote mínimo de KPIs (DRAFT PRÉ-C, D7, GATE-D7-KPI)

> **Guardrail (obrigatório):** Artefato documental Classe B, `condicional`. **DRAFT PRÉ-C — NÃO APROVA KPIs.** **Não promove status** a `approved/accepted/completed`. **Não infere decisão Classe C.** Execução ≠ completed ≠ approved. KPIs permanecem **não aprovados** até DEC Classe C explícita. Nenhum target é aprovado neste artefato.

## 1) Decisão/Contexto

- **D7 = B, `decidido_com_ressalva`** (ATA R3, `docs/historico/ata-r3-consenso-d1-d12-2026-11-22.md`, D7): KPIs não aprovados; DEC Classe C + ≥2 ciclos reais + definição operacional antes de target.
- **GATE-D7-KPI = pendente** (ATA R3, §6): KPIs não aprovados; DEC Classe C + ≥2 ciclos reais + definição operacional antes de target.
- **DEC-030** (Classe C, 2026-11-18): aceite de valor E1–E3; E4 fora do escopo e não aprovado; KPIs não instrumentáveis (lacuna mantida).
- **docs/10** (`docs/10-produto-visao-v0.md`): visão/produto contém tratamento de KPIs como lacuna/não instrumentável no baseline vigente.

## 2) Escopo

### Incluído
- Propor pacote mínimo de dicionário operacional de KPIs candidatos.
- Definir fórmula, fonte, janela, responsável, limitações e risco de Goodhart por KPI candidato.
- Exigir >=2 ciclos reais antes de qualquer target.
- Preparar pacote de decisão Classe C (sem aprovação).

### Não-escopo
- Aprovar KPIs, targets, thresholds ou SLOs.
- Criar DEC Classe C.
- Inferir baseline numérica sem dados reais.
- Promover E4/KPIs/G3/approved.

## 3) Conteúdo principal

### 3.1 Dicionário operacional candidato (não aprovado)

| KPI candidato | Fórmula candidata | Fonte candidata | Janela candidata | Responsável sugerido | Limitações | Risco Goodhart |
|---|---|---|---|---|---|---|
| Tempo de revisão | `t_decisao - t_submissao` para item de revisão rastreado | Registro documental/ata/log com timestamps | Por ciclo/marco (a definir) | PM/PO | Timestamps podem estar ausentes; viés por complexidade | Otimizar para fechar rápido reduz qualidade da revisão |
| Retrabalho | `itens_reabertos / itens_concluidos` (definição de "reaberto" pendente) | Issues/PRs/atas/DECs com status rastreável | Por ciclo | PM/TL | Definição de retrabalho ambígua; pode capturar mudança legítima | Equipes evitam registrar retrabalho ou escondem reabertura |
| Taxa de aceite | `itens_aceitos_PO / itens_submetidos_aceite` | DEC/ata de aceite PO | Por ciclo/release | PO | Depende de disciplina de registro; amostra pequena | Pressão por aceitar para inflar taxa |
| Lead time | `t_entrega_valida - t_inicio_rastreado` | Registro de início/fim com evidência | Por ciclo | PM | Início/fim nem sempre rastreados; itens heterogêneos | Incentivo a fatiar artificialmente ou atrasar início formal |

### 3.2 Condições mínimas antes de target

- **>=2 ciclos reais** observados com coleta consistente.
- Definição operacional aprovada (Classe C) para cada KPI usado.
- Fonte de dados verificável e auditável.
- Limitações e risco Goodhart documentados.
- Nenhum target aprovado sem baseline observada.

### 3.3 Riscos

| Risco | Mitigação |
|---|---|
| Goodhart/gaming | Usar KPIs como sinal, não meta isolada; revisão qualitativa PO/PM |
| Baixa qualidade de dados | Exigir fonte rastreável e definição operacional |
| Amostra pequena | Exigir >=2 ciclos reais antes de target |
| Aprovação implícita | Guardrail explícito; DEC C obrigatória |

## 4) Lacunas/riscos

- `[LACUNA]` KPIs não aprovados/instrumentáveis (DEC-030, D7).
- `[LACUNA]` Fontes de dados operacionais não instrumentadas de ponta a ponta.
- `[LACUNA]` Definição de "ciclo real" e critérios de comparabilidade.

## 5) Próximas ações

| Ação | Responsável sugerido | Classe | Condição |
|---|---|---|---|
| Refinar dicionário operacional com fontes reais disponíveis | PO/PM | B | Antes de C |
| Coletar >=2 ciclos reais sem target | PM/PO | B | Instrumentação mínima |
| Submeter aprovação de KPIs/definições | Mantenedor/PO | C | Após >=2 ciclos e evidência |

## 6) Resumo de evidência

| Item | Evidência | Estado |
|---|---|---|
| ATA R3 D7/GATE-D7-KPI | `docs/historico/ata-r3-consenso-d1-d12-2026-11-22.md` | condicional |
| DEC-030 | `.agents/decisions/DEC-030-*.md` (ver índice) | accepted |
| docs/10 | `docs/10-produto-visao-v0.md` | partial/condicional |
| PX-08 (este pacote) | este arquivo | condicional, pré-C, não aprova |

## 7) Pacote de decisão Classe C

```json
{
  "decisao_solicitada": "Aprovar ou rejeitar dicionário operacional mínimo de KPIs candidatos (tempo de revisão, retrabalho, taxa de aceite, lead time) para instrumentação em ciclos reais, sem aprovação de targets nesta decisão salvo pacote separado com baseline >=2 ciclos.",
  "decidido_por_sugerido": "Mantenedor (Lucinei) com PO como dono de valor e PM/TL como apoio operacional/técnico; Classe C obrigatória",
  "evidencias_minimas": [
    "docs/historico/ata-r3-consenso-d1-d12-2026-11-22.md (D7, GATE-D7-KPI)",
    "docs/historico/px-08-pacote-kpi-minimo-draft-v0.md",
    ".agents/decisions/DEC-030-*.md (contexto de KPIs não instrumentáveis)",
    "docs/10-produto-visao-v0.md",
    "Definições operacionais finalizadas por KPI candidato",
    "Plano de coleta para >=2 ciclos reais"
  ],
  "criterios_verificaveis": [
    "Cada KPI com fórmula, fonte, janela, responsável e limitações definidos",
    "Risco Goodhart documentado por KPI",
    "Nenhum target aprovado sem >=2 ciclos reais observados",
    "Fonte de dados auditável/rastreável identificada",
    "DEC Classe C explícita antes de tratar KPI como aprovado"
  ],
  "tradeoffs": [
    "Medir cedo: visibilidade, mas risco de métrica ruim/Goodhart",
    "Adiar medição: evita ruído, mas mantém lacuna de gestão",
    "Poucos KPIs: menor custo, menor cobertura; muitos KPIs: overhead e gaming"
  ],
  "nao_bloqueia_desenvolvimento_porque": "Ausência de KPIs aprovados não impede execução técnica B/Classe C já decidida; apenas impede claims de melhoria/target aprovado.",
  "rollback_condicao": "Se KPI mostrar comportamento Goodhart, fonte inválida ou custo desproporcional, suspender uso do KPI, registrar adendo append-only e revisar definição antes de nova decisão C.",
  "prazo_sugerido_sem_SLA": "Sem SLA. Sugerido: avaliar após disponibilidade de fonte de dados e antes de propor qualquer target."
}
```