---
title: "DEC-045 — Hardening arquitetural, interfaces e documentação (SDLC Agêntico)"
date: "2026-11-25"
project: "sdlc-agentico"
status: "vigente"
classe: "C"
decided_by: "Lucinei (Mantenedor)"
human_interaction_ref: "Aprovação explícita via ask_question em 2026-11-25T12:41:04-03:00 (A1, B1, C1 + desbloqueio Wave 1)"
source: "orquestrador + análise @arch-analyst/@explore (2026-11-25)"
---

## DEC-045 (rascunho) — Hardening arquitetural, interfaces e documentação (SDLC Agêntico)

- **Data (proposta):** 2026-11-25
- **Classe:** C (proposta; decisão final apenas pelo Mantenedor)
- **Contexto:** auditoria técnica apontou 17 achados (duplicidade/entrypoint `sdlc_cli`, imports `from src.*`, validação de contrato `jsonschema` não declarada, hardening MCP inconsistente, thresholds divergentes, etc.). O spec `/.kiro/specs/sdlc-architecture-hardening/` (requirements/design/tasks) foi ajustado para conter T0 com decisões binárias A/B/C, inventários e critérios operacionais antes da execução das Waves 1–3. Este DEC registra as decisões T0 propostas para aprovação.

### Decisão A — Política do entrypoint `sdlc_cli/` raiz (RF-001 / T1)
**Opções (binárias):**
- **A1 (proposto):** Manter `sdlc_cli/` na raiz como **shim explícito documentado e testado**, delegando para `src/sdlc_cli`. `pyproject.toml` deve configurar descoberta de pacotes a partir de `src/` e o fluxo documentado deve explicar execução via `python3 -m sdlc_cli`/`python3 -m src.sdlc_cli` conforme necessário. Preservar `sdlc_cli/__main__.py` como shim (sujeito a testes de paridade).
- **A2:** Remover `sdlc_cli/` raiz e exigir **`pip install -e .`** (com `[project]`/setuptools configurado para `src/`) como forma suportada; documentar comandos canônicos pós-instalação e remover o shim.

**Decisão final (Classe C, 2026-11-25):** **A1 aprovado** por Lucinei (Mantenedor) — manter `sdlc_cli/` na raiz como shim explícito documentado/testado + configurar `src/` no `pyproject.toml`.

### Decisão B — Threshold em `src/quality_gates.py` vs `pyproject.toml` (RF-014 / T4)
**Opções (binárias):**
- **B1 (proposto):** Em `src/quality_gates.py`, ler `tool.coverage.report.fail_under` do `pyproject.toml` via `tomllib` (com fallback documentado se o arquivo não existir no contexto), tratando esse valor como fonte alinhada ao gate de build; atualizar `tests/test_quality_gates.py` e testes dependentes conforme necessário.
- **B2:** Manter `MIN_COVERAGE_PERCENT = 50.0`, mas **renomear/documentar** como `RUNTIME_MIN_COVERAGE` (regra de negócio por tarefa) distinta de `BUILD_FAIL_UNDER` (lido do `pyproject.toml`/gates de build), sem alterar o default atual sem novo DEC específico.

**Impacto:** alterar default para 80 em runtime pode quebrar testes que assumem 50–80; B1 exige revisão/testes. **Decisão final (Classe C, 2026-11-25):** **B1 aprovado** por Lucinei (Mantenedor) — ler `tool.coverage.report.fail_under` do `pyproject.toml` via `tomllib` em `src/quality_gates.py`, atualizando testes dependentes.

### Decisão C — `schema_version` em respostas MCP (RF-009 / T8)
**Opções (binárias):**
- **C1 (proposto):** Incluir `"schema_version": "1.0"` no **JSON raiz** retornado em `content[0].text` das **7 tools MCP** (`sdlc_get_task_status`, `sdlc_list_tasks`, `sdlc_audit_task`, `sdlc_get_metrics`, `sdlc_ingest_plan`, `sdlc_run_task`, `sdlc_replay_task`); documentar contrato em `docs/50-manual-operacional-cli.md` (local canônico único); revisar/atualizar `tests/test_mcp_contract.py` e `tests/test_mcp_write.py`.
- **C2:** Não introduzir `schema_version` agora (adiar) e registrar nova lacuna/DEC.

**Decisão final (Classe C, 2026-11-25):** **C1 aprovado** por Lucinei (Mantenedor) — incluir `"schema_version": "1.0"` no JSON raiz retornado em `content[0].text` das 7 tools MCP e atualizar testes/docs.

### Escopo e restrições (reiterar)
- Este DEC cobre apenas as decisões T0 (A/B/C). Execução das Waves 1–3 segue o spec `sdlc-architecture-hardening` e exige `make audit-g2` verde entre ondas, respeitando NFRs (sem regressão, retrocompatibilidade onde aplicável, sem promover status de valor sem aceite humano).
- Itens fora de escopo permanecem conforme `requirements.md` §7 (LangGraph dormente, sem CI externo, sem HTTP remoto no MCP, sem promoção automática de `approved`/`accepted`).

### Efeito após aprovação (se aprovado)
- Registrar decisões escolhidas (A1/A2, B1/B2, C1/C2) substituindo “PENDENTE” e preencher `decided_by`/`human_interaction_ref`.
- Atualizar `.agents/DECISIONS.md` (adicionar linha DEC-045 no índice) e regenerar painel via `python3 tools/generate_painel_status.py` (seguindo governança do repo).
- Desbloquear Wave 1 do plano de hardening conforme decisões fechadas.

### Notas
- Rascunho gerado em 2026-11-25. Não promova este arquivo a “vigente” sem decisão humana explícita do Mantenedor.