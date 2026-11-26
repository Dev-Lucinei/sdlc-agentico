---
title: "DEC-038 — Ratificação explícita do lote MEM v2 (destravamento com guardrails)"
date: "2026-11-23"
project: "sdlc-agentico"
source: "Mantenedor Lucinei (Classe C, ratificação humana explícita nesta sessão OpenCode)"
status: "vigente"
classe: "C"
decided_by: "Lucinei (Mantenedor)"
human_interaction_ref: "sessão OpenCode 2026-11-23 — ratificação humana explícita (prompt: \"execucao-dec-038-lote-mem-v2-destravamento-total\")"
---

## DEC-038 — Ratificação explícita do lote MEM v2 (destravamento com guardrails)

- **Data:** 2026-11-23
- **Classe:** C
- **Decidido por:** Lucinei (Mantenedor)
- **Referência:** ratificação humana explícita nesta sessão OpenCode (prompt: `execucao-dec-038-lote-mem-v2-destravamento-total`)
- **Status:** vigente (Classe C, escopo limitado ao lote MEM v2)

### a) Contexto

- O lote MEM v2 reuniu execução técnica e registros associados ao destravamento controlado, incluindo itens B e, sob guardrails explícitos, itens técnicos sensíveis D2/D4/LAC-IDEMP-02..05, E4 mínimo e KPIs mínimos.
- A ratificação humana explícita do Mantenedor foi necessária para formalizar o lote como decisão Classe C de escopo limitado, sem promover aceite de valor ou status fora do escopo decidido.

### b) Decisão

1. **Ratificado:** o lote MEM v2 para destravamento com guardrails **R1–R9**.
2. **Autorizada a execução B** e, sob guardrails explícitos, os itens técnicos sensíveis **D2/D4/LAC-IDEMP-02..05**, **E4 mínimo** e **KPIs mínimos**.
3. **Guardrails vigentes do lote:** manter **WIP=1**; `make audit-g2` verde; `fail_under` lido de `pyproject.toml`; sem alteração de contrato canônico incompatível; sem fusão silenciosa; sem backfill destrutivo.
4. **Não aprova (fora de escopo desta DEC):** aceite de valor de E4; targets/aprovação de KPIs; promoção de status; G3 verde; SoT externo; LangGraph; CI externo.

### c) Evidência

- **Commits no git (lote MEM v2, fatos observados):** `e9a8c46`, `7b3793c`, `d68fcd3`, `0cd1e47`, `aaa6e87`, `411ee28`, `d0b0ffa`, `60cc978`, `7cb6b38`, `fe543e1`, `069d823`, `04efc91` (registro pré-implementação docs finais) + registros associados no histórico do repositório.
- **Validação reportada no lote:** `make audit-g2` exit 0; **240 passed**; **81,19%** cobertura; `fail_under=80` lido de `pyproject.toml`.
- **Rastreabilidade:** histórico git e artefatos/decisões do repositório; esta DEC registra a ratificação formal, não reescreve decisões anteriores.

### d) Lacunas remanescentes

- **Aceite de valor E4/KPIs/targets permanece pendente** de decisão humana explícita (Classe C/PO conforme aplicável).
- **G3 não declarado** verde por esta DEC.
- **D2 wiring é defensivo** — sem claim de produção sem evidência operacional correspondente.

### e) Consequências

- `.agents/DECISIONS.md`: índice atualizado para DEC-001…DEC-038 (tabela-índice, cabeçalho/data e ponteiros).
- `docs/README.md` e `AGENTS.md`: referências factuais de contagem/range atualizadas para refletir DEC-038.
- Nenhum artefato é promovido a `approved`/`accepted`/`completed` por inferência desta DEC.
- Entradas anteriores do log (DEC-001…DEC-037) **NÃO reescritas** (append-only).

### f) Regra de ouro (mantida)

Execução ≠ `completed` ≠ `approved`. Esta DEC-038 **não** promove E4, KPIs/targets, G3, SoT externo, LangGraph, CI externo, nem qualquer outro artefato/status. Aceite de valor permanece ato exclusivo do PO/humano competente por decisão explícita registrada. Entradas anteriores do log (DEC-001…DEC-037) **NÃO reescritas** (append-only).
