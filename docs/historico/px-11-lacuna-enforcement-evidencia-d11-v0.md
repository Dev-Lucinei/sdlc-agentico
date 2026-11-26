---
title: "PX-11 — LAC-D11-ENFORCEMENT e padrão de evidência condicional"
date: "2026-11-22"
project: "sdlc-agentico"
source: "Ata R3 D11; docs/40-operacao-raci-repo-v0.md; AGENTS.md"
status: "condicional"
classe_autonomia: "B"
px: "PX-11"
---

> **HISTÓRICO/ARQUIVADO — consulta sob demanda.** Não é fonte de verdade vigente; preservado para rastreabilidade. Estado atual: ver `docs/00`, `docs/README.md`, `.agents/DECISIONS.md`, `AGENTS.md`.

# PX-11 — LAC-D11-ENFORCEMENT e padrão de evidência condicional

> **Guardrail (obrigatório):** Registro documental Classe B, `condicional`. **Não declara enforcement externo existente.** Proposta condicional, **sem promoção a política vigente**. **Não edita canônicos sensíveis.** Não promove status a `approved/accepted/completed`. Execução ≠ completed ≠ approved.

## 1) Contexto

- **D11 = A, `decidido_com_ressalva`** (Ata R3): política pretendida vs controle efetivo verificado.
- `[LACUNA]` enforcement externo (branch protection, required checks, proteção de branch remota etc.) **não verificado**.
- Push com evidência (princípio operacional registrado na ata).

Fontes: `docs/historico/ata-r3-consenso-d1-d12-2026-11-22.md` (D11), `docs/40-operacao-raci-repo-v0.md`, `AGENTS.md`.

## 2) Lacuna registrada

| Item | Estado | Observação |
|---|---|---|
| Enforcement externo (branch protection / required checks / proteção remota) | `[LACUNA]` | Não verificado nesta tarefa; não declarar existente. |
| Política pretendida vs controle efetivo | Lacuna de verificação | Política operacional pode existir como intenção; controle efetivo externo não evidenciado. |
| Evidência de autorização para push/ações sensíveis | Padrão proposto (condicional) | Ver §3; não vigente até validação do Mantenedor. |

## 3) Padrão mínimo de evidência (proposto, condicional)

Para autorização de push/ação operacional sensível, o padrão mínimo **proposto (condicional)** é:

1. **Autorizador identificado** — quem autorizou (nome/papel identificável).
2. **Data/hora** — quando a autorização foi concedida.
3. **Escopo/ação autorizada** — o que foi autorizado (ex.: push, merge, alteração sensível), com limites.
4. **Artefato/prova** — mensagem, ticket, DEC, log ou outro artefato verificável.
5. **Limite/condições** — restrições, validade, rollback/condições de segurança.

**Este padrão NÃO é política vigente até validação explícita do Mantenedor.** Não usar este registro como evidência de enforcement externo.

## 4) Impacto

- Sem evidência/enforcement verificado, controles dependem de disciplina operacional.
- Risco de deriva entre política pretendida e controle efetivo.

## 5) Próxima ação

- **Mantenedor**: validar padrão proposto e fornecer evidência de controles externos (ou confirmar `[LACUNA]`).
- **PM**: atualizar canônicos somente em change set separado, com leitura integral e validação cruzada.
- **Orchestrator**: tratar enforcement externo como não verificado até evidência explícita.
