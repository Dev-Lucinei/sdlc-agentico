---
title: "PX-02 — Proposta de wiring de dedupe (D2, BLK-R2-01)"
date: "2026-11-22"
project: "sdlc-agentico"
source: "ATA R3 D2/BLK-R2-01; PX-01; DEC-033; src/persistence.py"
status: "condicional"
classe_autonomia: "B"
px: "PX-02"
---

> **HISTÓRICO/ARQUIVADO — consulta sob demanda.** Não é fonte de verdade vigente; preservado para rastreabilidade. Estado atual: ver `docs/00`, `docs/README.md`, `.agents/DECISIONS.md`, `AGENTS.md`.

# PX-02 — Proposta de wiring de dedupe (D2, BLK-R2-01)

> **Guardrail (obrigatório):** Artefato documental Classe B, `condicional`. **Não promove status** a `approved/accepted/completed`. **Não infere decisão Classe C.** Execução ≠ completed ≠ approved. **Não autoriza implementação de wiring**: esta PX é spec/proposta, sem código. Se a implementação tocar contrato/política aprovada, escalar para Classe C antes de qualquer mudança.

## 1) Decisão/Contexto

- **D2 = A, `decidido_com_ressalva`** (ATA R3, `docs/historico/ata-r3-consenso-d1-d12-2026-11-22.md`, D2): `dedupe_events_by_key` é função pura/exportada/testada em `src/persistence.py`, **sem consumidor funcional em `src/`**.
- **BLK-R2-01 = ativo** (ATA R3, §6; PX-01, `docs/historico/px-01-ressalva-d1-d2-blk-r2-01-v0.md`): sem claim de dedupe em produção/consumo/leitura sem wiring aprovado. Sem promoção E4/KPIs/G3/approved.
- **DEC-033** (Classe C, 2026-11-18, `.agents/decisions/DEC-033-dedupe-atomico-e-alinhamento-contrato.md`): dedupe atômico implementado em camada de persistência (T1, evidência 3f6a1ce conforme DEC); a função pura `dedupe_events_by_key` existe como utilitário — seu consumo funcional em fluxo de produção/leitura permanece fora do escopo evidenciado por wiring.
- **PX-01** registrou ressalva e recomendou revisão de textos adjacentes; esta PX não altera canônicos.

Estado atual evidenciado: `dedupe_events_by_key` puro/exportado/testado em `src/persistence.py`, sem consumidor funcional em `src/`. `[LACUNA]` — não há evidência de consumo em produção/leitura; qualquer claim nesse sentido é indevido até wiring aprovado.

## 2) Escopo

### Incluído (spec/proposta)
- Especificar proposta de wiring de dedupe para consumo funcional em `src/`, em camada de consumo/leitura de eventos.
- Definir contrato I/O proposto, plano de teste de integração, evidências necessárias, riscos, rollback e guardrails.
- Registrar critérios obrigatórios D2 para autorização futura de implementação.

### Não-escopo
- Implementar código de wiring (proibido nesta PX).
- Alterar contrato canônico (`docs/48-contrato-canonico-v1-0-0.md`), ADRs aceitos, políticas aprovadas ou canônicos 00/10/20/30/40.
- Criar DEC Classe C.
- Promover status, declarar dedupe em produção/consumo/leitura, ou promover E4/KPIs/G3/approved.
- Alterar thresholds/gates (`pyproject.toml`, Makefile, CI).

## 3) Conteúdo principal

### 3.1 Critérios obrigatórios D2 (pré-implementação)

O wiring **somente pode ser considerado para implementação** quando todos os critérios abaixo estiverem atendidos e registrados:

| # | Critério | Evidência esperada | Estado |
|---|---|---|---|
| C1 | Consumidor real identificado em `src/` | Caminho do módulo/função consumidora, responsabilidade e ponto de integração | `[PENDENTE]` |
| C2 | Contrato I/O explícito | Assinatura, tipos, semântica de chave, comportamento em duplicata, erros, idempotência | `[PENDENTE]` (rascunho em §3.2) |
| C3 | Teste de integração cobrindo fluxo consumidor + dedupe | Teste pytest em `tests/`, cenário duplicata/ordem/limite; resultado pass | `[PENDENTE]` |
| C4 | `make audit-g2` verde | Exit 0, evidência de execução (log/commit/sessão) | `[PENDENTE]` |
| C5 | Registro pré-implementação | PX/ata/DEC conforme classe da mudança; se tocar contrato/política aprovada => Classe C | `[PENDENTE]` (esta PX é registro de spec) |

### 3.2 Contrato I/O proposto (rascunho, não autorizado)

> Rascunho para revisão. Não constitui contrato aprovado.

