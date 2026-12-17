---
title: "ADR-009 — Critério operacional de `completed` e DoD de saída G2→G3 (Fase 2, F2.7-téc)"
date: "2026-11-29"
project: "sdlc-agentico"
source: "DEC-046 (Classe C, 2026-11-29) — promoção do DRAFT F2.7-téc"
status: "accepted (DEC-046, 2026-11-29, Classe C)"
---

# ADR-009 — Critério operacional de `completed` e DoD de saída G2→G3

> **Status:** `accepted` por **DEC-046 (2026-11-29, Classe C, decided_by: Lucinei/Mantenedor/PO)**. Promovido a partir de `docs/archive/adr/core/DRAFT-criterio-completed-e-dod-g2-g3.md` (rascunho não numerado, 2026-11-18, F2.7-téc). Esta aceitação **não declara G3 verde/marco verde**, **não aprova E4**, **não aprova CR-009-C/CR-010-C**, e **não altera `fail_under`**. Execução ≠ `completed` ≠ `approved`.

**Classe de autonomia da promoção:** C (decisão humana explícita registrada em DEC-046). Edições documentais associadas: Classe B.

## a. Contexto

- **Lacuna do critério operacional de `completed`:** a semântica canônica `done ⇏ completed ⇏ approved` está fixada (ADR-005 `accepted`, DEC-020; Contrato Canônico v1.0.0 §(iii)/(iv), adotado por DEC-021, 2026-11-17), mas o **critério operacional exato** de `completed` no tracking alvo (`docs/` como trilha, DEC-006(vi); sem board/tool — DEC-027) permanecia `[LACUNA]` aberto desde `docs/archive/legacy/41-agentstate-esquema-v0.md` §4.1, `docs/archive/legacy/48-contrato-canonico-v1-0-0.md` §(iv)/§(vi) e DEC-024/DEC-030. DEC-046 fecha essa lacuna ao aceitar este ADR.
- **DoD de saída da fatia G2→G3:** os gates G2/G3 estão descritos em `docs/archive/legacy/30-arquitetura-tech-lead-baseline-v0.md` e o gate executável `make audit-g2` foi materializado (DEC-032 F2.1-téc), porém faltava DoD binário e verificável para saída G2→G3. DEC-046 aceita este DoD sem declarar G3 verde.
- **DEC-032 (2026-11-18, Classe C)** autorizou F2.7-téc (draft não numerado). **DEC-046 (2026-11-29, Classe C)** promove o draft a ADR-009 accepted, fecha LAC-IDEMP-02..05 (1A) e aceita o contrato mínimo de KPIs (3A).
- **Taxonomia vigente (não alterada):** `done/blocked/partial` = execução de subagente (nunca implica `completed` nem `approved`); `completed` = operacional/OPS do sistema; `approved` = valor, exclusivo do PO (Decision/Acceptance com `evidence` + `decided_by` + `decided_at`).

## b. Decisão — Critério operacional de `completed` (ACEITO)

`completed` é o **estado operacional/OPS do SISTEMA** — não é estado de execução de subagente e não é estado de valor. Uma tarefa/incremento transita para `completed` quando **todos** os itens abaixo se verificam:

