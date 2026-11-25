# Tasks: PROD-04 (`sdlc_run_task` + `sdlc_replay_task` via MCP)

> **Status:** done (implementação concluída — aguarda aceite de valor PO, Classe C)
> **Criado:** 2026-11-24
> **Atualizado:** 2026-11-24 (PROD-04 concluída)
> **Fase:** PROD-04 — Write MCP + Paridade Operacional

---

## Definition of Done (DoD)

- [x] `DEC-043` registrada em `.agents/decisions/` e `.agents/DECISIONS.md` (`172f640`)
- [x] `.kiro/specs/sdlc-mcp-write/threat-model.md` publicado (`172f640`)
- [x] `src/sdlc_mcp/tools/run_task.py` implementado com validação `db_path` (`.db`, sem `..`), bloqueio de `executor="command"`, delegação para `src.runner.run_task()` e HITL DEC-039
- [x] `src/sdlc_mcp/tools/replay.py` implementado (read-only)
- [x] `tools/list` retorna 7 tools (`sdlc_get_task_status`, `sdlc_list_tasks`, `sdlc_audit_task`, `sdlc_get_metrics`, `sdlc_ingest_plan`, `sdlc_run_task`, `sdlc_replay_task`); `approve-task` ausente
- [x] `.agents/skills/sdlc-operator/SKILL.md` e `docs/50-manual-operacional-cli.md` atualizados com todas as 7 tools
- [x] `tests/test_mcp_write.py` e `tests/test_mcp_contract.py` verdes
- [x] `make audit-g2` exit 0 (379 passed, 88.61% cobertura)
