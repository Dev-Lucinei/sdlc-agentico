# Índice de Documentação (Kernel Pareto 80/20)

- **Atualizado:** 2026-11-26
- **Projeto:** `sdlc-agentico`
- **Política:** carregar por padrão apenas o kernel abaixo. Demais docs são **consulta sob demanda** (stubs com conteúdo integral em `docs/historico/`).

## Kernel (carregar por padrão)
| Artefato | Papel | Status |
|---|---|---|
| `AGENTS.md` | Regras operacionais do repo (A/B/C, gates, verificação) | vigente |
| `docs/README.md` | Este índice kernel | vigente |
| `docs/00-painel-gerencial-consolidado.md` | Status/telemetria volátil (SoT operacional) | vigente |
| `.agents/DECISIONS.md` | Índice de decisões Classe C | vigente (índice) |
| `.agents/schemas/` | Schemas/contratos machine-readable | vigente |

## Consulta sob demanda (stubs/arquivo)
- **Canônicos arquivados (stubs em `docs/`):** `10,20,30,40,42,48,50,ONBOARDING` → conteúdo integral em `docs/historico/canonicos/`.
- **ADRs:** stubs em `docs/adr/core/` → integrais em `docs/historico/adr-core/`.
- **Histórico:** `docs/historico/*` (inclui `adr-core/`, `canonicos/`, documentos superseded/drafts) — não carregar por padrão.
- **Decisões (corpos):** `.agents/decisions/*` → stubs com integral em `docs/historico/decisions/` (quando aplicável). Índice permanece em `.agents/DECISIONS.md`.
- **Specs Kiro arquivadas:** `archive/kiro-specs/`.

## Regras mínimas
- Sem promoção `approved/accepted/completed` por inferência. Execução ≠ aceite.
- Evidência verificável para `done`.
- Conflito entre docs => `[LACUNA]` + escalar.
- Append-only/Classe C: não reescrever corpo; mudanças de rastreabilidade/status exigem decisão explícita.
- Reversibilidade: mudanças por git; rollback via `git revert`/restore.