1. **Execução `done` com evidência verificável referenciada** — resumo(s) de subagente em `done` com `evidence_refs` não vazio, rastreável ao item (trilha `docs/`, DEC-006(vi)).
2. **Gates aplicáveis verdes** — `make audit-g2` com exit 0 (ruff + mypy `src` + pytest com cobertura ≥ `fail_under` lido do `pyproject.toml` + SAST `ruff --select S src/`), e `make audit` exit 0 quando aplicável ao item. Thresholds **sempre** lidos do `pyproject.toml` do projeto-alvo (`fail_under` vigente: 80, ratificado DEC-036; o rascunho de 2026-11-18 citava `50` como valor histórico vigente à época) — nunca hardcodados, nunca alterados por este ADR.
3. **Integridade do event log verificada** — `verify_chain().ok == True` (`src/persistence.py`, `ChainVerificationResult.ok`), quando o item toca persistência/event log; para itens sem superfície de persistência, este item é `N/A` justificado explicitamente (não silenciosamente).
4. **Consistência documental** — `docs/README.md` (índice), artefatos numerados relevantes e `.agents/schemas/painel-status.json` consistentes com a realidade do repositório; zero divergência conhecida índice ↔ numerados ↔ painel; lacunas remanescentes registradas explicitamente como `[LACUNA]`.
5. **Decisão Classe C humana registrada quando o item for Classe C** — decisão do Mantenedor/PO registrada em `.agents/DECISIONS.md` (ou corpo correspondente em `docs/archive/decisions/`) **antes** de qualquer marca de fechamento que implique aceite. **Sem decisão Classe C registrada, o item alcança no máximo `completed` — NUNCA `approved`.**

**Mapeamento (execução → operação → valor):**

```
subagente done  →  (gates + integridade + docs consistentes)  →  completed  →  (PO Decision/Acceptance)  →  approved
   (execução)              (itens 1–4 deste critério)            (OPS)            (item 5; só p/ valor)      (valor)
```

- `completed ≠ approved`; `approved` nunca ocorre por inferência de gates, testes, cobertura ou execução.
- `done ⇏ completed`: execução concluída não fecha o item no sistema operacional sem os itens 2–4.
- `completed ⇏ approved`: item concluído operacionalmente permanece `pending` para valor até decisão do PO.
- Nenhuma transição entre camadas é automática (Contrato v1.0.0 §(iii); ADR-005).

**Quem marca `completed`:** itens 1–4 verificáveis por gate automatizado e/ou humano/mantenedor (necessário, não suficiente para Classe C). Item 5 é **sempre humano** (Mantenedor/PO), com registro. Agente de execução nunca escreve `approved` nem "aprova" Classe C. **Default vigente:** autoridade para marcar `completed` é o **Mantenedor** (humano), apoiado em evidência automatizada para itens 1–4.

## c. Decisão — DoD de saída G2→G3 (fatia técnica da Fase 2) (ACEITO)

> **ACEITO como critério/DoD. G3 "verde"/operacional NÃO é declarado por este ADR.** Promoção de semáforo/marco (G3 verde, piloto multi-papel como marco) é Classe C futura (DEC-032 §(d), DEC-046 4B).

DoD de saída da fatia técnica G2→G3 — cada item é binário (`pass`/`fail`) e verificável:

| # | Item do DoD | Gate DEC-032 | Evidência esperada |
|---|---|---|---|
| 1 | `make audit-g2` com **exit 0** (ruff + mypy `src` + pytest cobertura ≥ `fail_under` lido do `pyproject.toml` + SAST `ruff --select S src/`) | G-F2-2 | Saída do target com `fail_under` impresso pelo próprio Makefile |
| 2 | `make audit` com **exit 0** (G0–G3 + verificação de `pyproject.toml`; fail-closed exit 6 se ausente) | G-F2-2 | Saída do target `audit` |
| 3 | `verify_chain()` **testado**, incluindo **teste negativo de corrupção** (event log adulterado ⇒ `ok == False` / `strict=True` levanta `PersistenceIntegrityError`) | G-F2-2 | Testes em `tests/` cobrindo caminho feliz e corrupção |
| 4 | **Reentrega at-least-once com dedupe comprovado** (idempotência/dedupe e2e; ADR-003) | G-F2-1 / G-F2-2 | Teste e2e demonstrando dedupe por `idempotency_key` |
| 5 | **Logs JSON com `correlation_id` em 100% dos envelopes de teste** (observabilidade mínima, sem backend externo; ADR-007; `src/observability.py`) | G-F2-2 | Asserção de presença de `correlation_id` nos envelopes/eventos de teste |
| 6 | **mypy incremental endurecido** (overrides por módulo) **sem alterar `fail_under`** nem thresholds | G-F2-2 | Config mypy; `git diff` sem alteração de `fail_under` |
| 7 | **Auditoria G3 registrada com evidência** — ADRs revistas, trilha `docs/` percorrida, `verify_chain()` executado e referenciado | G-F2-4 | Registro da auditoria com referências verificáveis |
| 8 | **Painel/README/JSON consistentes** — `docs/00-painel-gerencial-consolidado.md`, `docs/README.md` e `.agents/schemas/painel-status.json` sem divergência entre si nem com artefatos numerados relevantes | G-F2-4 | Checagem cruzada documentada / `generate_painel_status.py --check` |
| 9 | **Zero divergência conhecida índice ↔ numerados ↔ painel** (ou divergências registradas explicitamente como `[LACUNA]` com dono) | G-F2-4 | Lista vazia ou lacunas explicitadas com dono |
| 10 | **Toda dívida técnica registrada com dono** (quem, o quê, prazo/marco ou `[LACUNA]`) | G-F2-1 / G-F2-4 | Registro de dívida com dono explícito |
| 11 | **G-F2-1 (processo):** F2.1 + F2.2 remanescente `done` com evidência; **G-F2-3 (valor):** Decision/Acceptance do PO por incremento — **nunca por inferência** | G-F2-1 / G-F2-3 | Resumos de subagente `done` + decisões PO registradas |

