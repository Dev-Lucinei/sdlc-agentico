---
title: "DEC-046: Desbloqueio da Trilha C (F-ÚNICO-2) — 1A, 2A, 3A, 4B"
date: "2026-11-29"
project: "sdlc-agentico"
source: "Mantenedor/PO (Classe C) + code-implementer (execução B)"
status: "vigente (Classe C)"
---

# DEC-046 — Desbloqueio da Trilha C (F-ÚNICO-2): 1A, 2A, 3A, 4B

**Classe:** C (decisão humana obrigatória)  
**Data da decisão:** 2026-11-29  
**Decided_by:** Lucinei (Mantenedor/PO)  
**Aprovação explícita:** registrada na sessão de orquestração em 2026-11-29, mensagem do usuário: "aprovado" para executar o plano v3.1 de `DEC-046` (escopo 1A, 2A, 3A, 4B). Esta entrada registra o ato Classe C; execução ≠ completed ≠ approved além do escopo explicitamente decidido.

## Contexto

Plano canônico executado: `~/.gemini/antigravity-cli/brain/522b34cb-d311-4292-bf3d-509f43ea1ec9/plano-desbloqueio-trilha-c-dec-046.md` (v3.1, 2026-11-29). Evidência base revalidada em 2026-11-29 antes da execução: `make audit` exit 0 (482 passed, 88.36%), `make audit-g2` exit 0, `python3 tools/generate_painel_status.py --check` PASS (pinagem informada no plano; execução final desta entrega registrada na seção Evidência).

Escopo estrito: 1A, 2A, 3A, 4B. Fora de escopo: E4, G3 verde/marco verde, CR-009-C, CR-010-C, alteração de `fail_under`, promoção por inferência.

## 1A — Tabela verificável LAC-IDEMP-02..05

| Lacuna | Evidência de código | Teste(s) verificador(es) na suíte | Resultado esperado (verificado na execução pinada) |
|---|---|---|---|
| **LAC-IDEMP-02** (`tasks.idempotency_key` + dedupe atômico) | `src/persistence/_db.py`, `src/persistence/_types.py`, `src/runner.py`, `src/sdlc_cli/run_task.py`, `src/sdlc_mcp/tools/run_task.py` | `tests/test_task_idempotency_d4.py::test_migracao_aditiva_db_antiga_ganha_coluna_e_indice_sem_perder_dados`, `test_insert_task_mesma_key_mesma_identidade_deduplica`, `test_insert_task_conflito_mesma_key_task_id_diferente_bloqueia`, `test_runner_deduplica_por_task_idempotency_key`, `test_cli_run_task_task_idempotency_key_dedup` | Migração aditiva preserva dados; reentrega com mesma key deduplica (`deduplicated=True`); conflito de identidade bloqueia sem fusão silenciosa. |
| **LAC-IDEMP-03** (filtro `keyless_only` em `list_events` e exposição de chave em `list_tasks`) | `src/persistence/_db.py` (`list_events(keyless_only=...)`, `list_tasks`) | `tests/test_persistence.py::test_list_events_keyless_only_retorna_apenas_keyless_ordenado`, `test_list_events_keyless_only_e_idempotency_key_mutuamente_exclusivos`; `tests/test_task_idempotency_d4.py::test_get_task_list_tasks_expoem_idempotency_key` | Filtro `keyless_only=True` retorna apenas eventos sem chave; combinação inválida rejeitada; `list_tasks` expõe `idempotency_key`. |
| **LAC-IDEMP-04** (`transition_task` com `idempotency_key` determinística e log explícito) | `src/state.py` (`transition_task`) | `tests/test_idempotency_e2e.py::test_transition_task_dedupe_deterministico_sem_event_id_explicito`, `test_transition_task_idempotency_key_explicita_vence`, `test_transition_task_correlacoes_distintas_nao_deduplicam` | Chave explícita prevalece; ausência deriva chave determinística por correlação; correlações distintas não colidem; falha de log emite WARNING + métrica. |
| **LAC-IDEMP-05** (helper de dedupe no consumidor) | `src/persistence` (`dedupe_events_by_key`) | `tests/test_persistence.py::test_dedupe_events_by_key_colapsa_duplicatas_mantendo_primeira`, `test_dedupe_events_by_key_preserva_keyless_sem_colapsar`, `test_dedupe_events_by_key_puro_nao_muta_entrada` | Colapsa duplicatas mantendo 1ª ocorrência, preserva eventos keyless e não muta a lista de entrada. |

## 2A — Promoção do DRAFT para ADR-009

Promove-se `docs/archive/adr/core/DRAFT-criterio-completed-e-dod-g2-g3.md` para `docs/archive/adr/core/ADR-009-criterio-completed-dod-g2-g3.md` com `status: accepted (DEC-046, 2026-11-29, Classe C)`. O DRAFT recebe aviso de `superseded`. Esta promoção **não declara G3 verde**; apenas estabelece o critério/DoD aceito como contrato documental.

## 3A — Mini-contrato mensurável dos 4 KPIs (contrato aceito)

Aceita-se o mini-contrato de KPIs mínimos no ADR-009, ancorado em telemetria local (`src/application/metrics.py`, `src/sdlc_cli/metrics.py`, `.agents/DECISIONS.md`) e sem plataforma externa. **KPIs humanos/valor permanecem `null` até schema/fonte estruturada existir**; sem inferência por texto livre. `rework_iterations_technical` pode ser derivado de `reexecution_runs`; `lead_time_technical_ms` é separado de `lead_time_value_days`.

## 4B — Itens explicitamente mantidos fora de escopo

Mantidos **não aprovados / bloqueados / não declarados**: E4 (aceite de valor), G3 verde/marco verde, CR-009-C (LangGraph), CR-010-C (tracking externo para escala). Nenhuma promoção por inferência.

## Consequências

- `LAC-IDEMP-02..05` passam a estado **RESOLVIDAS** com evidência verificável nominal (1A).
- Critério operacional de `completed` e DoD G2→G3 deixam de ser draft e passam a ADR-009 accepted (2A), sem declarar G3 verde.
- Contrato mínimo de KPIs aceito (3A), com lacuna explícita de instrumentação humana/valor (`null` até schema estruturado).
- `generate_painel_status.py` torna-se fonte determinística para derivação DEC-046-aware dos campos de agregação/lacunas/pendências quando DEC-046 está vigente; sem DEC-046, comportamento idêntico ao atual.
- Painel e JSON ficam consistentes e regeneráveis por script.

## Evidência pinada (execução)

- **Commit base:** `584aabf` (HEAD no início da execução, 2026-11-29)
- **Data/hora execução:** 2026-11-29 (sessão de orquestração local)
- **Ambiente:** Linux, repo `/home/lucinei/projetos/sdlc-agentico`, branch `master`
- **Aprovação Classe C:** mensagem explícita "aprovado" do Mantenedor/PO na sessão de 2026-11-29
- **Comandos/evidência final:** ver Resumo do Subagente da execução e seção "Verificação" no pacote de entrega (commit final, exit codes de `generate_painel_status.py --check`, pytest alvo, `make audit`, `make audit-g2`).

## Adendo de rastreabilidade

- Promoções futuras (E4, G3 verde, CR-009-C, CR-010-C) exigem decisões Classe C próprias.
- `DEC-033` resolveu LAC-IDEMP-01; `DEC-046` fecha o remanescente LAC-IDEMP-02..05 com evidência nominal.
