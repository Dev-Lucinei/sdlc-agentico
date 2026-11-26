---
title: "PX-12 — Proposta de atualização do docs/40 (D12, GATE-D12-RATIFICACAO)"
date: "2026-11-22"
project: "sdlc-agentico"
source: "ATA R3 D12/GATE-D12-RATIFICACAO; docs/40-operacao-raci-repo-v0.md"
status: "condicional"
classe_autonomia: "B"
px: "PX-12"
---

> **HISTÓRICO/ARQUIVADO — consulta sob demanda.** Não é fonte de verdade vigente; preservado para rastreabilidade. Estado atual: ver `docs/00`, `docs/README.md`, `.agents/DECISIONS.md`, `AGENTS.md`.

# PX-12 — Proposta de atualização do docs/40 (D12, GATE-D12-RATIFICACAO)

> **Guardrail (obrigatório):** Artefato documental Classe B, `condicional`. **Não promove status** a `approved/accepted/completed`. **Não infere decisão Classe C.** Execução ≠ completed ≠ approved. **Esta PX é PROPOSTA: não aplica alteração ao canônico `docs/40-operacao-raci-repo-v0.md`.** Ratificação canônica final condicionada à confirmação explícita do Mantenedor quando exigida pela política local de autonomia; até lá, `decidido_com_ressalva`/condicional.

## 1) Decisão/Contexto

- **D12 = C, `decidido_com_ressalva`** (ATA R3, `docs/historico/ata-r3-consenso-d1-d12-2026-11-22.md`, D12): modelo híbrido sob demanda + checkpoints por marco, sem SLA; sinalização PO em impacto valor/E4/KPIs; ratificação canônica final condicionada a confirmação explícita do Mantenedor quando exigida pela política local de autonomia.
- **GATE-D12-RATIFICACAO = pendente** (ATA R3, §6): ratificação canônica final condicionada à confirmação explícita do Mantenedor quando exigida pela política local de autonomia.
- **Canônico alvo:** `docs/40-operacao-raci-repo-v0.md` (vigente, DEC-002). Esta PX não o edita.

## 2) Escopo

### Incluído
- Propor texto de atualização para `docs/40` refletindo o modelo híbrido D12.
- Fornecer diff sugerido (bloco markdown) para revisão.
- Registrar condição de ratificação canônica.

### Não-escopo
- Aplicar mudança no canônico `docs/40`.
- Criar DEC Classe C ou inferir ratificação do Mantenedor.
- Introduzir SLA/cadência fixa obrigatória.
- Promover status.

## 3) Conteúdo principal

### 3.1 Proposta de modelo operacional (D12)

- **Modelo:** híbrido sob demanda + checkpoints por marco.
- **Sob demanda:** Mantenedor/PO/PM/TL pode acionar revisão quando houver decisão, risco, bloqueio ou mudança de escopo.
- **Checkpoints por marco:** em marcos relevantes (ex.: fechamento de PX, pacote pré-C, mudança de gate/política, promoção candidata), registrar checkpoint de sincronização.
- **Sem SLA:** não definir prazo/SLA implícito ou explícito nesta proposta.
- **Sinalização PO:** PO sinaliza obrigatoriamente quando houver impacto potencial em valor, E4 ou KPIs.
- **Ratificação:** alteração canônica final condicionada à confirmação explícita do Mantenedor quando exigida pela política local de autonomia.

### 3.2 Diff sugerido (NÃO APLICADO)

> **NÃO APLICADO ao canônico.** Bloco abaixo é proposta para revisão humana. Não copiar automaticamente para `docs/40` sem ratificação aplicável.

```diff
--- a/docs/40-operacao-raci-repo-v0.md
+++ b/docs/40-operacao-raci-repo-v0.md
@@ (seção de cadência/sincronização operacional - a localizar no ato da aplicação)
+### Cadência de sincronização (proposta D12, condicional)
+
+- **Modelo:** híbrido sob demanda + checkpoints por marco (sem SLA).
+- **Sob demanda:** qualquer papel R/A/C relevante pode acionar sincronização diante de decisão, risco, bloqueio ou mudança de escopo.
+- **Checkpoints por marco:** registrar checkpoint em marcos relevantes (fechamento de PX, pacote pré-C, mudança de gate/política, promoção candidata).
+- **Sinalização PO:** PO deve sinalizar quando houver impacto potencial em valor, E4 ou KPIs.
+- **Limite:** esta cadência não cria SLA, não promove status e não substitui decisão Classe C quando exigida.
+- **Ratificação:** texto canônico condicionado à confirmação explícita do Mantenedor quando exigida pela política local de autonomia (GATE-D12-RATIFICACAO, ATA R3 D12).
```

`[LACUNA]` — ponto exato de inserção no `docs/40` deve ser confirmado com leitura integral do canônico no ato da aplicação; o diff acima é indicativo.

### 3.3 Condições para aplicação

1. Confirmação explícita do Mantenedor quando exigida pela política local de autonomia (GATE-D12-RATIFICACAO).
2. Leitura integral de `docs/40-operacao-raci-repo-v0.md` antes de editar.
3. Atualização de `docs/README.md` se status/metadados mudarem.
4. Não introduzir SLA/claim de aprovação implícita.

## 4) Lacunas/riscos

- `[LACUNA]` GATE-D12-RATIFICACAO pendente.
- `[LACUNA]` Seção exata do `docs/40` para inserção não confirmada nesta PX.
- Risco: aplicação prematura sem ratificação; mitigação: não aplicar, manter proposta.

## 5) Próximas ações

| Ação | Responsável | Classe | Condição |
|---|---|---|---|
| Revisar proposta de texto | PM/TL/PO | B | Pode iniciar |
| Confirmar ratificação canônica quando exigida | Mantenedor | C/governança local | GATE-D12-RATIFICACAO |
| Aplicar mudança no `docs/40` após ratificação | PM | B (se autorizado) / C conforme política | Após ratificação |

## 6) Resumo de evidência

| Item | Evidência | Estado |
|---|---|---|
| ATA R3 D12 | `docs/historico/ata-r3-consenso-d1-d12-2026-11-22.md` | condicional |
| Canônico alvo | `docs/40-operacao-raci-repo-v0.md` | vigente (não editado) |
| PX-12 (esta proposta) | este arquivo | condicional, não aplicado |