Regras: cada item é `pass`/`fail` ("quase" = `fail`); N/A exige justificativa explícita; satisfazer este DoD **não** declara G3 verde, não promove semáforo, não promove KPIs/visão/MVP, não fecha E4; G-F2-3 é sempre decisão do PO/Mantenedor; `fail_under` lido do `pyproject.toml` (nunca hardcodado; valor histórico do rascunho: 50; valor vigente ratificado: 80, DEC-036/DEC-045).

## d. Mini-contrato mínimo de telemetria dos 4 KPIs (DEC-035 §d / DEC-046 3A)

Contrato aceito para coleta/representação local (sem plataforma externa). **KPIs humanos/valor permanecem `null` até existir schema/fonte estruturada; sem inferência por texto livre.**

| KPI | Campo / identificador | Fonte canônica | Fórmula / coleta | Unidade | Janela | Política de ausência |
|---|---|---|---|---|---|---|
| **Tempo de revisão humana** | `human_review_min` | Futuro schema estruturado (registro de revisão/decisão com timestamps) | `decided_at - submitted_at` | `min` | Por demanda/sessão | **`null` até existir schema/fonte estruturada** com `submitted_at` e `decided_at`; não inferir por texto livre. |
| **Iterações de retrabalho** | `rework_iterations_technical` / `rework_iterations_human` | Técnico: `collect_metrics(db)["totals"]["reexecution_runs"]`; Humano: futuro schema estruturado de rodadas pós-gate | Técnico: contagem de reexecuções por entrega/task; Humano: rodadas corretivas pós-gate | `count` | Por tarefa/entrega | Técnico: `0` se sem reexecução; `null` se DB ausente. **Humano: `null` até existir schema/fonte estruturada**. |
| **Taxa de aceite pelo PO** | `po_acceptance_rate` | Futuro schema estruturado derivado de decisões de valor/aceite PO | `accepted / (accepted + rejected)` | `ratio (0.0..1.0)` | Acumulada por ciclo | **`null` até existir schema/fonte estruturada**; quando existir, `null` se denominador `0`. Não inferir de status narrativo. |
| **Lead time técnico** | `lead_time_technical_ms` | `collect_metrics(db)["lead_time_ms"]` (alias técnico: `lead_time_technical_ms`) | `finished_at - started_at` | `ms` | Por task | `null` se timestamps ausentes/incompletos; sem fallback sintético. |
| **Lead time de valor/decisão** | `lead_time_value_days` | Futuro schema estruturado de demanda/decisão de valor | `decided_at - created_at` | `dias` | Por demanda/decisão | **`null` até existir schema/fonte estruturada** com `created_at` e `decided_at`; sem fallback sintético. |