- **Função existente:** `dedupe_events_by_key(events, key_fn)` (ou assinatura efetiva em `src/persistence.py` — verificar no ato da implementação). `[LACUNA]` — confirmar assinatura exata antes de wiring.
- **Entrada proposta:** sequência/lista de eventos (estrutura conforme contrato canônico de evento; ver `docs/48-contrato-canonico-v1-0-0.md` e `src/state.py`/`src/persistence.py`).
- **Chave de dedupe:** chave explícita derivada de campo estável (`event_id` preferencial, conforme D5/PX-06: reentrega idempotente exige `event_id` estável). `[LACUNA]` — semântica final de "mesma task"/mesmo evento para dedupe de consumo depende de D4/PX-04/PX-05.
- **Saída proposta:** coleção deduplicada, preservando ordem determinística definida (primeira ocorrência ou última — **decisão de semântica pendente, não inferir**). `[LACUNA]`
- **Erros:** entrada inválida/chave ausente deve falhar de forma explícita e tipada; não mascarar erro.
- **Invariantes:** puro (sem I/O), determinístico para mesma entrada, sem mutação inesperada da entrada.

### 3.3 Plano de teste de integração (proposto)

| Caso | Descrição | Esperado |
|---|---|---|
| IT-01 | Consumidor recebe eventos sem duplicatas | Saída idêntica em conteúdo/ordem definida |
| IT-02 | Consumidor recebe eventos com `event_id` duplicado (reentrega) | Apenas uma ocorrência conforme semântica definida |
| IT-03 | Ordem determinística | Mesma entrada => mesma saída |
| IT-04 | Chave ausente/inválida | Erro explícito, sem mascaramento |
| IT-05 | Integração com fluxo de leitura/persistência real do consumidor | Comportamento observável no ponto de integração em `src/` |

Pré-condição: definir consumidor real (C1) e semântica de ordem/chave (C2).

### 3.4 Evidência necessária antes de declarar wiring concluído

- Diff/commit do consumidor em `src/` com chamada real.
- Testes de integração passando.
- `make audit-g2` exit 0 (evidência de log/sessão).
- Registro pré-implementação (PX atualizada ou DEC, conforme classe).
- Ausência de claim de produção sem evidência de execução em ambiente/fluxo correspondente.

### 3.5 Riscos

| Risco | Impacto | Mitigação |
|---|---|---|
| Wiring sem consumidor claro | Dedupe "teórica" sem efeito | C1 obrigatório |
| Semântica de chave/ordem ambígua | Duplicatas indevidas ou perda | C2 explícito; alinhar com D4/D5 |
| Tocar contrato/política aprovada | Violação de governança | Escalar Classe C antes de mudança |
| Regressão em leitura/persistência | Quebra de fluxo | IT-05 + audit-g2 verde |
| Claim indevido pós-wiring | Governança/valor | Manter BLK-R2-01 até evidência completa |

### 3.6 Rollback

- Reverter commit de wiring (mudança de código) se critérios pós-implementação falharem.
- Não reescrever histórico; registrar correção em PX/ata/log append-only.
- Manter `dedupe_events_by_key` puro/exportado/testado; rollback do wiring não remove a função base.

### 3.7 Guardrails

- Sem wiring sem C1–C5.
- Se tocar contrato/política aprovada => **Classe C obrigatória**.
- BLK-R2-01 permanece ativo até wiring aprovado e evidenciado.
- Sem E4/KPIs/G3/approved.
- Execução ≠ completed ≠ approved.

## 4) Lacunas/riscos

- `[LACUNA]` Consumidor real em `src/` não definido.
- `[LACUNA]` Semântica de ordem em duplicatas (primeira/última) não definida.
- `[LACUNA]` Dependência com D4 (semântica "mesma task") e LAC-IDEMP-02 pode afetar chave/escopo.
- `[LACUNA]` Assinatura exata de `dedupe_events_by_key` a confirmar no ato.

## 5) Próximas ações

| Ação | Responsável sugerido | Classe | Condição |
|---|---|---|---|
| Confirmar consumidor real e ponto de integração em `src/` | TL | B (análise) / C se contrato | Antes de qualquer wiring |
| Fechar contrato I/O proposto (ordem, chave, erros) | TL + PM | B | Alinhar com D4/D5 |
| Preparar pacote de decisão se tocar contrato/política aprovada | PM/TL | C | Obrigatório se gatilho |
| Implementar wiring + testes integração | TL | B, condicional | Somente após C1–C5 atendidos |

## 6) Resumo de evidência

| Item | Evidência | Estado |
|---|---|---|
| ATA R3 D2/BLK-R2-01 | `docs/historico/ata-r3-consenso-d1-d12-2026-11-22.md` | condicional |
| PX-01 ressalva | `docs/historico/px-01-ressalva-d1-d2-blk-r2-01-v0.md` | condicional |
| DEC-033 dedupe atômico | `.agents/decisions/DEC-033-dedupe-atomico-e-alinhamento-contrato.md` | accepted (Classe C) |
| Função base | `src/persistence.py` (`dedupe_events_by_key`) | evidência de código/testes; sem consumidor funcional |
| PX-02 (esta spec) | este arquivo | condicional, não autoriza wiring |
