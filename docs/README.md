# Docs — Kernel mínimo

**Carga ativa:** manter só este arquivo e `docs/00-painel-gerencial-consolidado.md`.

## Ativos
- `AGENTS.md` — regras operacionais do repo (autonomia A/B/C, evidência, gates).
- `docs/README.md` — este índice mínimo.
- `docs/00-painel-gerencial-consolidado.md` — telemetria/status (SoT volátil, §0).
- `.agents/DECISIONS.md` — índice de decisões (DEC-001..045); corpos em `docs/archive/decisions/` (sob demanda).
- `.agents/schemas/` — schemas machine-readable.

## Arquivo (fora do caminho ativo, não carregar por padrão)
- `docs/archive/historico/` — histórico/superseded.
- `docs/archive/legacy/` — canônicos/ADRs/docs legados (10,20,30,40,42,48,50,ONBOARDING, DECISIONS, decisions).
- `docs/archive/adr/` — ADRs core.
- `archive/kiro-specs/` — specs Kiro.

## Regras
- Sem stubs/cópias. Redução real.
- Evidência para `done`. Sem promoção `approved/accepted/completed` por inferência.
- Conflito => `[LACUNA]` + escalar.
- Reversível via git. Push só com autorização explícita.