**Regra:** campos humanos/valor não ganham valor fabricado. O contrato pode ser aceito antes da instrumentação; a coleta passa a ser exigível quando o schema/fonte for implementado. Lead time técnico (ms, execução/task) **não** é confundido com lead time de valor/decisão (dias, demanda/decisão).

## e. Consequências

- O critério operacional de `completed` deixa de ser `[LACUNA]` e passa a ser referência canônica aceita (DEC-046).
- O DoD G2→G3 passa a ser checklist vinculante aceito para a fatia técnica da Fase 2, com verificação binária e evidência — **sem declarar G3 verde**.
- O contrato mínimo de KPIs (3A) está aceito; instrumentação humana/valor permanece pendente de schema estruturado (`null`).
- **Não muda:** `approved` exclusivo do PO; E4 fora de escopo; thresholds inalterados; taxonomia `done ⇏ completed ⇏ approved`; sem CI externo/LangGraph/tracking externo promovidos; promoção de semáforo/G3 verde = Classe C.

## f. Lacunas e questões abertas

1. **Critério exato de "gates aplicáveis verdes" para itens documentais puros** — `[LACUNA]`.
2. **Periodicidade da auditoria G3** — `[LACUNA]` (depende de Classe C futura).
3. **Relação com D-V0-05 / DEC-021:** `completed` permanece semântica operacional; incorporação normativa no Contrato v1.0.0 seria Classe C. `[LACUNA]`.
4. **Autoridade para marcar `completed` além do Mantenedor** — default Mantenedor; formalização futura. `[LACUNA]`.
5. **Interação com DEC-032 §(c) G-F2-4:** consistência painel/README/JSON é gate de fechamento; atualização efetiva depende de propagação do fecho.
6. **Instrumentação de KPIs humanos/valor:** requer schema/fonte estruturada antes de coleta; até lá `null`. `[LACUNA]`.
7. **Critério para "N/A justificado" do item 3 (integridade):** julgamento caso a caso do Mantenedor até regra objetiva. `[LACUNA]`.

## g. Alternativas consideradas e rejeitadas

1. **`completed` = sinônimo de `done`** — rejeitada (viola ADR-005/Contrato v1.0.0).
2. **`completed` por inferência de gates, sem humano, inclusive para Classe C** — rejeitada.
3. **Não definir nada (manter lacuna)** — rejeitada.
4. **Declarar G3 verde/operacional neste ADR** — rejeitada (fora de escopo; Classe C).
5. **Manter como DRAFT não numerado** — rejeitada após DEC-046.

## Fontes consultadas (2026-11-18 / 2026-11-29)

- `docs/archive/legacy/41-agentstate-esquema-v0.md`, `docs/archive/legacy/48-contrato-canonico-v1-0-0.md`, `docs/archive/legacy/30-arquitetura-tech-lead-baseline-v0.md`, `docs/00-painel-gerencial-consolidado.md`
- `.agents/DECISIONS.md` (DEC-021/022/024/030/032/033/035/036/044/045/046)
- `docs/archive/adr/core/ADR-005-modelo-estados-autonomia.md`, `ADR-006-qualidade-incremental-gates.md`, `ADR-003-idempotencia.md`, `ADR-007-observabilidade.md`
- `src/persistence.py` (`verify_chain`), `src/observability.py`, `src/application/metrics.py`, `src/sdlc_cli/metrics.py`, `Makefile`, `pyproject.toml`
- Plano v3.1: `~/.gemini/antigravity-cli/brain/522b34cb-d311-4292-bf3d-509f43ea1ec9/plano-desbloqueio-trilha-c-dec-046.md`

## Evidências

- DRAFT promovido: `docs/archive/adr/core/DRAFT-criterio-completed-e-dod-g2-g3.md` (superseded por este ADR).
- Decisão de promoção: `DEC-046` (2026-11-29, Classe C, Mantenedor/PO).
- Evidência de verificação: ver DEC-046 e Resumo do Subagente da execução.
