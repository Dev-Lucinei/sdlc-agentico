---
title: "PX-01 — Ressalva D1/D2 e BLK-R2-01 (LAC-IDEMP-03/05)"
date: "2026-11-22"
project: "sdlc-agentico"
source: "Ata R3 D1/D2/BLK-R2-01; aval delegado R3 D1-D12"
status: "condicional"
classe_autonomia: "B"
px: "PX-01"
---

> **HISTÓRICO/ARQUIVADO — consulta sob demanda.** Não é fonte de verdade vigente; preservado para rastreabilidade. Estado atual: ver `docs/00`, `docs/README.md`, `.agents/DECISIONS.md`, `AGENTS.md`.

# PX-01 — Ressalva D1/D2 e BLK-R2-01 (LAC-IDEMP-03/05)

> **Guardrail (obrigatório):** Este artefato é registro documental Classe B, `condicional`. **Não promove status** a `approved/accepted/completed`. **Sem claim de dedupe em produção/consumo/leitura sem wiring aprovado. Sem promoção E4/KPIs/G3/approved.** Execução ≠ completed ≠ approved. Não edita canônicos sensíveis, JSON derivado, `pyproject.toml`, gates/thresholds; não cria DEC.

## 1) Contexto

- **D1 = B, `decidido_com_ressalva`**: aceite técnico condicional sob ressalva (Ata R3, D1).
- **D2 = A, `decidido_com_ressalva`**: `dedupe_events_by_key` é puro/exportado/testado, **sem consumidor funcional em `src/`**; wiring bloqueado até critérios atendidos (Ata R3, D2).
- **BLK-R2-01 = condicional/ativo**: bloqueio condicional D1/D2 (Ata R3, §6).

Fonte: `docs/historico/ata-r3-consenso-d1-d12-2026-11-22.md` (condicional, Classe B).

## 2) Ressalva explícita

> **Sem claim de dedupe em produção/consumo/leitura sem wiring aprovado. Sem promoção E4/KPIs/G3/approved.**

Esta ressalva aplica-se a textos, resumos, evidências, comunicações e artefatos que possam ser interpretados como claim de dedupe efetivo em produção/consumo/leitura sem wiring aprovado e evidenciado conforme critérios de D2/PX-02.

## 3) Checklist in-repo de textos candidatos a revisão

Escopo da varredura (limitada, somente identificação; **nenhum canônico sensível editado nesta tarefa**): `docs/`, `.agents/DECISIONS.md`, `AGENTS.md`. Canônicos sensíveis inspecionados somente leitura: `docs/00-painel-gerencial-consolidado.md`, `docs/10-produto-visao-v0.md`, `docs/20-governanca-pm-plano-baseline-v0.md`, `docs/30-arquitetura-tech-lead-baseline-v0.md`, `docs/40-operacao-raci-repo-v0.md`, `docs/42-mapeamento-gates-makefile-v0.md`, `docs/48-contrato-canonico-v1-0-0.md`.

Comandos/evidência de varredura:

```bash
grep -rn --include='*.md' -iE 'dedup.*(producao|produção|consumo|leitura)|dedup.*em produ' docs/ .agents/DECISIONS.md AGENTS.md README.md
grep -rn --include='*.md' -iE 'aceite E4|E4.*aceit|KPI aprovado|KPIs? aprovados?|G3 concluído|G3 concluido|G3.*conclu[ií]d' docs/ .agents/DECISIONS.md AGENTS.md
grep -rn --include='*.md' -iE 'dedupe' docs/00-painel-gerencial-consolidado.md docs/10-produto-visao-v0.md docs/20-governanca-pm-plano-baseline-v0.md docs/30-arquitetura-tech-lead-baseline-v0.md docs/40-operacao-raci-repo-v0.md docs/42-mapeamento-gates-makefile-v0.md docs/48-contrato-canonico-v1-0-0.md
```

### 3.1 Candidatos identificados (revisão recomendada, sem edição nesta tarefa)

| Caminho | Trecho (resumo) | Motivo | Ação sugerida |
|---|---|---|---|
| `docs/30-arquitetura-tech-lead-baseline-v0.md` | Menções a "dedupe no consumidor", "idempotência... dedupe", "dedupe comprovado" (linhas identificadas na varredura: 75, 157, 179, 197, 208, 222, 252) | Texto de design/arquitetura pode ser lido, fora de contexto, como claim de wiring/consumo aprovado; não afirma wiring aprovado, mas é adjacente ao escopo BLK-R2-01. | Revisar redação em change set próprio com leitura integral do canônico; confirmar com TL/PM se cabe nota explícita de "design intent, não wiring aprovado em produção/consumo/leitura". **Não editar nesta tarefa.** |
| `docs/48-contrato-canonico-v1-0-0.md` | "dedupe de reentregas (R7)" / "dedupe no consumidor — R7" (linhas 33, 87, 197) | Contrato canônico normativo; descreve regra R7, não wiring de produção. Risco baixo, mas sensível por ser canônico. | Manter como regra contratual; se necessário, apenas esclarecer contexto em artefato separado. **Não editar nesta tarefa.** |
| `docs/00-painel-gerencial-consolidado.md` | DEC-033/LAC-IDEMP: "dedupe ATÔMICO..." e "implementação CONCLUÍDA (3f6a1ce)" (linhas 40, 53) | Registro factual de decisão/execução; não afirma dedupe em produção/consumo/leitura sem ressalva, mas usa linguagem de implementação concluída. | Revisar se leitura isolada pode ser interpretada como claim de wiring completo; confirmar com PM/TL. **Não editar nesta tarefa (canônico sensível).** |

### 3.2 Claims indevidos explícitos procurados

Padrões procurados: "dedupe...produção/consumo/leitura" como claim efetivo, "aceite E4", "KPI aprovado", "G3 concluído".

Resultado: **nenhum claim indevido explícito identificado na varredura limitada** para os padrões acima, exceto os próprios registros de ressalva na ata R3 (`docs/historico/ata-r3-consenso-d1-d12-2026-11-22.md`) que corretamente proíbem tais claims. Ocorrências de "E4 não aprovado", "KPIs não aprovados/não instrumentáveis", "G3 não declarado" foram observadas como negativas de controle (não indevidas).

## 4) Textos externos (fora do repo)

`[LACUNA]` — Escopo ambíguo e fora do repositório; requer confirmação do Mantenedor/Orchestrator antes de qualquer revisão. **Não executado nesta tarefa.**

## 5) Próxima ação

- **PX-02 (TL)**: formalizar proposta de wiring somente quando critérios atendidos: consumidor em `src/`, contrato I/O definido, teste de integração, `make audit-g2` verde, registro pré-implementação. Dependência: PX-01 (este registro) e critérios D2 atendidos. Não executar wiring nesta tarefa.
- **PM/Orchestrator**: confirmar se textos externos devem ser revisados e qual o escopo autorizado.
- **PM/TL**: se revisão de canônicos sensíveis for necessária, executar em change set separado com leitura integral e validação cruzada.
