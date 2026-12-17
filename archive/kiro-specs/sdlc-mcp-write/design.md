# Design: `sdlc_run_task` & `sdlc_replay_task` via MCP (PROD-04)

> **Status:** aprovado (DEC-043, 2026-11-24)
> **Fase:** PROD-04 — Write MCP + Paridade Operacional

---

## 1. Arquitetura (Thin Adapters)

- `src/sdlc_mcp/tools/run_task.py` → valida parâmetros + `db_path` + bloqueia `executor="command"` → delega para `src.runner.run_task()` → anexa `human_action_required` (DEC-039) se `task_status == "blocked"`.
- `src/sdlc_mcp/tools/replay.py` → valida `task_id` + `db_path` → delega para `open_readonly`, `get_task`, `list_events_for_task` (`src/sdlc_cli/_readonly.py`).
- `src/sdlc_mcp/tools/__init__.py` → registra ambas as ferramentas em `READONLY_TOOLS_SCHEMAS` (mantendo alias por compatibilidade) / `TOOL_HANDLERS`.
