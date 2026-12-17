# LOG COMPACTO — Decisões/Artefatos Arquivados (DEC-001..045)

> Consolidado em 2026-11-26 (Pareto 80/20). Conteúdo preservado dos arquivos individuais; git history preserva originais.
> Fonte de índice ativa: `.agents/DECISIONS.md`. Este arquivo é consulta sob demanda.


---

## ARQUIVO: DEC-001-criacao-log-canonico-decisoes.md

---
title: "DEC-001 — Criação deste log canônico de decisões (CR-012)"
date: "2026-11-16"
project: "sdlc-agentico"
status: "vigente"
source: "docs/DECISIONS.md (extração DEC-031)"
---

## DEC-001 — Criação deste log canônico de decisões (CR-012)

- **Contexto:** o repo acumulava decisões (auditoria externa de 2026-11-16, fila de CRs não registrada — `docs/00` §8.2; change control pendente — `docs/20` §5) sem um log único append-only. Registros espalhados em painel/adendos geravam risco de drift e de decisões "informais" sem `decided_by`.
- **Decisão:** criar `docs/DECISIONS.md` como **log canônico de decisões do repositório**, com front matter próprio, tabela-resumo, uma seção por decisão e seção de decisões pendentes. Numeração `DEC-NNN` sequencial; entradas nunca são reescritas — correções entram como nova entrada ou adendo explícito.
- **Alternativas consideradas:**
  - (a) Seção de decisões dentro de `docs/20-*` §5 — rejeitada: `20-*` é o plano de governança (proposta PM), não log operacional; incha o artefato e mistura proposta com decisão humana.
  - (b) Manter decisões só no painel (`docs/00`) e nos adendos — rejeitada: painel é agregação de status, não trilha de decisão; sem append único, com risco de contradição silenciosa.
  - (c) Criar `docs/governance/DECISIONS.md` — rejeitada: estrutura de diretórios (`docs/governance/`) é `[PREMISSA]` pendente de decisão Classe C; faixa `≥40` já em uso pelos canônicos operacionais.
- **Consequências:** fonte única de registro de decisões do repo; toda decisão Classe C deve ser registrada aqui no mesmo change set em que for tomada; índice (`docs/README.md`) e painel (`docs/00` §5/§8) devem referenciar este log (propagação pendente — ver "Propagação pendente" ao final).
- **Evidência:** sessão de 2026-11-16 (esta sessão); CR-012; `docs/20` §5 (change control); `docs/00` §8.2 (fila de CRs); `docs/40` linha 6 (adicionar canônico = **A** do Mantenedor) e regra de desempate.
- **Status final:** **vigente** (decisão humana de 2026-11-16, Classe C).

---

## ARQUIVO: DEC-002-raci-repo-validado-vigente.md

---
title: "DEC-002 — docs/40 RACI validado como vigente (CR-001)"
date: "2026-11-16"
project: "sdlc-agentico"
status: "vigente"
source: "docs/DECISIONS.md (extração DEC-031)"
---

## DEC-002 — `docs/40-operacao-raci-repo-v0.md` validado como vigente (CR-001)

- **Contexto:** `docs/40` criado em 2026-11-13 com status `condicional`, explicitamente pendente de validação do Mantenedor (suas "Próximas Ações" #1). A divergência índice↔painel (40 ausente do painel) foi corrigida no adendo §8.2 de `docs/00` (painel passou a referenciar `docs/40`).
- **Decisão:** validar `docs/40-operacao-raci-repo-v0.md` como **vigente** (Classe C, decided_by Lucinei, 2026-11-16). A matriz RACI das operações do repo passa a ser referência vigente para operação documental.
- **Alternativas consideradas:**
  - (a) Manter `condicional` — rejeitada: a validação do Mantenedor foi concedida nesta data.
  - (b) Migrar o conteúdo para `AGENTS.md` ("Fontes de verdade") e remover `docs/40` — rejeitada por ora: `AGENTS.md` fora do escopo de alteração desta sessão; permanece como opção futura (40 §Próximas Ações #2/#3).
  - (c) Remover o arquivo — rejeitada: artefato válido e referenciado.
- **Consequências:** `docs/40` vigente para operação do repo; linhas 9, 10 e 12–14 continuam exigindo humano (Classe C); nenhuma linha autoriza inferir `approved`. **Propagação pendente:** o front matter de `docs/40` ainda exibe `status: "condicional"`, e o índice/painel ainda o descrevem como condicional — a atualização desses três pontos exige change set designado (fora do escopo desta sessão). Ver "Propagação pendente".
- **Evidência:** `docs/40-operacao-raci-repo-v0.md` (conteúdo integral lido em 2026-11-16); `docs/README.md` (linha do índice); `docs/00` §8.2 (adendo que referencia `docs/40`); decisão do Mantenedor em 2026-11-16.
- **Status final:** **vigente** (decisão humana de 2026-11-16, Classe C). Nota honesta: o canônico `docs/40` em si ainda não foi editado para refletir a vigência — ver "Propagação pendente".

---

## ARQUIVO: DEC-003-inclusao-condicional-canonicos-41-45.md

---
title: "DEC-003 — Inclusão condicional dos canônicos 41–45 + normativos por caminho+sha256"
date: "2026-11-16"
project: "sdlc-agentico"
status: "vigente"
source: "docs/DECISIONS.md (extração DEC-031)"
---

## DEC-003 — Inclusão condicional dos canônicos 41–45 na baseline v0 + normativos externos por caminho+sha256 (CR-002B + CR-005B)

- **Contexto:** os canônicos de design t1–t5 (`docs/41`–`docs/45`, criados em 2026-11-16) receberam 5× `concordo_com_ressalvas` (PO e PM) e permanecem proposta documental condicional. O change request de inclusão na baseline v0 estava pendente desde o adendo §8.1 do painel. A auditoria externa chegou a propor **cópia física** de normativos externos para dentro do repo — proposta recusada (criaria drift / segunda SoT).
- **Decisão (dois pontos, ambos Classe C, decided_by Lucinei, 2026-11-16):**
  1. **Inclusão condicional** dos canônicos `41`–`45` na baseline v0. *Inclusão ≠ aprovação de conteúdo.* O conteúdo permanece proposta de design condicional (stack LangGraph não aprovada — ver DEC-006(i) e D-V0-01; gates/thresholds — D-V0-06). Promoção de conteúdo exige D-V0-04 (baseline técnica) e demais decisões Classe C.
  2. **Normativos externos referenciados por caminho+sha256 abreviado, sem cópia física** no repo. Registrados:
     - `~/.opencode/references/contrato-resumo-subagentes.md` — sha256 abreviado `163e0aad…` `[PREMISSA]`
     - `~/.opencode/references/autonomia-e-estados.md` — sha256 abreviado `776af494…` `[PREMISSA]`
     - *Nota:* os hashes completos **não** são fixados nesta data; devem ser recalculados pelo TL no próximo change set se o Mantenedor quiser pin exato. Verificação de 2026-11-16 (`sha256sum`): os prefixos acima conferem com os arquivos vivos no ambiente.
- **Alternativas consideradas:**
  - (a) Cópia física dos normativos no repo — rejeitada: drift garantido, segunda SoT, viola decisão do Mantenedor.
  - (b) Vendoring via submódulo/pacote — rejeitada: sem remote configurado; complexidade injustificada para 2 arquivos de referência.
  - (c) Excluir 41–45 da baseline v0 — rejeitada: são proposta condicional válida, revisada com ressalvas; exclusão perderia rastreabilidade.
  - (d) Aprovar o conteúdo/stack junto com a inclusão — rejeitada: exigiria D-V0-01 (adiado — DEC-006(i)) e D-V0-04; `inclusão ≠ aprovação`.
- **Consequências:** a baseline v0 passa a **incluir como propostas condicionais** os canônicos 00–45 (mais `DECISIONS.md` e a ata `docs/46`); nenhuma promoção de conteúdo é inferida; normativos permanecem vivos fora do repo, com risco de drift mitigado por referência+hash abreviado (pin exato pendente de decisão); qualquer mudança nos normativos externos invalida a referência até re-registro.
- **Evidência:** `docs/41`–`docs/45`; `docs/00` §8.1 (revisões PO/PM, 5× concordo_com_ressalvas) e §8.2 (recusa de cópia física); `docs/README.md` (índice 41–45); `sha256sum` local em 2026-11-16 (prefixos `163e0aad…` e `776af494…` conferem); decisão do Mantenedor em 2026-11-16.
- **Status final:** **vigente** (decisão humana de 2026-11-16, Classe C) — para a *inclusão condicional* e a *política de referência por caminho+sha256*; o conteúdo de 41–45 permanece **condicional**.

---

## ARQUIVO: DEC-004-licenca-nenhuma-por-ora.md

---
title: "DEC-004 — LICENSE: nenhuma por ora"
date: "2026-11-16"
project: "sdlc-agentico"
status: "vigente"
source: "docs/DECISIONS.md (extração DEC-031)"
---

## DEC-004 — LICENSE: nenhuma por ora (CR-003)

- **Contexto:** `LICENSE` ausente no repo (verificado em 2026-11-16; adendo §8.2 do painel). A auditoria externa tratou a ausência como falha objetiva; não é: é decisão explícita do Mantenedor.
- **Decisão:** **nenhuma LICENSE por ora**. O repositório mantém a proteção padrão de copyright — **todos os direitos reservados**. Qualquer licenciamento futuro exige nova decisão Classe C do Mantenedor.
- **Alternativas consideradas:**
  - (a) MIT / Apache-2.0 / GPL / outra licença permissiva ou copyleft — todas rejeitadas por ora (decisão explícita de não licenciar).
  - (b) Arquivo `LICENSE` com texto proprietário/"todos os direitos reservados" — rejeitada: redundante; o default legal já opera sem arquivo.
  - (c) Licenciar apenas docs vs. código futuro separadamente — rejeitada por ora: sem stack/repo-alvo de código (D-V0-01 adiado), não há o que licenciar em separado.
- **Consequências:** terceiros não têm permissão de uso, cópia ou distribuição; o repo permanece documental/privado na prática; nenhuma mudança de arquivo é necessária; se/quando houver release público ou contribuição externa, será necessária nova decisão Classe C (e provável D-V0-01 resolvida antes).
- **Evidência:** verificação de ausência de `LICENSE` em 2026-11-16 (registrada no adendo §8.2 de `docs/00`); decisão explícita do Mantenedor em 2026-11-16.
- **Status final:** **vigente** (decisão humana de 2026-11-16, Classe C, decisão explícita).

---

## ARQUIVO: DEC-005-docs-evidence-rejeitada.md

---
title: "DEC-005 — Criação de docs/evidence/ REJEITADA (CR-004)"
date: "2026-11-16"
project: "sdlc-agentico"
status: "vigente"
source: "docs/DECISIONS.md (extração DEC-031)"
---

## DEC-005 — Criação de `docs/evidence/` REJEITADA (CR-004)

- **Contexto:** a auditoria externa propôs `docs/evidence/` como repositório de evidências de execução/aceite. A proposta criaria uma **segunda source-of-truth** paralela ao painel/índice/canônicos, antes de existirem contrato canônico (D-V0-05) e política de gates/thresholds (D-V0-06). A convergência PO/PM/TL (adendo §8.2) foi de recusa.
- **Decisão:** **rejeitar a criação de `docs/evidence/`** (decisão Classe C, decided_by Lucinei, 2026-11-16). Evidências permanecem **embutidas nos artefatos canônicos** (seções de evidência) ou **referenciadas por link rastreável** a partir do item/decisão. Reavaliação somente junto de D-V0-05/D-V0-06 e por nova decisão humana.
- **Alternativas consideradas:**
  - (a) Criar `docs/evidence/` agora — rejeitada: segunda SoT; sem contrato/gates não há critério do que é evidência canônica.
  - (b) `docs/governance/evidence/` ou similar — rejeitada: mesma classe de problema; estrutura de diretórios indefinida (`[PREMISSA]` pendente de Classe C).
  - (c) Evidências embutidas/por link (escolhida) — consistente com DoD do `docs/20` §DoD ("sem evidência não há `done`") e com o painel.
- **Consequências:** nenhum diretório novo é criado; todo `done`/aceite deve carregar evidência embutida ou link rastreável no próprio artefato; auditorias futuras não podem exigir `docs/evidence/`; risco de evidências dispersas mitigado por rastreabilidade item↔decisão↔evidência (quando tracking existir — DEC-006(vi)).
- **Evidência:** `docs/00` §8.2 (vereditos convergentes PO/PM/TL; recusa registrada); `docs/20` §5 (DoD/change control); decisão do Mantenedor em 2026-11-16.
- **Status final:** **vigente** (decisão humana de 2026-11-16, Classe C — rejeição).

---

## ARQUIVO: DEC-006-kickoff-d-v0-01-02.md

---
title: "DEC-006 — Kickoff D-V0-01/02 — 6 decisões Classe C"
date: "2026-11-16"
project: "sdlc-agentico"
status: "vigente"
source: "docs/DECISIONS.md (extração DEC-031)"
---

## DEC-006 — Kickoff D-V0-01/02 (realizado em 2026-11-16): 6 decisões Classe C (decided_by Lucinei, 2026-11-16)

- **Contexto:** lacunas D-V0-01 (stack/repo/infra/CI/gates) e D-V0-02 (stakeholders/capacidade/prazo/cadência/tracking) abertas desde a agregação inicial (`docs/00` §5). Kickoff realizado em 2026-11-16 — ata: `docs/46-ata-kickoff-d-v0-01-02-v0.md`. Todas as 6 decisões abaixo são **Classe C**, decided_by **Lucinei (Mantenedor)**, 2026-11-16:
  1. **D-V0-01 ADIADO** — stack **não** definida; LangGraph permanece **condicional** (canônicos 41–45, DEC-003); implementação **não iniciada**.
  2. **Repositório-alvo** da implementação futura = **este mesmo repositório** (`sdlc-agentico`).
  3. **Infra/CI = nenhuma por ora.** Quando houver, será de baixo risco (F0–F1); repo permanece **sem remote configurado**.
  4. **Stakeholders/capacidade = Mantenedor único (Lucinei).** Não há sponsor/operador externo, não há equipe.
  5. **Cadência = sob demanda; sem SLA formal** — **substitui** a `[PREMISSA-P1]` quinzenal do plano I1 (`docs/20` §6/Premissas). Nenhuma cadência quinzenal está vigente.
  6. **Tracking = nenhuma ferramenta externa; `docs/` é a trilha** de rastreabilidade (sem board/issue tracker; IDs e estados vivem nos canônicos/log).
- **Alternativas consideradas:**
  - (i-a) Definir stack agora (Python/LangGraph/etc.) — rejeitada: o Mantenedor adiou explicitamente; inventar stack violaria as regras do repo e o D-V0-01.
  - (ii-a) Repositório-alvo separado para implementação — rejeitada: o alvo é este repo.
  - (iii-a) CI mínima agora (lint/markdown) — rejeitada: nenhuma por ora; repo é docs-only; sem remote, CI não se aplica hoje.
  - (iv-a) Declarar sponsor/operador externo ou equipe mínima — rejeitada: Mantenedor único.
  - (v-a) Manter premissa quinzenal do I1 — rejeitada: substituída por "sob demanda, sem SLA formal".
  - (vi-a) Adotar GitHub Projects/Jira/similar — rejeitada: `docs/` é a trilha; nenhuma ferramenta externa.
- **Consequências:**
  - `[PREMISSA-P1]` quinzenal (`docs/20`) está **formalmente substituída** por DEC-006(v); `docs/20` não foi editado nesta sessão (restrição de escopo) — ver "Propagação pendente".
  - Sem SLA de decisão/aceite: riscos R4 (capacidade) e R6 (dependências) de `docs/20` permanecem abertos, com mitigação = decisão do Mantenedor único sob demanda; **não prometer prazo sem buffer** continua regra vigente.
  - Sem tracking externo: estados/IDs vivem em `docs/`; DoR/DoD dependem de disciplina documental; critério de `completed` e taxonomia de tracking seguem `[LACUNA]` (D-V0-05).
  - Cadência de revisão do RACI (`docs/40`) e checkpoints do semáforo ficam **sob demanda**.
  - **A publicação do baseline v0 NÃO é desbloqueada por esta decisão** — permanece bloqueada por D-V0-03/04/05/06 (ver DEC-008 e "Decisões pendentes").
- **Evidência:** ata `docs/46-ata-kickoff-d-v0-01-02-v0.md`; sessão de 2026-11-16 (esta sessão); `docs/00` §5 (D-V0-01/02 originais) e §8.2; decisão do Mantenedor em 2026-11-16.
- **Status final:** **vigente** (decisões humanas de 2026-11-16, Classe C — 6 pontos).

---

## ARQUIVO: DEC-007-politica-segredos-lacuna.md

---
title: "DEC-007 — Política de segredos permanece [LACUNA] (CR-011)"
date: "2026-11-16"
project: "sdlc-agentico"
status: "registrado — `[LACUNA]` aberta"
source: "docs/DECISIONS.md (extração DEC-031)"
---

## DEC-007 — Política de segredos permanece `[LACUNA]`; reavaliar após D-V0-01 (CR-011)

- **Contexto:** a fila de CRs pós-auditoria (`docs/00` §8.2) inclui política de segredos. Sem stack/infra/repo-alvo de código definidos (D-V0-01 adiado — DEC-006(i)), não há o que escanear, rotacionar ou isolar; fixar política agora seria inventar contexto.
- **Decisão (registro, não aprovação):** nenhuma política de segredos é adotada. Permanece **`[LACUNA]`**. **Gatilho de reavaliação: decisão futura de D-V0-01** (quando a stack for definida) ou decisão explícita do Mantenedor, o que ocorrer primeiro.
- **Alternativas consideradas:**
  - (a) Adotar já `.env.example` + secret scanning + rotação — rejeitada: sem stack/código; teatro de segurança sem alvo.
  - (b) Declarar "não há segredos neste repo" como política — rejeitada sem decisão Classe C; e a afirmação seria frágil (credenciais locais/futuro código).
  - (c) `[LACUNA]` com gatilho explícito (escolhida).
- **Consequências:** risco residual registrado (segredo commitado por engano permanece possível — mitigação atual: revisão humana em todo commit, linha 12 do `docs/40`); nenhum controle automatizado existe hoje; a decisão definitiva exige Classe C quando D-V0-01 ocorrer.
- **Evidência:** `docs/00` §8.2 (fila de CRs, CR-011); DEC-006(i); `docs/40` linha 12.
- **Status final:** **registrado — `[LACUNA]` aberta** (Classe B — registro; **não** é decisão de aprovação; nenhuma política em vigor).

---

## ARQUIVO: DEC-008-reconciliacao-baseline-planejada.md

---
title: "DEC-008 — Reconciliação do baseline v0 planejada (CR-013)"
date: "2026-11-16"
project: "sdlc-agentico"
status: "registrado — planejamento"
source: "docs/DECISIONS.md (extração DEC-031)"
---

## DEC-008 — Reconciliação do baseline v0 planejada (CR-013); publicação bloqueada (Classe B — planejamento)

- **Contexto:** PO/PM/TL produziram entregáveis paralelos nunca reconciliados formalmente. Divergências conhecidas (`docs/00` §4): roadmap F0–F2/I1–I2 (PM) × F0–F5 (TL) × M1–M3/E1–E4 (PO); `schema_version 0.1.0-draft` (designs) × contrato v1.0.0 proposto (D-V0-05); cadência `[PREMISSA-P1]` quinzenal × "sob demanda" (DEC-006(v)); CR de inclusão de 41–45 (resolvido condicionalmente por DEC-003). CR-013 aberto; **roadmap único em elaboração em `docs/47`** (`docs/47-roadmap-unico-fundacao-mvp-evolucao-v0.md`, criado em 2026-11-16 por sessão `tech-lead` concorrente a esta — proposta documental condicional, status `condicional`; **não criado nem editado nesta sessão**, fora do escopo).
- **Decisão (planejamento, não aprovação):** a reconciliação do baseline v0 será executada via **roadmap único (`docs/47`, em elaboração)**, unificando trilhas PO/PM/TL, contrato canônico e taxonomia de estados. **A publicação do baseline canônico permanece BLOQUEADA por D-V0-03 (aceite do PO), D-V0-04 (baseline técnica + ADRs), D-V0-05 (contrato v1.0.0) e D-V0-06 (gates/thresholds).** Esta entrada não aprova, não publica e não promove nada.
- **Alternativas consideradas:**
  - (a) Publicar o baseline v0 agora como "vigente/canônico" — rejeitada: sem D-V0-03/04/05/06 e sem reconciliação, violaria as regras duras do repo (Classe C; execução ≠ `approved`).
  - (b) Manter indefinição sem plano — rejeitada: CR-013 existe; divergências exigem unificação, não silêncio.
  - (c) Reconciliação incremental, arquivo a arquivo, sem roadmap único — rejeitada: as divergências são transversais (roadmap × contrato × cadência); exigem visão única.
- **Consequências:** nenhum baseline é publicado por este registro; `docs/47` será o artefato de planejamento da reconciliação; ao concluir, a publicação exigirá decisões Classe C (D-V0-03/04/05/06) registradas neste log como DEC-009+ (ou adendo explícito); até lá, todos os canônicos permanecem `condicional`/`partial` conforme seus front matters (exceto DEC-001…DEC-006, que são decisões Classe C vigentes).
- **Evidência:** `docs/00` §4 (pontos a reconciliar), §5 (decisões pendentes), §7 (ordem recomendada), §8.1/§8.2 (adendos e fila de CRs); CR-013; DEC-003; DEC-006.
- **Status final:** **registrado — planejamento** (Classe B; publicação **bloqueada**; nenhuma aprovação inferida).

---

## ARQUIVO: DEC-009-d-v0-03-aceite-po-visao-mvp.md

---
title: "DEC-009 — D-V0-03 — Aceite do PO sobre visão/MVP/estados/KPIs (pauta)"
date: "2026-11-16"
project: "sdlc-agentico"
status: "aprovado (Classe C) — materializado em docs/11-visao-mvp-v0.md"
source: "docs/DECISIONS.md (extração DEC-031)"
---

## DEC-009 — Pauta D-V0-03: Aceite do PO sobre visão, escopo MVP (M1–M3), semântica de estados e metas/KPIs iniciais (Classe C — pauta; proposta do trio 2026-11-16)

- **Contexto:** D-V0-03 (painel `docs/00` §5) exige aceite do PO sobre visão, escopo MVP (M1–M3), semântica de estados e metas/KPIs iniciais. É decisão de **valor (Classe C no efeito de aceite)** — exclusiva do PO; nenhum agente pode inferir `approved`. Registrada como pauta despachável no MU-0.2 (F-ÚNICO-0) para o Mantenedor.
- **Decisão (pauta, não execução):** submeter o pacote de visão/MVP/estados/KPIs (`docs/10-produto-po-visao-mvp-baseline-v0.md` + revisão PO dos designs t1–t5) à decisão do Mantenedor/PO. **Status: aguardando decisão do Mantenedor.** Nenhum `approved` é declarado por este registro.
- **Decisão Recomendada (proposta do trio, 2026-11-16):** **Sim** — aceitar a proposta do PO (visão/MVP/estados/KPIs) condicionada ao modo documental (sem código) e à resolução das lacunas (handoff PR→aceite PO, AC Given/When/Then, KPIs instrumentáveis). Classificação: **[RESOLVIDO-PROPOSTA]** (não aprovado; aguarda decisão humana Classe C).
- **Evidência:** `docs/10-*` §1–§4; `docs/00` §5 (D-V0-03); `docs/47` (F-ÚNICO-1 depende de D-V0-03); revisão PO `ses_e1b33e791ffeK0gwIR9QY7Y7z5` (5× `concordo_com_ressalvas`); proposta PO (gerente-produto, 2026-11-16): DEC-009 Sim + DEC-011 Sim + D-V0-01 manter adiada + F-ÚNICO-1 modo documental; critérios mínimos de aceite (Given/When/Then) e KPIs iniciais (conformidade de resumo ≥95%, clareza de evidência 100%, distinção de estados 0 ocorrências, lead time [LACUNA], taxa de retrabalho decrescente, visibilidade de lacunas 100%).
- **Ressalvas dos gestores:** PO — no-go para aceite/implementação até D-V0-03; PM — consenso condicional, divergência residual de ritmo; TL — consenso condicional de substância.
- **Status final:** **[RESOLVIDO-PROPOSTA]** (Classe C — pauta; proposta emitida pelos 3 gestores; nenhuma aprovação inferida; aguardando decisão do Mantenedor).

---

## ARQUIVO: DEC-010-d-v0-04-baseline-tecnica-adrs.md

---
title: "DEC-010 — D-V0-04 — Baseline técnica e ADRs iniciais (pauta)"
date: "2026-11-16"
project: "sdlc-agentico"
status: "aprovado (Classe C) — materializado em docs/adr/core/ADR-001…ADR-007 (status proposed)"
source: "docs/DECISIONS.md (extração DEC-031)"
---

## DEC-010 — Pauta D-V0-04: Aprovação da baseline técnica e ADRs iniciais (A–G) + convenção/numeração canônica de ADRs (Classe C — pauta; proposta do trio 2026-11-16)

- **Contexto:** D-V0-04 (painel `docs/00` §5) exige aprovação da baseline técnica e dos ADRs iniciais (A–G) e da convenção/numeração canônica de ADRs. `adr_ref="none"` hoje; nenhum ADR numerado. Decisão de **arquitetura/governança técnica (Classe C)**.
- **Decisão (pauta, não execução):** submeter a baseline técnica proposta (`docs/30-arquitetura-tech-lead-baseline-v0.md` — ADRs A–G propostos, sem número) e a convenção `docs/adr/core/ADR-<NNN>-<slug>.md` (proposta) à decisão do Mantenedor. **Status: aguardando decisão do Mantenedor.** Nenhum ADR é numerado/promovido por este registro.
- **Decisão Recomendada (proposta do trio, 2026-11-16):** **Sim** — aprovar a baseline técnica documental + ADRs A–G propostos + convenção sem números (adr_ref="none"), com estrutura técnica neutra e human_review único escritor técnico de `approved`. Classificação: **[RESOLVIDO-PROPOSTA]** (não aprovado; aguarda decisão humana Classe C).
- **Evidência:** `docs/30-*` (ADRs A–G, `adr_ref="none"`); `docs/00` §5 (D-V0-04); CR-006 no log; `docs/47` (F-ÚNICO-1 depende de D-V0-04); proposta PM (gerente-projeto, 2026-11-16): DEC-010 Sim (baseline técnica documental + ADRs A–G proposed + convenção sem números) + impacto cronograma/riscos F-ÚNICO-1 + mediação de trade-off; proposta TL (tech-lead, 2026-11-16): DEC-012 Sim + estrutura técnica de ADRs neutra (convenção sem números, adr_ref="none", human_review único escritor técnico de approved, aceite de valor do PO).
- **Ressalvas dos gestores:** PM — R8 reavaliado (M×A Alto, mitigação ativa), R10/R11 mitigados; TL — consenso condicional de substância; PO — aceite de valor reservado ao PO.
- **Status final:** **[RESOLVIDO-PROPOSTA]** (Classe C — pauta; proposta emitida pelos 3 gestores; nenhuma aprovação inferida; aguardando decisão do Mantenedor).

---

## ARQUIVO: DEC-011-d-v0-05-contrato-v1-0-0.md

---
title: "DEC-011 — D-V0-05 — Contrato canônico v1.0.0 (pauta)"
date: "2026-11-16"
project: "sdlc-agentico"
status: "aprovado (Classe C) — reconciliado em docs/41/45 (1.0.0)"
source: "docs/DECISIONS.md (extração DEC-031)"
---

## DEC-011 — Pauta D-V0-05: Consolidação do contrato canônico v1.0.0 (resumo + envelope + estados + correlação + `schema_version`) (Classe C — pauta; proposta do trio 2026-11-16)

- **Contexto:** D-V0-05 (painel `docs/00` §5) exige consolidação do contrato canônico v1.0.0 (resumo + envelope + estados + correlação + `schema_version`) e da taxonomia operacional (`completed`/tracking). Proposta em `docs/48-contrato-canonico-v1-0-0-proposta-v0.md` (status `condicional`); adoção exige Classe C (CR-007-C).
- **Decisão (pauta, não execução):** submeter o Contrato Canônico v1.0.0-PROPOSTA (`docs/48`) à decisão do Mantenedor (+PO+PM). **Status: aguardando decisão do Mantenedor.** Nada aqui tem efeito normativo até lá; `0.1.0-draft` permanece vigente nos designs.
- **Decisão Recomendada (proposta do trio, 2026-11-16):** **Sim** — adotar o contrato v1.0.0 (resumo + envelope + estados + correlação + `schema_version`), com migração aditiva de `0.1.0-draft` e `completed`≠`approved`. Classificação: **[RESOLVIDO-PROPOSTA]** (não aprovado; aguarda decisão humana Classe C).
- **Evidência:** `docs/48-*`; `docs/47` §(vi) (migração aditiva); `docs/00` §5 (D-V0-05); `docs/30-*` §Contratos; CR-007-C no log; proposta PO (gerente-produto, 2026-11-16): DEC-011 Sim (adoção contrato v1.0.0) + AC Given/When/Then + KPIs iniciais; proposta TL (tech-lead, 2026-11-16): DEC-012 Sim (política unificada de gates/evidência/thresholds) + contrato canônico v1.0.0.
- **Ressalvas dos gestores:** PO — KPIs iniciais e AC Given/When/Then; TL — "no new errors" sobre baseline declarada, G0–G3, exit_code 6 fail-closed; PM — consenso condicional, divergência residual de ritmo.
- **Status final:** **[RESOLVIDO-PROPOSTA]** (Classe C — pauta; proposta emitida pelos 3 gestores; nenhuma aprovação inferida; aguardando decisão do Mantenedor).

---

## ARQUIVO: DEC-012-d-v0-06-gates-thresholds.md

---
title: "DEC-012 — D-V0-06 — Política unificada de gates/thresholds (pauta)"
date: "2026-11-16"
project: "sdlc-agentico"
status: "aprovado (Classe C) — materializado em Makefile/pyproject.toml (parametrizados)"
source: "docs/DECISIONS.md (extração DEC-031)"
---

## DEC-012 — Pauta D-V0-06: Política unificada de gates/evidência e thresholds (lidos do projeto-alvo) (Classe C — pauta; proposta do trio 2026-11-16)

- **Contexto:** D-V0-06 (painel `docs/00` §5) exige política unificada de gates/evidência e thresholds (ex.: cobertura) lidos do projeto-alvo quando aplicável. Proposta em `docs/30-*` (gates G0–G3) e `docs/42-*` (mapeamento gates↔Makefile, exit_code 6 fail-closed). Evitar hardcode; "no new errors" sobre baseline declarada. Decisão de **qualidade (Classe C)**.
- **Decisão (pauta, não execução):** submeter a política de gates unificada (G0–G3 × exit_code → AgentState, thresholds lidos do alvo) à decisão do Mantenedor (+TL/PM/PO). **Status: aguardando decisão do Mantenedor.** Nenhum gate é adotado nem threshold fixado por este registro.
- **Decisão Recomendada (proposta do trio, 2026-11-16):** **Sim** — adotar a política unificada de gates/evidência/thresholds parametrizada ("no new errors" sobre baseline declarada, G0–G3, exit_code 6 fail-closed, thresholds lidos do projeto-alvo). Classificação: **[RESOLVIDO-PROPOSTA]** (não aprovado; aguarda decisão humana Classe C).
- **Evidência:** `docs/30-*` §Qualidade e Gates; `docs/42-*` §2 (exit_code 6); `docs/48-*` §(v); `docs/00` §5 (D-V0-06); CR-008-C no log; proposta TL (tech-lead, 2026-11-16): DEC-012 Sim (política unificada de gates/evidência/thresholds parametrizada, "no new errors" sobre baseline declarada, G0–G3, exit_code 6 fail-closed) + estrutura técnica de ADRs neutra; proposta PM (gerente-projeto, 2026-11-16): trilha TL (schemas offline), trilha PO (AC/KPIs/handoff), trilha PM (R8/R10/R11), gatilho de implementação.
- **Ressalvas dos gestores:** TL — consenso condicional de substância com PO/PM; PM — R8 reavaliado (M×A Alto, mitigação ativa), R10/R11 mitigados; PO — critérios mínimos de aceite (Given/When/Then) e KPIs iniciais.
- **Status final:** **[RESOLVIDO-PROPOSTA]** (Classe C — pauta; proposta emitida pelos 3 gestores; nenhuma aprovação inferida; aguardando decisão do Mantenedor).

---

## ARQUIVO: DEC-013-mu-0-3-reconciliacao-concluida.md

---
title: "DEC-013 — Registro de reconciliação MU-0.3 concluída"
date: "2026-11-16"
project: "sdlc-agentico"
status: "registrado — concluído (MU-0.3)"
source: "docs/DECISIONS.md (extração DEC-031)"
---

## DEC-013 — Registro de reconciliação MU-0.3 concluída (propagação documental + pautas DEC-009+) (Classe B — registro)

- **Contexto:** F-ÚNICO-0/MU-0.2+MU-0.3 (propagação documental e registro de pautas Classe C) executado em 2026-11-16 pelo `gerente-projeto`, consolidando a reconciliação documental do baseline v0 sem tocar em `docs/10/30/47/48` (já reconciliados) e sem criar `docs/evidence/` ou numerar ADRs.
- **Decisão (registro, Classe B):** registrar a conclusão de MU-0.3 com evidências verificáveis. Arquivos editados neste change set:
  1. `docs/20-governanca-pm-plano-baseline-v0.md` — bloco §0 (mapeamento F0–F2 → F-ÚNICO-0/1/2); `[PREMISSA-P1]` marcada substituída por DEC-006(v); cadência "sob demanda, sem SLA" registrada (§3); normativos externos por caminho+sha256 completo; `docs/evidence/` rejeitado (DEC-005); status honesto `partial/condicional`.
  2. `docs/40-operacao-raci-repo-v0.md` — front matter `vigente` (DEC-002) + linha de evidência; matriz RACI inalterada.
  3. `docs/README.md` — índice atualizado (entradas 46/47/48/DECISIONS; contagem `00–48` + DECISIONS + 46; data 2026-11-16); DIV-6 fechado.
  4. `docs/00-painel-gerencial-consolidado.md` — §8 (subagents tech-lead/gerente-produto reconciliação; lacunas_consolidadas atualizadas; proxima_acao; adendo §8.4).
  5. `docs/DECISIONS.md` — DEC-009…DEC-013 adicionados; tabela-resumo e "Propagação pendente" atualizados.
- **Não editados (já reconciliados):** `docs/10`, `docs/30`, `docs/47`, `docs/48`.
- **Não criados:** `docs/evidence/` (DEC-005); nenhum ADR numerado; nenhuma promoção a `approved`/`completed`.
- **Evidências (verificáveis):**
  - Normativos externos pinados (DEC-003), verificados via `sha256sum` em 2026-11-16:
    - `~/.opencode/references/contrato-resumo-subagentes.md` → `163e0aad7654d0a60930e90388afa9b9474ee727f119e94a62337d8321442a60`
    - `~/.opencode/references/autonomia-e-estados.md` → `776af494ee702cf4d3db8837f2b1c0c23450844f9b54e376a052d7adbc42c78a`
  - `git status` pré-commit: modificações em `docs/10`, `docs/20`, `docs/30`, `docs/40`, `docs/47`, `docs/48` + novos em `docs/00`, `docs/README.md`, `docs/DECISIONS.md`.
  - Nenhuma promoção a `approved`/`completed`: status permanece `condicional`/`partial` em todos os canônicos (exceto DEC-001…DEC-006 vigentes e `docs/40` vigente por DEC-002).
- **Alternativas consideradas:** (a) editar 10/30/47/48 — rejeitada (já reconciliados; fora do escopo); (b) criar `docs/evidence/` — rejeitada (DEC-005); (c) numerar ADRs — rejeitada (D-V0-04 pendente).
- **Consequências:** reconciliação MU-0.3 concluída e registrada; pautas D-V0-03/04/05/06 despachadas como DEC-009…DEC-012 (aguardando decisão do Mantenedor); baseline v0 permanece não publicado (DEC-008/CR-013-publicação bloqueada); DIV-6 fechado.
- **Status final:** **registrado — concluído (MU-0.3)** (Classe B — registro; nenhuma aprovação inferida).

---

## ARQUIVO: DEC-014-grill-with-docs-pendencias-pm.md

---
title: "DEC-014 — Registro de grill-with-docs (pendências bloqueantes PM)"
date: "2026-11-16"
project: "sdlc-agentico"
status: "aprovado (Classe C, 2026-11-16) — materializado em docs/21-cronograma-raci-riscos-v0.md"
source: "docs/DECISIONS.md (extração DEC-031)"
---

## DEC-014 — Registro de grill-with-docs (pendências bloqueantes PM) e propostas de resolução (Classe B — registro)

- **Contexto:** sessão `sdlc-agentico-pm-pendencias-bloqueantes` (gerente-projeto, 2026-11-16) consolidou as pendências bloqueantes da especialidade PM: D-V0-01 (restante: infra/CI/gates), D-V0-02 (restante: orçamento formal e cadência de revisão RACI), roadmap F-ÚNICO, riscos, cronograma de 1 semana e tracking em `docs/`. Aplicou grill-with-docs em 2 rodadas × 3 perguntas para lacunas de peso 5 (orçamento formal, cadência de revisão RACI, timing do kickoff D-V0-01). **Nenhuma decisão Classe C final foi tomada; nenhuma promoção a `approved`/`completed`; nenhum ADR numerado; nenhum diretório criado.** Materialização de artefatos (cronograma, RACI, riscos) **não** executada — aguarda aprovação explícita do Mantenedor via subagente de escrita (Class B apenas neste registro).
- **Respostas do grill (Mantenedor, 2026-11-16):**
  1. **Orçamento formal:** sem orçamento monetário; MVP sustentado exclusivamente pelo esforço do Mantenedor (40h/semana). → `[PREMISSA-P7]` (operacional): capacidade = 40h/semana do Mantenedor único; nenhum custo externo; não prometer prazo sem buffer.
  2. **Cadência de revisão RACI/checkpoints:** semanal (1x/semana), fixa. → substitui a cadência "sob demanda" (DEC-006(v)) **apenas** para a revisão RACI/checkpoints semanais; demais decisões permanecem sob demanda sem SLA (DEC-006(v) vigente para aceite/decisão).
  3. **Dono da revisão RACI:** PM delegado (R) com aprovação do Mantenedor (A) — consistente com `docs/40` RACI (PM A/R em governança; Mantenedor A em impactos relevantes).
  4. **Timing do kickoff D-V0-01:** **antes da semana 1** (bloqueia MVP até decisão). → F-ÚNICO-1 permanece bloqueada até kickoff concluído; semana 1 não inicia MVP sem kickoff resolvido.
  5. **D-V0-01 para o MVP de 1 semana:** reabrir kickoff de stack/CI antes do MVP (decisão do Mantenedor no grill) — **não** é resolução de D-V0-01 (continua adiado até kickoff); apenas autoriza a reabertura. Requer decisão Classe C formal (D-V0-01) + registro em `docs/DECISIONS.md` como DEC-015+ quando ocorrer.
- **Propostas de resolução (Class B, reversíveis; não aprovadas):**
  - **PR-01 (D-V0-01 restante — infra/CI/gates):** manter D-V0-01 adiado (DEC-006(i)) como baseline; reabrir kickoff antes da semana 1 (conforme grill #4/#5) com escopo mínimo: stack (condicional LangGraph), repo-alvo (este repo — DEC-006(ii)), CI (nenhuma por ora — DEC-006(iii)) e gates (G0–G3 propostos, thresholds lidos do alvo — D-V0-06). Sem kickoff resolvido, F-ÚNICO-1 permanece bloqueada (R8). **Não criar Makefile/pyproject.toml sem decisão Classe C.**
  - **PR-02 (D-V0-02 restante — orçamento formal):** orçamento monetário = zero (grill #1); capacidade = 40h/semana do Mantenedor único; PERT+30% aplicável sobre capacidade confirmada (40h/sem ≈ 8h/dia, 5 dias). Estimativas declaráveis apenas como `[PREMISSA]` com buffer 30%: `E = ((O+4M+P)/6) × 1.3`. **Não prometer prazo sem buffer** (regra vigente).
  - **PR-03 (D-V0-02 restante — cadência de revisão RACI):** revisão RACI/checkpoints **semanal** (grill #2), PM delegado (R) com aprovação do Mantenedor (A) (grill #3). Atualizar `docs/20` §3 e `docs/40` no próximo change set autorizado (propagação pendente). Demais rituais (revisão de backlog/DoR, review de valor/aceite, change control) permanecem sob demanda sem SLA (DEC-006(v)) até nova decisão.
  - **PR-04 (roadmap F-ÚNICO):** manter `docs/47` (proposta condicional) como mapa vigente; F-ÚNICO-0 executável (documental, baixo risco); F-ÚNICO-1 bloqueada até kickoff D-V0-01 + D-V0-03/04/05/06; F-ÚNICO-2 depende de F-ÚNICO-1. Sem PERT declarável para F-ÚNICO-1/2 (depende de D-V0-01/02).
  - **PR-05 (riscos):** manter R1–R11 (`docs/20`) vigentes; reavaliar R8 (D-V0-01 adiado) após kickoff; R4/R10 (capacidade/bus factor) mitigados parcialmente pela confirmação de 40h/sem + cadência semanal; R9 (drift DECISIONS×change control) e R11 (drift 47/48×10/20/30) permanecem abertos até reconciliação. Novo risco registrado: **R12** — "MVP de 1 semana inviável sem kickoff D-V0-01 resolvido (bloqueio ativo)" | A×A (Crítico) | mitigação: kickoff antes da semana 1; modo documental F-ÚNICO-1 | Mantenedor/PM.
  - **PR-06 (cronograma de 1 semana):** condicional ao kickoff D-V0-01 (antes da semana 1). Proposta de 5 dias úteis (40h) com buffer 30% (PERT), modo documental (sem código) até kickoff resolvido:
    | Dia | Atividade | Dono (R) | Aprovador (A) | Est. PERT E (×1.3) |
    |---|---|---|---|---|
    | pré-S1 (D-2…D-1) | Kickoff D-V0-01 (stack/CI/gates) — gate bloqueante | Mantenedor (A/R) | Mantenedor | — (decisão humana) |
    | D1 | Revisão RACI semanal + atualização `docs/40`/`docs/20` §3 | PM (R) | Mantenedor (A) | 0.5d→0.65d |
    | D2 | Consolidação contrato v1.0.0 (proposta) + semântica de estados (PO/PM/TL) | TL (R) | Mantenedor+PO+PM | 1d→1.3d |
    | D3 | Cronograma PERT+30% + DoR/DoD + change control registro | PM (R) | Mantenedor (A) | 1d→1.3d |
    | D4 | Reconciliação `docs/10/20/30` + painel + README + DECISIONS | PM (R) + TL/PO (C) | Mantenedor (A) | 1.5d→1.95d |
    | D5 | Review de valor (PO) + semáforo + checkpoint + riscos | PO (R) + PM (C) | Mantenedor (A) | 0.5d→0.65d |
    - **Total estimado:** ~5.85d equivalente sobre 5d úteis (117% da capacidade) — **sobrecarga**; re-planejar ou reduzir escopo. Marcar `[PREMISSA]` e `[LACUNA]` de capacidade real por dia.
    - **Bloqueio:** se kickoff D-V0-01 não concluído antes da semana 1, toda a semana 1 permanece em F-ÚNICO-0 documental (sem MVP) — R12 ativo.
  - **PR-07 (tracking em `docs/`):** manter `docs/` como trilha (DEC-006(vi)); estados/IDs nos canônicos e no log; critério operacional de `completed` segue `[LACUNA]` (D-V0-05). Cadência de revisão RACI agora semanal (PR-03). Sem board/issue tracker externo.
- **Riscos e premissas:**
  - `[RISCO] R12` (novo) | A×A (Crítico) | MVP de 1 semana inviável sem kickoff D-V0-01 resolvido | mitigação: kickoff antes da semana 1; modo documental F-ÚNICO-1 | Mantenedor/PM
  - `[RISCO] R4/R10` (capacidade/bus factor) | A×M (Alto) | Mantenedor único 40h/sem; cadência semanal pode sobrecarregar | mitigação: reduzir escopo; delegar PM (R) com aprovação (A); re-planejar se total > 100% capacidade | PM/Mantenedor
  - `[RISCO] R9/R11` (drift documental) | M×A (Alto) | DECISIONS×change control; 47/48×10/20/30 | mitigação: propagação pendente registrada; revisão semanal | PM
  - `[PREMISSA-P7]` (nova, operacional) Orcamento monetario = zero; capacidade = 40h/sem do Mantenedor único; PERT+30% sobre capacidade confirmada; sem custo externo. Teste: capacidade 40h/sem (S08).
  - `[PREMISSA-P8]` (nova, operacional) Cadência de revisão RACI/checkpoints = semanal (1x/semana), PM delegado (R), Mantenedor (A). Teste: checkpoint semanal realizado.
  - `[LACUNA]` Capacidade real por dia (não confirmada); total estimado 117% da capacidade (sobrecarga) — re-planejar.
  - `[LACUNA]` Critério operacional de `completed` no tracking alvo (`docs/`) — D-V0-05.
  - `[LACUNA]` Stack/CI/gates (D-V0-01) — kickoff antes da semana 1; não resolvido.
  - `[LACUNA]` Thresholds de gates (D-V0-06) — lidos do projeto-alvo (inexistente).
- **Alternativas consideradas:**
  - (a) Manter D-V0-01 adiado sem kickoff (status quo) — rejeitada pelo Mantenedor no grill (#4/#5); manteria F-ÚNICO-1 bloqueada indefinidamente.
  - (b) Orcamento monetario > 0 — rejeitada pelo Mantenedor no grill (#1); MVP sem custo externo.
  - (c) Cadência "sob demanda" (DEC-006(v)) para RACI — rejeitada pelo Mantenedor no grill (#2); fixar semanal.
  - (d) Materializar cronograma/RACI/riscos como arquivos novos agora — rejeitada: exige aprovação explícita do Mantenedor via subagente de escrita (regra vigente); apenas registro Class B aqui.
  - (e) Marcar DEC-014 como decisão Classe C — rejeitada: este registro é Class B (proposta/reversível); formalização Classe C ocorre quando o Mantenedor confirmar via DEC-015+.
- **Evidência:** grill-with-docs (2 rodadas × 3 perguntas) realizado em 2026-11-16 (respostas do Mantenedor registradas acima); `docs/00` §5/§8; `docs/20` (R1–R11, P1–P6, §3, §6); `docs/40` (RACI, status vigente DEC-002); `docs/47` (F-ÚNICO-0/1/2, bloqueios); `docs/48` (contrato v1.0.0-PROPOSTA); `docs/DECISIONS.md` (DEC-001…DEC-013); AGENTS.md (regras duras); `~/.opencode/references/contrato-resumo-subagentes.md` e `autonomia-e-estados.md` (normativos).
- **Status final:** **registrado — proposta (Class B)** (grill-with-docs concluído; nenhuma aprovação inferida; nenhuma promoção a `approved`/`completed`; materialização de artefatos aguarda aprovação explícita do Mantenedor; propagação para `docs/20` §3, `docs/40`, `docs/00` §8 e `docs/README.md` pendente no próximo change set autorizado).

---

## ARQUIVO: DEC-015-consolidacao-po-d-v0-03.md

---
title: "DEC-015 — Consolidação PO da pauta D-V0-03 (proposta)"
date: "2026-11-16"
project: "sdlc-agentico"
status: "aprovado (Classe C, 2026-11-16) — materializado em docs/11-visao-mvp-v0.md"
source: "docs/DECISIONS.md (extração DEC-031)"
---

## DEC-015 — Consolidação PO da pauta D-V0-03 (proposta; Classe B — registro)

- **Contexto:** D-V0-03 (painel `docs/00` §5) exige aceite do PO sobre visão, escopo MVP (M1–M3), semântica de estados e metas/KPIs iniciais. É decisão de **valor (Classe C no efeito de aceite)** — exclusiva do PO; nenhum agente pode inferir `approved`. Este registro consolida a proposta do PO (docs/10 §1–§4 + revisão PO dos designs t1–t5) com as premissas operacionais vigentes (capacidade 40h/semana — DEC-014 [PREMISSA-P7]; prazo 1 semana MVP — DEC-014 PR-06; mantenedor único; tracking = docs/ — DEC-006(vi); cadência sob demanda sem SLA para aceite — DEC-006(v); revisão RACI semanal — DEC-014). **Nenhuma decisão Classe C final é tomada; nenhum `approved`/`completed` é declarado; nenhum ADR numerado; nenhum diretório criado; backlog/visão NÃO materializados (aguarda aprovação explícita do Mantenedor).**

- **Proposta consolidada (Classe B — reversível):**

  1. **Visão** (docs/10 §1): SDLC agêntico previsível, auditável e orientado a valor; execução técnica rastreável ponta a ponta; nenhum resultado tratado como valor entregue sem aceite explícito do PO. (Sem alteração de substância.)
  2. **MVP (MoSCoW + WSJF)** (docs/10 §2): Must = M1 (contrato canônico de resumo + validação), M2 (semântica canônica de estados), M3 (fluxo de aceite de valor PO). Should = S1 (rastreabilidade ponta a ponta), S2 (dashboard). Could = C1 (métricas automatizadas), C2 (catálogo de templates). Won't (MVP) = W1 (automação avançada cross-agente). WSJF: M2=13,0 (maior), M1=7,8, M3=6,8. MoSCoW Must = exatamente 3 itens (sem exceção), conforme docs/10.
  3. **Backlog (épicos/histórias)** (docs/10 §2): E1 (Must, M1) H1.1–H1.3; E2 (Must, M2) H2.1–H2.2; E3 (Must, M3) H3.1–H3.3; E4 (Should, S1) H4.1. **Modo documental (F-ÚNICO-0) em 1 semana:** E1+E2+E3 cabem como refinamento documental; E4 (H4.1) adiado para F-ÚNICO-2 (depende de IDs correlacionáveis — [LACUNA]).
  4. **Semântica de estados** (docs/10 §3, docs/48 §iii/iv): três camadas — execução (`done/blocked/partial`), operação (`completed`), valor (`pending/approved/rejected`). `done` ⇏ `completed` ⇏ `approved`; `approved` terminal, exclusivo do PO, exige `evidence`+`decided_by`+`decided_at`; agente nunca escreve `approved`. Critério operacional proposto de `completed` = "item executado (resumo `done` com evidência) + gates aplicáveis da fase atendidos + registro de conclusão no sistema operacional de tracking, com rastreio explícito" — semântica aceita como conceitual; ferramenta exata permanece [LACUNA] (tracking = docs/, sem board/tool — DEC-006(vi)/D-V0-05).
  5. **KPIs mensuráveis em 1 semana (tracking=docs/, sem infra externa)** (docs/10 §4, calibrados para 40h/sem):
     - KPI-1 Conformidade de resumo ≥95% — mensurável por auditoria manual de resumos em 1 semana (gate binário).
     - KPI-2 Clareza de evidência 100% (gate) — mensurável por auditoria.
     - KPI-3 Distinção de estados preservada = 0 ocorrências de `done/completed` tratado como `approved` sem decisão do PO — mensurável por revisão.
     - KPI-4 Lead time até decisão do PO — parcialmente mensurável (requer registro de datas; [LACUNA] baseline); meta inicial [LACUNA] (sem SLA — DEC-006(v)); calibrar após 2 iterações.
     - KPI-5 Taxa de retrabalho pós-decisão — NÃO mensurável em 1 semana (tendência); adiado para F-ÚNICO-2.
     - KPI-6 Visibilidade de lacunas 100% em casos aplicáveis — mensurável por auditoria.
     - Metas de 1 semana (gates binários): KPI-1, KPI-2, KPI-3, KPI-6. KPI-4 e KPI-5 permanecem [LACUNA] com tracking manual.
  6. **Aceite de valor (Decision/Acceptance v0)** (docs/10 §3.3, docs/48): `pending|approved|rejected`; `approved` terminal, exige `evidence`+`decided_by=PO`+`decided_at`; `rejected` exige `rationale`; `rejected→pending` somente com nova evidência. Handoff PR→aceite PO inexistente (lacuna da revisão PO) — registrado como [LACUNA] a materializar em F-ÚNICO-1 (não bloqueia a proposta).
  7. **Mecanismo de feedback/aceite (MVP)** (docs/10 §4): pronto para aceite (done+evidência+critérios) → orquestrador marca "valor pendente de aceite do PO" → PO valida Given/When/Then + evidências → decisão registrada → se rejected, rationale acionável + condição de nova submissão → revisão periódica de rejeições/lacunas/conformidade.

- **Grill-with-docs aplicado (2 rodadas × 3 perguntas, lacunas de peso 5):**
  - Rodada 1:
    - Q1 (KPIs mensuráveis): Quais dos 6 KPIs são mensuráveis em 1 semana com tracking=docs/? → Resposta: KPI-1/2/3/6 mensuráveis por auditoria manual; KPI-4 parcial; KPI-5 não mensurável em 1 semana. Ação: metas de 1 semana = KPI-1/2/3/6 como gates binários; KPI-4/5 = [LACUNA] com tracking manual, calibrar em F-ÚNICO-2.
    - Q2 (semântica de estados): O critério operacional proposto de `completed` deve ser aceito como canônico ou permanecer [LACUNA]? → Resposta: aceitar a semântica conceitual; ferramenta exata permanece [LACUNA] (tracking=docs/, sem board/tool; D-V0-05). Não promover baseline sem D-V0-05.
    - Q3 (handoff PR→aceite): O pacote mínimo de evidência é suficiente ou falta o handoff? → Resposta: lacuna confirmada (revisão PO ses_e1b33e791ffeK0gwIR9QY7Y7z5: handoff PR→aceite PO inexistente; AC Given/When/Then ausentes nos designs; KPIs não instrumentáveis). Ação: adicionar à DoR de H3.1/H3.2 o campo "handoff: PR/entrega → pacote de evidência → fila de aceite do PO" como [LACUNA] a materializar em F-ÚNICO-1. Não bloqueia a proposta de valor.
  - Rodada 2:
    - Q4 (capacidade/backlog): Com 40h/sem e 1 semana (modo documental, sem código), quais histórias cabem? → Resposta: E1+E2+E3 cabem como refinamento documental (≈3d/24h com buffer 30% sobre 40h); E4 (H4.1) adiado para F-ÚNICO-2. Estimativa PERT: 40h = 5d×8h; buffer 30% ⇒ ~30h úteis.
    - Q5 (rastreabilidade): E4/H4.1 pode entrar no MVP de 1 semana sem IDs correlacionáveis? → Resposta: Não. Manter E4 como Should (S1); [LACUNA] "identificadores correlacionáveis e storage de trilha" registrada. E4 entra em F-ÚNICO-2.
    - Q6 (cadência de aceite): Lead time viável com mantenedor único + revisão semanal? → Resposta: lead time KPI-4 permanece [LACUNA] (sem SLA de decisão — DEC-006(v) para aceite; revisão semanal cobre RACI/checkpoints, não aceite). Proposta: medir em dias entre "pronto para aceite" e decisão; meta inicial [LACUNA] a calibrar após 2 iterações. Risco R7 mitigado por pacote mínimo de evidência + cadência sob demanda.

- **Lacunas persistentes (registradas, não resolvidas silenciosamente):**
  - [LACUNA] D-V0-01 adiado (DEC-006(i)): stack/CI/repo-alvo indefinidos ⇒ F-ÚNICO-1 bloqueada; implementação não iniciada; MVP de 1 semana = modo documental (F-ÚNICO-0).
  - [LACUNA] D-V0-03 pendente (Classe C): este registro é proposta, não aceite; `approved` exclusivo do PO com evidência.
  - [LACUNA] D-V0-04 pendente (Classe C): baseline técnica/ADRs A–G sem número; `adr_ref="none"`.
  - [LACUNA] D-V0-05 pendente (Classe C): contrato v1.0.0 não adotado; `0.1.0-draft` vigente nos designs.
  - [LACUNA] D-V0-06 pendente (Classe C): política de gates/thresholds; "no new errors" sem baseline.
  - [LACUNA] Handoff PR→aceite PO inexistente (revisão PO); AC Given/When/Then ausentes nos designs t1–t5.
  - [LACUNA] KPIs não instrumentáveis (revisão PO); métricas baseline inexistentes.
  - [LACUNA] Identificadores correlacionáveis e storage de trilha/evidências/decisões (E4 adiado).
  - [LACUNA] Critério operacional exato de `completed` no tracking alvo (docs/ como trilha, sem board/tool).
  - [LACUNA] Capacidade real por dia (total estimado 117% da capacidade — sobrecarga; re-planejar).
  - [LACUNA] DEC-007 (política de segredos) permanece [LACUNA] aberta.

- **Conflitos registrados (não resolvidos silenciosamente):**
  - DIV-1 (roadmap PM F0–F2 × TL F0–F5 × PO M1–M3) — mapa em docs/47 §1; em andamento.
  - DIV-2 (`schema_version 0.1.0-draft` × v1.0.0) — proposta em docs/48; em andamento.
  - Divergência revisão PO: KPIs não instrumentáveis / AC ausentes nos designs — registrada como [LACUNA], não resolvida.

- **Premissas operacionais (vigentes, com teste correspondente):**
  - P1: MVP M1–M3 entregue em 1 semana com 40h/sem — teste: escopo documental (F-ÚNICO-0) cabe em 5d×8h com buffer 30% (~30h úteis); F-ÚNICO-1 bloqueada por D-V0-01 (R8) — não prometer código.
  - P2: KPIs mensuráveis sem infra externa (docs/) — teste: KPI-1/2/3/6 auditáveis manualmente em 1 semana; KPI-4/5 [LACUNA].
  - [PREMISSA-P7] (DEC-014): orçamento monetário = zero; capacidade = 40h/sem do Mantenedor único; PERT+30% sobre capacidade confirmada.
  - [PREMISSA-P8] (DEC-014): cadência de revisão RACI/checkpoints = semanal (1x/semana), PM delegado (R), Mantenedor (A).

- **Riscos de produto (vigentes):** R1 (ambiguidade contratual), R2 (rastreabilidade), R4 (capacidade), R7 (gargalo de aceite PO), R8 (D-V0-01 adiado ⇒ F-ÚNICO-1 bloqueada), R10 (bus factor 1), R11 (drift documental), R12 (MVP de 1 semana inviável sem kickoff D-V0-01 — Crítico).

- **Alternativas consideradas:**
  - (a) Declarar D-V0-03 aprovado agora — rejeitada: viola regra dura (aceite de valor é Classe C, exclusivo do PO, com evidência; nenhum agente infere `approved`).
  - (b) Materializar backlog/visão em arquivos novos (docs/product/*) — rejeitada: exige aprovação explícita do Mantenedor via subagente de escrita; não concedida.
  - (c) Promover ADR/baseline — rejeitada: D-V0-04 pendente (Classe C).
  - (d) Resolver lacunas de peso 5 silenciosamente — rejeitada: regra R2/R8; registradas como [LACUNA].
  - (e) Criar diretórios/ADRs numerados — rejeitada: sem decisão Classe C (AGENTS.md regra dura).

- **Consequências:** proposta consolidada e registrada (Classe B, reversível); nenhuma promoção a `approved`/`completed`; D-V0-03 permanece pendente (Classe C) aguardando decisão do Mantenedor; backlog/visão permanecem não materializados; publicação do baseline bloqueada (DEC-008/CR-013-publicação); baseline v0 permanece `condicional`/não pronta.

- **Decisão Recomendada (proposta do PO, 2026-11-16):** **Sim** — aceitar a proposta consolidada (visão/MVP M1–M3, semântica de estados, KPIs mensuráveis em 1 semana como gates binários KPI-1/2/3/6, aceite de valor, backlog E1–E4 com E4 adiado) condicionada ao modo documental (sem código) até D-V0-01 resolvido, com resolução das lacunas registradas (handoff PR→aceite, AC Given/When/Then, KPIs instrumentáveis, IDs correlacionáveis). Classificação: **[RESOLVIDO-PROPOSTA]** (não aprovado; aguarda decisão humana Classe C).

- **Ressalvas:** PO — no-go para aceite/implementação até D-V0-03/04/05/06; PM — consenso condicional, divergência residual de ritmo; TL — consenso condicional de substância. Aceite de valor permanece exclusivo do PO.

- **Evidência:** `docs/10-*` §1–§4; `docs/00` §5/§8 (D-V0-03; revisão PO ses_e1b33e791ffeK0gwIR9QY7Y7z5); `docs/20-*` (R1–R11, P1–P6, PR-01…PR-07); `docs/30-*` (ADRs A–G, gates G0–G3); `docs/47-*` (F-ÚNICO-0/1/2, bloqueios, DIV-1/2); `docs/48-*` (semântica de estados, critério de `completed`, exit codes); `docs/DECISIONS.md` (DEC-001…DEC-014); `docs/README.md`; AGENTS.md (regras duras); `~/.opencode/references/contrato-resumo-subagentes.md` (sha256 `163e0aad…`); `~/.opencode/references/autonomia-e-estados.md` (sha256 `776af494…`); grill-with-docs 2×3 (respostas registradas acima).

- **Status final:** **registrado — proposta (Classe B)** (consolidação PO de D-V0-03; nenhuma aprovação inferida; nenhuma promoção a `approved`/`completed`; materialização de backlog/visão aguarda aprovação explícita do Mantenedor via subagente de escrita; propagação para `docs/10`/`docs/00`/`docs/README.md` pendente no próximo change set autorizado).

---

## ARQUIVO: DEC-016-consolidacao-tl-d-v0-04-05-06.md

---
title: "DEC-016 — Consolidação TL das pautas D-V0-04/05/06 (proposta)"
date: "2026-11-16"
project: "sdlc-agentico"
status: "aprovado (Classe C, 2026-11-16) — materializado em docs/adr/core/ADR-001…ADR-007 + Makefile/pyproject.toml"
source: "docs/DECISIONS.md (extração DEC-031)"
---

## DEC-016 — Consolidação TL das pautas D-V0-04/05/06, CR-008-C, CR-009-C, arquitetura e dívida técnica (proposta; Classe B — registro)

- **Contexto:** pendências bloqueantes da especialidade TL: D-V0-04 (aprovação da baseline técnica e ADRs iniciais A–G + convenção/numeração canônica de ADRs), D-V0-05 (consolidação do contrato canônico v1.0.0), D-V0-06 (política unificada de gates/evidência/thresholds), CR-008-C (unificação de gates), CR-009-C (LangGraph — dormente, condicional a D-V0-01), arquitetura (dispatcher+agregador, SoT/event-log, idempotência, contratos versionados, estados/autonomia A/B/C, qualidade incremental, observabilidade/segurança) e dívida técnica. Aplicou-se grill-with-docs em 2 rodadas × 3 perguntas para lacunas de peso 5 (numeração ADR, thresholds, convenção ADR, dívida documental, CR-008-C). **Nenhuma decisão Classe C final foi tomada; nenhuma promoção a `approved`/`completed`; nenhum ADR numerado; nenhum diretório/Makefile/pyproject.toml criado.** Materialização de artefatos (ADRs numerados, contrato adotado, Makefile, pyproject.toml) **não** executada — aguarda aprovação explícita do Mantenedor via subagente de escrita (Classe B apenas neste registro).

- **Respostas do grill (Mantenedor, 2026-11-16):**
  - Rodada 1:
    1. **Numeração ADR:** reiniciar local (ADR-001…) — namespace isolado ao repo `sdlc-agentico`; citação por caminho (ADR-009) evita ambiguidade prática. NÃO continuar da árvore compartilhada (019+).
    2. **Thresholds:** `[LACUNA]` + parametrização (fail-closed, exit_code 6) até o projeto-alvo existir; thresholds lidos do `pyproject.toml` do projeto-alvo quando existir; "no new errors" sobre baseline declarada. NÃO adotar default conservador hardcoded.
    3. **Kickoff D-V0-01:** reabrir antes da semana 1 (conforme DEC-014) com escopo mínimo (stack condicional LangGraph, repo-alvo este repo, CI nenhuma, gates G0–G3 propostos). LangGraph permanece condicional até decisão formal de D-V0-01; F-ÚNICO-1 bloqueada até kickoff + D-V0-03/04/05/06.
  - Rodada 2:
    4. **Convenção ADR:** confirmada conforme `docs/30` — status `proposed|accepted|superseded|rejected`, data, contexto, decisão, alternativas, trade-offs, consequências, evidências; slug kebab-case.
    5. **Dívida técnica:** registrada como dívida documental (drift, lacunas, riscos R1–R12) em `docs/DECISIONS.md`; sem backlog separado (tracking = `docs/`). Criar `docs/tech/debt.md` exigiria decisão Classe C (estrutura de diretórios pendente).
    6. **CR-008-C:** unificação feita agora (documental) — G0–G3 × exit_code → AgentState × contrato v1.0.0 registrada como proposta (Classe B); materialização (Makefile) somente após D-V0-06 decidida + projeto-alvo existente.

- **Proposta consolidada (Classe B, reversível):**

  1. **ADRs A–G (D-V0-04):** manter como proposta (`status: proposed`), **sem número atribuído**, até D-V0-04 decidida. Convenção canônica (proposta): `docs/adr/core/ADR-<NNN>-<slug-kebab>.md`, **numeração local reiniciando em ADR-001** (namespace isolado ao repo; citação por caminho conforme ADR-009 do ecossistema); status `proposed|accepted|superseded|rejected`; campos: data, contexto, decisão, alternativas consideradas, trade-offs, consequências, evidências. **Sem criar diretório `docs/adr/` nem ADRs numerados sem decisão Classe C** (AGENTS.md regra dura; DEC-008 bloqueia publicação). Atribuição de `adr_ref` permanece `none` até D-V0-04.
  2. **Contrato canônico v1.0.0 (D-V0-05):** manter `docs/48-contrato-canonico-v1-0-0-proposta-v0.md` como proposta até D-V0-05 decidida. Migração aditiva `0.1.0-draft → 1.0.0` (sem remoção/re-tipagem de campos; minor aditivo; major exige migração explícita). `completed` ≠ `approved`; `approved` terminal e exclusivo do PO (com `evidence` + `decided_by` + `decided_at`); agente nunca escreve `approved`. Sem efeito normativo até adoção (Classe C). `machine_readable.schema_version` ("1.0") × `schema_version` de contrato ("1.0.0") permanece decisão de D-V0-05.
  3. **Gates (D-V0-06 + CR-008-C):** política unificada registrada como proposta (Classe B, agora): G0 (schema/contrato, lint/format de artefatos normativos, checagem de links/paths), G1 (testes do núcleo + smoke dispatcher→agregação + correlação/lineage), G2 (cobertura mínima lida do `pyproject.toml` do projeto-alvo + análise estática/tipos + SAST básico + SLOs), G3 (performance/carga se aplicável + revisão de ADRs + auditoria periódica) × `exit_code → AgentState` (docs/42 §2, incluindo linha 6 fail-closed) × contrato v1.0.0 (docs/48 §v). Thresholds: `[LACUNA]` + parametrização (fail-closed, exit_code 6) até o projeto-alvo existir; "no new errors" sobre baseline declarada; thresholds numéricos lidos do `pyproject.toml` do projeto-alvo quando existir (nunca hardcoded). **Materialização (Makefile/pyproject.toml) somente após D-V0-06 decidida + projeto-alvo existente**; não criar sem decisão Classe C (DEC-006(i) mantém D-V0-01 adiado).
  4. **LangGraph / CR-009-C:** reabrir kickoff D-V0-01 antes da semana 1 (conforme DEC-014 PR-01) com escopo mínimo (stack condicional LangGraph, repo-alvo este repo — DEC-006(ii), CI nenhuma — DEC-006(iii), gates G0–G3 propostos, thresholds lidos do alvo — D-V0-06). LangGraph permanece **condicional** até decisão formal de D-V0-01 (Classe C); F-ÚNICO-1 bloqueada até kickoff + D-V0-03/04/05/06. CR-009-C permanece dormente hoje (sem efeito até D-V0-01 decidida).
  5. **Arquitetura (ADRs A–G):** manter como proposta até D-V0-04: ADR-A (orquestrador dispatcher+agregador, sem domínio), ADR-B (SoT central + event log append-only), ADR-C (idempotência + ingestão at-least-once com dedupe), ADR-D (contratos versionados, envelope + resumo + JSON, validação na borda), ADR-E (modelo de estados e autonomia, execução vs aceite, A/B/C), ADR-F (qualidade incremental por gates e evidência, "no new errors"), ADR-G (observabilidade e segurança mínima by design). Status `proposed`; sem número; sem promoção.
  6. **Dívida técnica (documental):** registrada em `docs/DECISIONS.md` (esta entrada + R1–R12, DIV-1…DIV-6). Itens vigentes: DIV-1 (roadmap PM F0–F2 × TL F0–F5 × PO M1–M3) — em andamento; DIV-2 (`schema_version 0.1.0-draft` × v1.0.0) — em andamento; DIV-3 (ata 46 existente) — fechado; DIV-4 (exit_code 6) — fechado; DIV-5 (inclusão condicional 41–45) — fechado (inclusão condicional vigente); DIV-6 (índice README) — fechado. Riscos vigentes R1–R12 (R8 D-V0-01 adiado, R10 bus factor 1, R11 drift documental, R12 MVP de 1 semana inviável sem kickoff). Sem código neste repo ⇒ sem dívida de código; dívida é documental (drift, lacunas, inconsistências). Sem backlog separado (tracking = `docs/`).

- **Lacunas persistentes (registradas, não resolvidas silenciosamente):**
  - [LACUNA] D-V0-01 adiado (DEC-006(i)): stack/CI/repo-alvo indefinidos ⇒ F-ÚNICO-1 bloqueada; implementação não iniciada; kickoff reaberto antes da semana 1 (DEC-014/DEC-016) mas decisão formal (Classe C) pendente.
  - [LACUNA] D-V0-03 pendente (Classe C): aceite do PO sobre visão/MVP/estados/KPIs; este registro é proposta, não aceite; `approved` exclusivo do PO com evidência.
  - [LACUNA] D-V0-04 pendente (Classe C): baseline técnica/ADRs A–G sem número; `adr_ref="none"`; convenção de numeração (local ADR-001…) proposta mas não adotada.
  - [LACUNA] D-V0-05 pendente (Classe C): contrato v1.0.0 não adotado; `0.1.0-draft` vigente nos designs.
  - [LACUNA] D-V0-06 pendente (Classe C): política de gates/thresholds; "no new errors" sem baseline; thresholds numéricos inexistentes (sem `pyproject.toml`).
  - [LACUNA] CR-008-C: unificação registrada como proposta (Classe B); materialização (Makefile) após D-V0-06 + projeto-alvo.
  - [LACUNA] CR-009-C: LangGraph dormente; sem efeito até D-V0-01 decidida.
  - [LACUNA] CR-013-publicação: baseline v0 não publicado; bloqueada por D-V0-03/04/05/06 + DEC-008.
  - [LACUNA] Critério operacional exato de `completed` no tracking alvo (`docs/` como trilha, sem board/tool) — D-V0-05.
  - [LACUNA] Identificadores correlacionáveis e storage de trilha/evidências/decisões (E4 adiado para F-ÚNICO-2).
  - [LACUNA] Capacidade real por dia (total estimado 117% da capacidade — sobrecarga; re-planejar).
  - [LACUNA] DEC-007 (política de segredos) permanece aberta (gatilho: D-V0-01 resolvido).
  - [LACUNA] Handoff PR→aceite PO inexistente; AC Given/When/Then ausentes nos designs t1–t5 (revisão PO).
  - [LACUNA] KPIs não instrumentáveis (revisão PO); métricas baseline inexistentes.

- **Conflitos registrados (não resolvidos silenciosamente):**
  - DIV-1 (roadmap PM F0–F2 × TL F0–F5 × PO M1–M3) — mapa em `docs/47` §1; em andamento.
  - DIV-2 (`schema_version 0.1.0-draft` × v1.0.0) — proposta em `docs/48`; em andamento.
  - Divergência revisão PO: KPIs não instrumentáveis / AC ausentes nos designs — registrada como [LACUNA], não resolvida.

- **Premissas operacionais (vigentes, com teste correspondente):**
  - P1: MVP M1–M3 entregue em 1 semana com 40h/sem — teste: escopo documental (F-ÚNICO-0) cabe em 5d×8h com buffer 30% (~30h úteis); F-ÚNICO-1 bloqueada por D-V0-01 (R8) — não prometer código.
  - P2: KPIs mensuráveis sem infra externa (docs/) — teste: KPI-1/2/3/6 auditáveis manualmente em 1 semana; KPI-4/5 [LACUNA].
  - [PREMISSA-P7] (DEC-014): orçamento monetário = zero; capacidade = 40h/sem do Mantenedor único; PERT+30% sobre capacidade confirmada.
  - [PREMISSA-P8] (DEC-014): cadência de revisão RACI/checkpoints = semanal (1x/semana), PM delegado (R), Mantenedor (A).
  - P3 (DEC-016): numeração de ADRs reinicia local em ADR-001 (namespace isolado ao repo; citação por caminho). Teste: nenhum id nu citado sem caminho (ADR-009).
  - P4 (DEC-016): thresholds parametrizados (fail-closed exit_code 6) até projeto-alvo existir. Teste: nenhum número de cobertura/lint/types hardcoded em justificativa.
  - P5 (DEC-016): kickoff D-V0-01 reaberto antes da semana 1 (escopo mínimo). Teste: F-ÚNICO-1 permanece bloqueada até decisão formal.

- **Riscos vigentes (topo):** R1 (ambiguidade contratual), R2 (rastreabilidade), R3 (gates), R4 (capacidade), R6 (dependências), R7 (gargalo de aceite PO), R8 (D-V0-01 adiado ⇒ F-ÚNICO-1 bloqueada), R9 (drift DECISIONS×change control), R10 (bus factor 1), R11 (drift documental), R12 (MVP de 1 semana inviável sem kickoff D-V0-01 — Crítico). Mitigações ativas conforme DEC-014/DEC-016.

- **Alternativas consideradas:**
  - (a) Numerar ADRs continuando da árvore compartilhada (019+) — rejeitada pelo Mantenedor (grill #1): namespace isolado ao repo é suficiente; citação por caminho evita ambiguidade.
  - (b) Adotar default conservador de cobertura (ex.: ≥ 80%) hardcoded — rejeitada pelo Mantenedor (grill #2): violaria regra "thresholds lidos do projeto-alvo"; parametrização + fail-closed é a política.
  - (c) Manter D-V0-01 adiado indefinidamente — rejeitada pelo Mantenedor (grill #3): kickoff antes da semana 1 (DEC-014) autorizado; LangGraph permanece condicional.
  - (d) Criar backlog separado de dívida técnica (`docs/tech/debt.md`) — rejeitada pelo Mantenedor (grill #5): tracking = `docs/`; DECISIONS.md é o log canônico; criar diretório exige decisão Classe C (estrutura pendente).
  - (e) Aguardar D-V0-06 para registrar CR-008-C — rejeitada pelo Mantenedor (grill #6): unificação documental (Classe B) pode ser registrada agora; materialização (Makefile) após D-V0-06 + projeto-alvo.
  - (f) Declarar D-V0-04/05/06 aprovados agora — rejeitada: viola regra dura (Classe C, aprovação humana explícita; execução ≠ `approved`).
  - (g) Materializar ADRs numerados/contrato/Makefile/pyproject.toml agora — rejeitada: exige aprovação explícita do Mantenedor via subagente de escrita; não concedida.
  - (h) Resolver lacunas de peso 5 silenciosamente — rejeitada: regra R2/R8; registradas como [LACUNA].

- **Consequências:** proposta consolidada e registrada (Classe B, reversível); nenhuma promoção a `approved`/`completed`; D-V0-04/05/06 permanecem pendentes (Classe C) aguardando decisão do Mantenedor; ADRs A–G permanecem sem número (`adr_ref="none"`); contrato v1.0.0 permanece proposta (sem efeito normativo); gates permanecem propostos (sem Makefile/pyproject.toml); LangGraph permanece condicional; dívida técnica documental registrada (sem backlog separado); publicação do baseline bloqueada (DEC-008/CR-013-publicação); baseline v0 permanece `condicional`/não pronta (2 PASS parciais, 4 FAIL — painel §8.3). Propagação para `docs/30`, `docs/47`, `docs/48`, `docs/00` §8 e `docs/README.md` pendente no próximo change set autorizado.

- **Decisão Recomendada (proposta do TL, 2026-11-16):** **Sim** — aceitar a proposta consolidada TL (ADRs A–G como proposta com convenção de numeração local ADR-001…; contrato v1.0.0 como proposta com migração aditiva; política de gates unificada documentalmente com thresholds parametrizados; LangGraph condicional com kickoff antes da semana 1; arquitetura dispatcher+agregador/SoT/idempotência/contratos/estados/qualidade/observabilidade como proposta; dívida técnica documental registrada em DECISIONS.md) condicionada ao modo documental (sem código) até D-V0-01 resolvido, com resolução das lacunas registradas. Classificação: **[RESOLVIDO-PROPOSTA]** (não aprovado; aguarda decisão humana Classe C).

- **Ressalvas:** TL — consenso condicional de substância com PO/PM; PO — aceite de valor reservado ao PO; PM — consenso condicional, divergência residual de ritmo; Mantenedor — decisão Classe C pendente para D-V0-04/05/06/CR-008-C/CR-009-C/CR-013-publicação; aceite de valor permanece exclusivo do PO.

- **Evidência:** `docs/30-arquitetura-tech-lead-baseline-v0.md` (ADRs A–G, gates G0–G3, contratos, riscos/lacunas); `docs/47-roadmap-unico-fundacao-mvp-evolucao-v0.md` (F-ÚNICO-0/1/2, bloqueios, DIV-1…DIV-6); `docs/48-contrato-canonico-v1-0-0-proposta-v0.md` (contrato v1.0.0, semântica de estados, exit codes); `docs/42-mapeamento-gates-makefile-v0.md` §2 (exit_code 6 fail-closed); `docs/00-painel-gerencial-consolidado.md` §5/§8 (D-V0-04/05/06, lacunas, bloqueios); `docs/DECISIONS.md` (DEC-001…DEC-015); `docs/10-produto-po-visao-mvp-baseline-v0.md` (semântica de estados, KPIs); `docs/20-governanca-pm-plano-baseline-v0.md` (R1–R12, P1–P8, PR-01…PR-07); `docs/README.md` (índice canônicos); AGENTS.md (regras duras, precedência); `~/.opencode/references/contrato-resumo-subagentes.md` (sha256 `163e0aad…`); `~/.opencode/references/autonomia-e-estados.md` (sha256 `776af494…`); `~/.agents/adr/core/INDEX.md` (convenção de numeração, ADR-016/017/018 existentes, citação por caminho — ADR-009); grill-with-docs 2×3 (respostas registradas acima).

- **Status final:** **registrado — proposta (Classe B)** (consolidação TL de D-V0-04/05/06, CR-008-C, CR-009-C, arquitetura e dívida técnica; nenhuma aprovação inferida; nenhuma promoção a `approved`/`completed`; nenhum ADR numerado; nenhum diretório/Makefile/pyproject.toml criado; materialização aguarda aprovação explícita do Mantenedor via subagente de escrita; propagação para `docs/30`/`docs/47`/`docs/48`/`docs/00`/`docs/README.md` pendente no próximo change set autorizado). [ATUALIZADO 2026-11-16: materialização Classe C concluída — ADR-001…ADR-007 (status proposed) em docs/adr/core/; Makefile e pyproject.toml na raiz (parametrizados, fail-closed). Nenhuma promoção a approved/completed.]

---

## ARQUIVO: DEC-017-mudanca-identidade-repositorio.md

---
title: "DEC-017 — Mudança de identidade do repositório: documentação + gates/CI"
date: "2026-11-16"
project: "sdlc-agentico"
status: "registrado — mudança de identidade documentada em AGENTS.md"
source: "docs/DECISIONS.md (extração DEC-031)"
---

## DEC-017 — Mudança de identidade do repositório: documentação + gates/CI (registro; Classe B)

- **Contexto:** o repo era "somente documentação" (sem código-fonte, manifests, build, testes, lint, CI). Em 2026-11-16 o Mantenedor aprovou (Classe C) a materialização de gates/CI parametrizados (Makefile + pyproject.toml) e ADRs numerados, alterando a identidade do repo para "documentação + gates/CI parametrizados (fail-closed)". A implementação de aplicação (F-ÚNICO-1) permanece bloqueada por D-V0-01 (adiado).
- **Decisão:** registrar a mudança de identidade; qualificar AGENTS.md ("Somente documentação" → "documentação + gates/CI parametrizados (sem código de aplicação)"). Makefile/pyproject.toml criados com thresholds parametrizados (fail_under=0 placeholder) e fail-closed (exit_code 6) para ausência de pyproject.toml.
- **Status:** registrado (Classe B — registro; efeito Classe C executado via DEC-009…DEC-012/DEC-014…DEC-016).
- **Consequências:** repo agora tem verificação documental (lint/typecheck/test/build/audit) parametrizada; thresholds reais pendentes de D-V0-06; implementação de aplicação não iniciada (F-ÚNICO-1 bloqueada).
- **Evidência:** Makefile, pyproject.toml, AGENTS.md (qualificado), docs/README.md, docs/00 (adendo §8.6).
- **Lacunas persistentes:** D-V0-01 adiado; thresholds reais [LACUNA]; completed operacional indefinido; IDs/storage; capacidade real; DEC-007.

---

## ARQUIVO: DEC-018-d-v0-01-stack-python.md

---
title: "DEC-018 — D-V0-01 resolvido (Opção B): stack mínima Python 3.12"
date: "2026-11-17"
project: "sdlc-agentico"
status: "vigente"
source: "docs/DECISIONS.md (extração DEC-031)"
---

## DEC-018 — Resolução de D-V0-01 (Opção B): stack mínima definida (Classe C, 2026-11-17)

- **Contexto:** D-V0-01 permaneceu adiado desde DEC-006(i) (stack/infra/repo/CI/gates indefinidos), bloqueando F-ÚNICO-1 (R8) e mantendo o repo em modo documental. Em 2026-11-17 o Mantenedor decidiu (Classe C, Opção B) resolver D-V0-01 com stack mínima, desbloqueando F-ÚNICO-1 com infraestrutura real mínima e eliminando o bloqueio crítico R8/R12 para o MVP.
- **Decisão (Classe C, decided_by Lucinei, 2026-11-17):**
  1. **D-V0-01 RESOLVIDO** — stack mínima definida: **Python 3.12 + pytest + ruff + mypy**, **sem CI externo**.
  2. **pyproject.toml real** com thresholds **absolutos** (hardcoded, não parametrizados): **cobertura ≥ 50%** (fail_under = 50) e **0 erros críticos** (ruff/mypy sem erros bloqueantes).
  3. **F-ÚNICO-1 desbloqueada** — infraestrutura real mínima (repo-alvo = este repositório, DEC-006(ii)); Makefile/pyproject.toml existentes atualizados para os thresholds absolutos; gates G0–G1 executáveis localmente.
  4. LangGraph permanece **condicional** (CR-009-C dormente); máquina de estados Python pura (já implementada em `src/`) é a baseline de execução; LangGraph pode ser adotado ou substituído por decisão futura.
  5. Sem CI externo (DEC-006(iii) mantido: nenhuma infra de CI; gates rodam localmente via Makefile).
- **Alternativas consideradas:**
  - (a) Manter D-V0-01 adiado (status quo) — rejeitada: mantinha F-ÚNICO-1 bloqueada indefinidamente (R8/R12).
  - (b) Stack expandida (Python 3.11/Poetry/GitHub Actions, conforme auditoria externa Antigravity) — rejeitada: inventaria contexto não decidido; viola regra "não inventar stack"; exige infra não disponível.
  - (c) Thresholds parametrizados (fail_under=0) — rejeitada: a decisão Opção B fixa valores absolutos (≥50% cobertura, 0 erros críticos) para destravar o MVP; parametrização permanece para projetos-alvo futuros.
- **Consequências:**
  - D-V0-01 deixa de ser `[LACUNA]`/adiado; R8 (estagnação por stack adiada) → **mitigado**; R12 (MVP de 1 semana inviável sem kickoff) → **mitigado** (F-ÚNICO-1 desbloqueada).
  - F-ÚNICO-1 passa de "bloqueada" para "desbloqueada (condicionada a D-V0-03/04/05/06 para aceite/contrato)".
  - `pyproject.toml` real (thresholds absolutos) a ser materializado/atualizado pelo `code-implementer` no próximo change set; Makefile atualizado para os alvos com thresholds.
  - DEC-007 (política de segredos) permanece `[LACUNA]` aberta com gatilho reavaliado (stack agora definida — reavaliação permitida, mas decisão formal pendente).
  - Nenhuma promoção a `approved`/`completed` de artefatos de valor; `approved` permanece exclusivo do PO.
- **Evidência:** decisão do Mantenedor (Lucinei, Classe C, 2026-11-17, Opção B); `docs/00` §5 (D-V0-01); `docs/47` §6 (critérios de promoção); `docs/DECISIONS.md` DEC-006(i) (adiamento original) e DEC-014/DEC-016 (kickoff/reabertura); `pyproject.toml`/`Makefile` do repo (a ser atualizados).
- **Status final:** **vigente** (decisão humana Classe C, 2026-11-17).

---

## ARQUIVO: DEC-019-d-v0-03-aceite-po-materializado.md

---
title: "DEC-019 — D-V0-03 — Aceite do PO aprovado e materializado"
date: "2026-11-17"
project: "sdlc-agentico"
status: "vigente"
source: "docs/DECISIONS.md (extração DEC-031)"
---

## DEC-019 — D-V0-03: Aceite do PO sobre visão, MVP, estados e KPIs (Classe C, 2026-11-17)

- **Contexto:** D-V0-03 (painel `docs/00` §5) exige aceite do PO sobre visão, escopo MVP (M1–M3), semântica de estados e metas/KPIs iniciais. Registrada como pauta DEC-009/DEC-015 ([RESOLVIDO-PROPOSTA], 2026-11-16). Em 2026-11-17 o Mantenedor formaliza (Classe C) a aprovação e materialização.
- **Decisão (Classe C, decided_by Lucinei, 2026-11-17):** **APROVADO E MATERIALIZADO.** Visão/MVP/estados/KPIs materializados em `docs/10-produto-po-visao-mvp-baseline-v0.md` e `docs/11-visao-mvp-v0.md`; semântica canônica de estados em `docs/41-agentstate-esquema-v0.md`. `approved` de valor permanece pendente de aceite explícito do PO (execução ≠ valor).
- **Referência:** DEC-009, DEC-015 (pautas registradas em 2026-11-16).
- **Artefatos:** `docs/10`, `docs/11`, `docs/41`.
- **Nota:** KPIs instrumentáveis pendentes de implementação; KPI-4 (lead time) e KPI-5 (taxa de retrabalho) permanecem `[LACUNA]` com tracking manual.
- **Status final:** **vigente** (decisão humana Classe C, 2026-11-17).

---

## ARQUIVO: DEC-020-d-v0-04-adrs-accepted.md

---
title: "DEC-020 — D-V0-04 — Baseline técnica e ADRs accepted"
date: "2026-11-17"
project: "sdlc-agentico"
status: "vigente"
source: "docs/DECISIONS.md (extração DEC-031)"
---

## DEC-020 — D-V0-04: Aprovação da baseline técnica e ADRs iniciais (Classe C, 2026-11-17)

- **Contexto:** D-V0-04 (painel `docs/00` §5) exige aprovação da baseline técnica e dos ADRs iniciais (A–G) e da convenção/numeração canônica de ADRs. Registrada como pauta DEC-010/DEC-016 ([RESOLVIDO-PROPOSTA], 2026-11-16). ADRs A–G (renumerados ADR-001…ADR-008) criados com status `proposed`.
- **Decisão (Classe C, decided_by Lucinei, 2026-11-17):** **APROVADO E MATERIALIZADO.** Promover ADR-001…ADR-008 de `proposed` para `accepted` (status no front matter e no corpo). Convenção `docs/adr/core/ADR-<NNN>-<slug-kebab>.md` confirmada (sem número reatribuído). ADR-008 (paradigma "Autonomia com Previsibilidade" + fail-closed) incluído.
- **Referência:** DEC-010, DEC-016 (pautas registradas em 2026-11-16).
- **Artefatos:** `docs/30-arquitetura-tech-lead-baseline-v0.md`, `docs/adr/core/ADR-001…ADR-008`.
- **Status final:** **vigente** (decisão humana Classe C, 2026-11-17).

---

## ARQUIVO: DEC-021-d-v0-05-contrato-v1-0-0-adotado.md

---
title: "DEC-021 — D-V0-05 — Contrato canônico v1.0.0 adotado"
date: "2026-11-17"
project: "sdlc-agentico"
status: "vigente"
source: "docs/DECISIONS.md (extração DEC-031)"
---

## DEC-021 — D-V0-05: Adoção formal do contrato canônico v1.0.0 (Classe C, 2026-11-17)

- **Contexto:** D-V0-05 (painel `docs/00` §5) exige consolidação do contrato canônico v1.0.0 (resumo + envelope + estados + correlação + `schema_version`) e taxonomia operacional (`completed`/tracking). Proposta em `docs/48-contrato-canonico-v1-0-0-proposta-v0.md` (status `condicional`); validador `docs/schemas/contract-v1.0.0.schema.json` (Fase 0). Registrada como pauta DEC-011 ([RESOLVIDO-PROPOSTA], 2026-11-16).
- **Decisão (Classe C, decided_by Lucinei, 2026-11-17):** **APROVADO E MATERIALIZADO.** Adotar o contrato `docs/48` como v1.0.0 (de `v1.0.0-PROPOSTA`), com migração aditiva de `0.1.0-draft → 1.0.0` (sem remoção/re-tipagem). Validador `docs/schemas/contract-v1.0.0.schema.json` permanece referência. `completed ≠ approved` preservado; `approved` exclusivo do PO.
- **Referência:** DEC-011 (pauta registrada em 2026-11-16).
- **Artefato:** `docs/48-contrato-canonico-v1-0-0-proposta-v0.md` (adotado como v1.0.0).
- **Nota:** a adoção formal não promove artefatos de valor a `approved`; `approved` permanece exclusivo do PO com evidência.
- **Status final:** **vigente** (decisão humana Classe C, 2026-11-17).

---

## ARQUIVO: DEC-022-d-v0-06-gates-politica-unificada.md

---
title: "DEC-022 — D-V0-06 — Política unificada de gates/thresholds"
date: "2026-11-17"
project: "sdlc-agentico"
status: "vigente"
source: "docs/DECISIONS.md (extração DEC-031)"
---

## DEC-022 — D-V0-06: Política unificada de gates/evidência/thresholds (Classe C, 2026-11-17)

- **Contexto:** D-V0-06 (painel `docs/00` §5) exige política unificada de gates/evidência e thresholds (ex.: cobertura) lidos do projeto-alvo quando aplicável. Proposta em `docs/30` (gates G0–G3) e `docs/42` (mapeamento gates↔Makefile, exit_code 6 fail-closed). Registrada como pauta DEC-012 ([RESOLVIDO-PROPOSTA], 2026-11-16). DEC-018 (2026-11-17) fixou thresholds absolutos (cobertura ≥50%, 0 erros críticos) para o MVP.
- **Decisão (Classe C, decided_by Lucinei, 2026-11-17):** **APROVADO E MATERIALIZADO.** Adotar a política unificada de gates/evidência/thresholds: "no new errors" sobre baseline declarada; G0–G3; exit_code 6 fail-closed; thresholds absolutos para o MVP (cobertura ≥50%, 0 erros críticos — hardcoded em `pyproject.toml`/`Makefile`); thresholds parametrizados (lidos do projeto-alvo) para projetos-alvo futuros. Artefatos: `pyproject.toml`, `Makefile`, `docs/42`.
- **Referência:** DEC-012 (pauta registrada em 2026-11-16); DEC-018 (thresholds absolutos, 2026-11-17).
- **Artefatos:** `pyproject.toml`, `Makefile`, `docs/42-mapeamento-gates-makefile-v0.md`.
- **Status final:** **vigente** (decisão humana Classe C, 2026-11-17).

---

## ARQUIVO: DEC-023-politica-segredos-os-environ.md

---
title: "DEC-023 — Política de segredos: os.environ, nunca hardcode"
date: "2026-11-17"
project: "sdlc-agentico"
status: "vigente"
source: "docs/DECISIONS.md (extração DEC-031)"
---

## DEC-023 — DEC-007: Política de segredos (Classe C, 2026-11-17)

- **Contexto:** DEC-007 permaneceu `[LACUNA]` aberta (registrado em 2026-11-16) com gatilho de reavaliação após D-V0-01. Com a stack definida (DEC-018, 2026-11-17 — Python 3.12 + pytest + ruff + mypy), a política de segredos pode ser formalizada. Referência de implementação: `src/secrets.py` (code-implementer).
- **Decisão (Classe C, decided_by Lucinei, 2026-11-17):** **APROVADO E MATERIALIZADO.** Política de segredos:
  1. **Injeção via variáveis de ambiente** (`os.environ`); nunca hardcode em código, configuração ou artefatos.
  2. **Mascaramento em logs** (ex.: `"sk-...****"`); segredos nunca aparecem em claro em logs, SoT, evidências ou artefatos.
  3. **Proibição de segredos** em SoT, logs, artefatos, commits e documentação.
  4. Implementação de referência: `src/secrets.py` (code-implementer).
- **Referência:** DEC-007 (registro 2026-11-16, `[LACUNA]` aberta); DEC-018 (stack definida, 2026-11-17).
- **Artefatos:** `src/secrets.py` (implementado pelo code-implementer).
- **Status final:** **vigente** (decisão humana Classe C, 2026-11-17).

---

## ARQUIVO: DEC-024-baseline-v0-publicada-f-unico-2.md

---
title: "DEC-024 — Baseline v0 consolidada; F-ÚNICO-2 iniciada"
date: "2026-11-17"
project: "sdlc-agentico"
status: "vigente"
source: "docs/DECISIONS.md (extração DEC-031)"
---

## DEC-024 — Consolidação da baseline v0 e início da F-ÚNICO-2 (Classe C, 2026-11-17)

- **Contexto:** F-ÚNICO-1 (MVP Controlado) concluída tecnicamente (implementação: persistência SQLite, validador de contrato, segredos, máquina de estados, 65 testes, 74,84% cobertura). Todos os 6 critérios de §8.3 do painel atendidos (6/6 PASS). D-V0-01 resolvido (DEC-018); D-V0-03/04/05/06 aprovados e materializados (DEC-019…DEC-022); DEC-007 fechado (DEC-023); D-V0-02 parcial (capacidade/tracking).
- **Decisão (Classe C, decided_by Lucinei, 2026-11-17):** **CONSOLIDAR BASELINE v0 PUBLICADA e INICIAR F-ÚNICO-2 (Evolução).** Atualizar painel `docs/00` (§1 semáforo, §5, §8 machine-readable, §8.3 critérios 6/6 PASS), `docs/README.md` (DEC-001…DEC-024; observações de governança), `docs/20`, `docs/30`, `docs/45`, `docs/47`, `docs/48` (remoção de lacunas resolvidas; F-ÚNICO-1 concluída; F-ÚNICO-2 iniciada). `no_go_flags: []`. `proxima_acao_recomendada`: "Baseline v0 publicada; iniciar F-ÚNICO-2 (evolução)".
- **Referência:** DEC-018 (D-V0-01), DEC-019 (D-V0-03), DEC-020 (D-V0-04), DEC-021 (D-V0-05), DEC-022 (D-V0-06), DEC-023 (DEC-007).
- **Artefatos:** `docs/00-painel-gerencial-consolidado.md`, `docs/README.md`, `docs/20-*`, `docs/30-*`, `docs/45-*`, `docs/47-*`, `docs/48-*`, `docs/DECISIONS.md`.
- **Nota:** `approved` de valor permanece exclusivo do PO; F-ÚNICO-2 (Evolução) inicia como trilha documental/técnica com change control. D-V0-02 permanece parcial (capacidade/tracking) — não bloqueante para F-ÚNICO-2.
- **Status final:** **vigente** (decisão humana Classe C, 2026-11-17).

---

## ARQUIVO: DEC-025-reconciliacao-41-45-contrato-v1-0-0.md

---
title: "DEC-025 — Reconciliação de docs/41 e docs/45 para contrato v1.0.0"
date: "2026-11-17"
project: "sdlc-agentico"
status: "concluído (Classe B, 2026-11-17)"
source: "docs/DECISIONS.md (extração DEC-031)"
---

## DEC-025 — Reconciliação de docs/41 e docs/45 para contrato v1.0.0 (Classe B, 2026-11-17)

- **Contexto:** F-ÚNICO-2 (Evolução) iniciada (DEC-024). Os canônicos de design `docs/41` e `docs/45` permaneciam em `0.1.0-draft` (DIV-2) e precisavam ser reconciliados para o contrato v1.0.0 adotado (DEC-021), com campos do envelope canônico, mapeamento de estados (ADR-005), exit codes com ação automática (docs/42) e gates G2/G3 com thresholds do `pyproject.toml`. Ação de classe B (reversível, documental), sem promoção a `approved`/`completed` de artefatos de valor.
- **Decisão (Classe B, tech-lead, 2026-11-17):** **RECONCILIADO.** Alterações aplicadas:
  1. `docs/41-agentstate-esquema-v0.md`: migração aditiva `0.1.0-draft → 1.0.0` confirmada; campos do contrato adicionados ao bloco JSON_STRICT (`schema_name`, `schema_version`, `envelope_id`, `idempotency_key`, `correlation_id`); seção §4.1 "Mapeamento de estados (execução → operação → valor) — ADR-005" adicionada (camadas, transições com guardas, invariantes; critério operacional de `completed` permanece `[LACUNA]`). Campos existentes preservados (`global_context`, `ads`, `tasks`, `errors`, `approvals`, `integration_test_output`, `pr_ready`).
  2. `docs/45-grafo-langgraph-classe-c-v0.md`: migração aditiva confirmada; seção §2.1 "Exit codes → ação automática" (fonte docs/42 §2) adicionada; seção §2.2 "Gates G2/G3 com thresholds do pyproject.toml" adicionada (G0–G3, thresholds absolutos cobertura ≥50%, 0 erros críticos, fail-closed exit_code 6); nota LangGraph (CR-009-C) mantida condicional com stack mínima definida (DEC-018) e máquina de estados Python pura (src/) como baseline.
  3. `docs/00-painel-gerencial-consolidado.md`: §1 semáforo atualizado para F-ÚNICO-2; §8 `aggregation_status` → "F-ÚNICO-2 em andamento"; `proxima_acao_recomendada` → "Reconciliar docs/41/45, obter aceite PO, resolver D-V0-02"; `last_reviewed` 2026-11-17.
  4. `docs/README.md`: data da última atualização 2026-11-17 (verificado; consistência mantida).
- **Referência:** DEC-021 (D-V0-05, contrato v1.0.0 adotado), DEC-020 (ADR-005 accepted), DEC-022 (D-V0-06, gates/thresholds), DEC-018 (D-V0-01, stack mínima), DEC-024 (baseline v0 publicada, F-ÚNICO-2 iniciada).
- **Artefatos:** `docs/41-agentstate-esquema-v0.md`, `docs/45-grafo-langgraph-classe-c-v0.md`, `docs/00-painel-gerencial-consolidado.md`, `docs/README.md`, `docs/DECISIONS.md`.
- **Nota:** migração aditiva — sem remoção/re-tipagem de campos; consumidores de `0.1.0-draft` permanecem compatíveis por leitura tolerante. `machine_readable.schema_version` do painel (`"1.0"`) permanece distinto do `schema_version` de contrato (`"1.0.0"`) (decisão de D-V0-05). Nenhum campo `approved` escrevível por agente; `approved` permanece exclusivo do PO.
- **Status final:** **concluído** (Classe B, 2026-11-17 — registro documental reversível; nenhuma promoção a `approved`/`completed` de artefatos de valor).

---

## ARQUIVO: DEC-026-aceite-po-incrementos-mvp.md

---
title: "DEC-026 — Aceite de valor PO — incrementos MVP (E1–E3)"
date: "2026-11-17"
project: "sdlc-agentico"
status: "Materializado (Classe C, 2026-11-17)"
source: "docs/DECISIONS.md (extração DEC-031)"
---

## DEC-026 — Aceite de valor do PO para incrementos MVP (Classe C, 2026-11-17)

- **Contexto:** F-ÚNICO-2 (Evolução) exige formalização do aceite de valor do PO para os incrementos MVP (E1–E3), com critérios de aceite (AC Given/When/Then) completos e handoff PR→aceite PO documentado. A revisão PO dos designs t1–t5 (`ses_e1b33e791ffeK0gwIR9QY7Y7z5`) apontou como lacunas: handoff PR→aceite PO inexistente, AC Given/When/Then ausentes nos designs e KPIs não instrumentáveis. DEC-024 consolidou a baseline v0 e iniciou F-ÚNICO-2; D-V0-03 aprovado e materializado (DEC-019) mantém `approved` de valor pendente de aceite explícito do PO (execução ≠ valor).
- **Decisão (Classe C, decided_by Lucinei, 2026-11-17):** **MATERIALIZAR o aceite de valor do PO para incrementos MVP** como trilha documental e de governança, sem declarar `approved` de nenhum incremento:
  1. **AC Given/When/Then completos para E1–E3** registrados em `docs/11-visao-mvp-v0.md` §"Aceite de Valor (PO)" (fonte canônica do aceite de valor) e referenciados em `docs/10-produto-po-visao-mvp-baseline-v0.md` §4/§0.1.
  2. **Handoff PR→aceite PO** documentado (PR criado → evidência anexada → PO revisa → decisão `approved`/`rejected` → feedback estruturado), com SLA sob demanda sem SLA formal (DEC-006(v)).
  3. **KPIs (KPI-1 a KPI-6) calibrados para F-ÚNICO-2** em `docs/10` e `docs/11` (KPI-4/KPI-5 passam de `[LACUNA]` para metas propostas a calibrar).
  4. **`approved` é exclusivo do PO com evidência** — nenhum agente (orquestrador, PO-as-proposta, PM, TL, subagentes) pode inferir ou declarar `approved`; a transição `pending → approved` exige `evidence` verificável e `human_interaction_ref` quando a decisão for tomada por interação humana (Classe C). `rejected → pending` somente com nova evidência.
  5. **Decision/Acceptance v0** preservado: `pending | approved | rejected`; `approved` terminal (exige `evidence` + `decided_by=PO` + `decided_at`); `rejected` exige `rationale` + `decided_by=PO` + `decided_at`.
- **Nota:** `approved` de valor permanece pendente de aceite formal de execução — a materialização documental (AC + handoff + KPIs) não equivale a `approved` de nenhum incremento. A transição `pending → approved` exige evidência verificável e `human_interaction_ref` (Classe C).
- **Evidência:** AC Given/When/Then definidos (docs/11 §"Aceite de Valor (PO)" — E1 H1.1–H1.3, E2 H2.1–H2.2, E3 H3.1–H3.3); handoff PR→aceite PO documentado (docs/11 §C); KPIs calibrados (docs/10 §4, docs/11 §KPIs); revisão PO dos designs t1–t5 (`ses_e1b33e791ffeK0gwIR9QY7Y7z5`); DEC-019 (D-V0-03 materializado); DEC-024 (baseline v0 publicada, F-ÚNICO-2 iniciada).
- **Lacuna:** aceite formal pendente de execução (pending → approved) — nenhum incremento MVP (E1–E3) foi declarado `approved`; a transição exige evidência verificável e `human_interaction_ref` (Classe C), a ser registrada em `docs/DECISIONS.md` como DEC-* quando ocorrer. Identificadores correlacionáveis/storage de trilha (E4) e critério operacional de `completed` no tracking alvo permanecem `[LACUNA]`.
- **Referência:** DEC-019 (D-V0-03), DEC-024 (baseline v0/F-ÚNICO-2), DEC-006 (iv)-(vi) (mantenedor único, cadência sob demanda, tracking = docs/), docs/10, docs/11, docs/48 (semântica de estados).
- **Status final:** **Materializado (Classe C, 2026-11-17)** — trilha documental/governança do aceite de valor do PO; nenhum incremento declarado `approved`; `approved` permanece exclusivo do PO com evidência.

---

## ARQUIVO: DEC-027-d-v0-02-capacidade-tracking.md

---
title: "DEC-027 — D-V0-02 — Capacidade real e tracking (F-ÚNICO-2)"
date: "2026-11-17"
project: "sdlc-agentico"
status: "registrado (Classe B, 2026-11-17) — D-V0-02 resolvido para a escala atual"
source: "docs/DECISIONS.md (extração DEC-031)"
---

## DEC-027 — D-V0-02: Capacidade real e ferramenta de tracking (F-ÚNICO-2, 2026-11-17)

**Nota de numeração:** a pauta original previa "DEC-025"; DEC-025 (reconciliação docs/41/45, Classe B) e DEC-026 (aceite de valor PO, Classe C) já existiam. Este registro assume o número livre seguinte, **DEC-027** — consistente com `docs/20-*` §0.1, que já referencia DEC-027 para a resolução de D-V0-02.

- **Contexto:** D-V0-02 (stakeholders/capacidade/capacidade/cadência/tracking) permaneceu **parcialmente resolvido** desde DEC-006(iv)-(vi) (2026-11-16; Mantenedor único; cadência sob demanda sem SLA; tracking = `docs/`). Em 2026-11-17, na fase F-ÚNICO-2 (Evolução), a sessão delegante demandou o fechamento de D-V0-02: capacidade real estimada para o projeto e recomendação de ferramenta de tracking para suporte à escala. Referências: DEC-006 (kickoff), DEC-014 ([PREMISSA-P7]/PR-02 — 40h/sem, full-time MVP de 1 semana, grill 2026-11-16), DEC-024 (baseline v0 publicada; F-ÚNICO-2 iniciada), `docs/20` §0.1, `docs/21`, `docs/40`, `docs/47` §(vi).
- **Decisão (Classe B — registro + recomendação; decided_by NÃO humano; nenhuma decisão Classe C tomada por este registro):**
  1. **Capacidade real (estimada, F-ÚNICO-2):** **Mantenedor único (Lucinei), ~4–8 horas/semana para o projeto** (projeto paralelo à atividade principal; não 40h/sem). **Cadência mantida:** sob demanda, sem SLA formal (DEC-006(v)); revisão RACI/checkpoints semanal (DEC-014 [PREMISSA-P8]) mantida. **Buffer PERT+30% mantido:** `E = ((O + 4×M + P)/6) × 1.3`; **não prometer prazo sem buffer** (Regra 4). **Orçamento monetário:** zero (DEC-014 [PREMISSA-P7]).
  2. **`[PREMISSA]` de divergência (registrar, não resolver silenciosamente):** a estimativa ~4–8h/sem **diverge** de DEC-014 [PREMISSA-P7]/PR-02 e de `docs/20` §0.1 (P9: 40h/sem, 8h/dia × 5d — premissa do MVP de 1 semana full-time). P7/P9 permanecem no histórico como registro do contexto de 2026-11-16; para F-ÚNICO-2, a referência vigente passa a ser **[PREMISSA-P10]** (este DEC): capacidade estimada ~4–8h/semana, sem SLA, buffer 30%, revisão RACI semanal. Estimativa **não confirmada com o Mantenedor** nesta data — tratar como `[PREMISSA]` até confirmação explícita.
  3. **Implicação de cronograma:** itens F2.x com esforço equivalente ~3,9d (F2.1+F2.2, `docs/20` §0.1.3) não cabem mais em 1 semana (~4–8h/sem ≈ 0,5–1d útil/semana); ao ritmo atual, ~4–8 semanas de calendário. Replanejamento rolling-wave; re-baseline sob demanda; **nenhum prazo prometido sem buffer e sem confirmação de capacidade**.
  4. **Tracking — análise das opções:**
     | Opção | Descrição | Avaliação |
     |---|---|---|
     | A | `docs/` como trilha (atual, DEC-006(vi)) | Suficiente para mantenedor único hoje; disciplina documental exigida; sem notificações; sem visão kanban; sem IDs correlacionáveis nativos |
     | B | **GitHub Issues** (gratuito, integrado ao repositório) | **Recomendado para escala**: notificações, templates, IDs correlacionáveis (`#n`), busca, referência cruzada PR↔issue↔decisão; custo operacional baixo |
     | C | **GitHub Projects** (kanban) | **Recomendado como complemento a B** para visualização (colunas ready→in_progress→done→accepted); não substitui B |
     | D | Manter `docs/` (sem ferramenta externa) | Mais simples; sem notificações; aceito como status quo por DEC-006(vi) |
  5. **Recomendação (Classe B; NÃO adotada por este registro):** adotar **Opção B (GitHub Issues), complementada pela Opção C (GitHub Projects)**, quando iniciar escala (ex.: ≥ 2 contribuidores, ou necessidade de notificações/rastreio de issues fora dos canônicos, ou volume de itens > capacidade de curadoria manual em `docs/`). **Até decisão Classe C do Mantenedor, a trilha vigente permanece `docs/` (DEC-006(vi))** — nenhuma issue externa é criada; CR-010-C permanece dormente.
  6. **Pré-condições para adoção de B/C (não executadas):** decisão Classe C do Mantenedor (CR-010-C); **remote configurado** (repo hoje **sem remote** — DEC-006(iii), `docs/40` linha 14); custos nulos (plano gratuito); migração aditiva (docs/ continua como SoT documental; issues = trilha operacional); atualizar `docs/40` (linha 14), `docs/20` §0.1.2, `docs/00` §5 e README no change set da adoção.
  7. **R10 (bus factor 1) permanece aberto** — mantenedor único; mitigação vigente: decisões no log, artefatos autossuficientes, tracking em `docs/` (ou Issues, se adotada).
- **Alternativas consideradas:**
  - (a) Adotar GitHub Issues imediatamente (Opção B) — **rejeitada por este registro**: DEC-006(vi) é decisão Classe C vigente (tracking = `docs/`); substituí-la exige decisão Classe C do Mantenedor; mudança não autorizada seria violação de change control (`docs/20` §5).
  - (b) Manter `docs/` para sempre (Opção D) — **rejeitada como recomendação de escala**: sem notificações/visão; aceitável como status quo até a escala exigir.
  - (c) GitHub Projects isolado (Opção C) sem Issues — rejeitada: Projects referencia issues; sem B, o kanban fica vazio de conteúdo rastreável.
  - (d) Jira/Linear/similar — rejeitada: custo/complexidade injustificados para mantenedor único; viola "mínimo necessário".
  - (e) Registrar capacidade 40h/sem (manter P7) — rejeitada: incompatível com a estimativa ~4–8h/sem fornecida para F-ÚNICO-2; manter P7 silenciosamente seria inventar/retificar dado sem registro.
- **Consequências:**
  - D-V0-02 passa de "parcialmente resolvido" para **resolvido para a escala atual** (Mantenedor único, ~4–8h/sem, docs/ tracking), com **pendência Classe C** apenas para a adoção de ferramenta externa em escala (CR-010-C).
  - `docs/20` §0.1, `docs/21`, `docs/40`, `docs/47`, `docs/00` atualizados para refletir DEC-027 (mesmo change set).
  - P7/P9 marcadas como divergentes/supersedidas para o contexto de F-ÚNICO-2; histórico preservado; [PREMISSA-P10] registrada; confirmação do Mantenedor pendente.
  - Nenhuma promoção a `approved`/`completed`; nenhuma mudança de DEC-006(vi); nenhum remote criado; nenhuma issue criada.
- **Evidência:** ata `docs/46`; DEC-006 (kickoff), DEC-014 ([PREMISSA-P7]/PR-02, [PREMISSA-P8]), DEC-018, DEC-024, DEC-025, DEC-026; `docs/00` §5 (D-V0-02); `docs/20` §0.1 (P9/F2.1–F2.5); `docs/21` (capacidade/P7); `docs/40` (lacuna tracking; linha 14); `docs/47` §3/§Premissas (D-V0-02); demanda da sessão delegante (2026-11-17).
- **Status final:** **registrado — D-V0-02 resolvido para a escala atual (Classe B, 2026-11-17)**; recomendação de tracking para escala (Opções B/C) **pendente de decisão Classe C do Mantenedor** (CR-010-C); [PREMISSA-P10] pendente de confirmação explícita do Mantenedor.

---

## ARQUIVO: DEC-028-aceite-po-pacote-evidencia.md

---
title: "DEC-028 — Aceite de valor PO — pacote de evidência E1–E3"
date: "2026-11-17"
project: "sdlc-agentico"
status: "~~Pending — aguardando aceite explícito do PO~~ → **approved via DEC-030 (2026-11-18)** (E1–E3; E4 fora de escopo)"
source: "docs/DECISIONS.md (extração DEC-031)"
---

## DEC-028 — Aceite de valor PO — pacote de evidência preparado (Classe B registro; aceite = Classe C; 2026-11-17)

- **Contexto:** DEC-026 (2026-11-17, Classe C) materializou a trilha documental do aceite de valor (AC Given/When/Then E1–E3 + handoff PR→aceite PO + KPIs calibrados), mas nenhum incremento MVP foi submetido formalmente para decisão. F-ÚNICO-2 exige a preparação do **pacote de evidência** de aceite dos incrementos E1–E3 (implementação da F-ÚNICO-1: contrato v1.0.0 + validador; máquina de estados; persistência SQLite). Nota de numeração: a numeração solicitada para esta entrada era "DEC-026"; `DEC-026` já estava ocupado (materialização da trilha, acima) e `DEC-027` foi ocupado por `gerente-projeto` no mesmo dia (D-V0-02 — capacidade/tracking). Esta entrada assume o número livre seguinte, **DEC-028**, sem reescrever DEC-026 nem DEC-027 (regra: entradas nunca são reescritas).
- **Decisão (Classe B — registro; a decisão de aceite permanece Classe C, exclusiva do PO):** declarar os incrementos **E1–E3 prontos para aceite de valor**, com pacote de evidência verificável anexado em `docs/10-produto-po-visao-mvp-baseline-v0.md` §0.2 e referenciado em `docs/11-visao-mvp-v0.md` §"Incrementos MVP implementados (E1–E3)":
  1. **E1** — Contrato canônico v1.0.0 + validador JSON Schema (`src/contract_validator.py`, `src/exit_codes.py`, `docs/schemas/contract-v1.0.0.schema.json`); testes `tests/test_contract_validator.py`, `tests/test_validate_contract.py`; commits `e54c083`, `c6b2567`, `f6d74f6`.
  2. **E2** — Máquina de estados (done ⇏ completed ⇏ approved) + transições validadas (`src/state.py`); testes `tests/test_state_transitions.py`; commit `f6d74f6`; ADR-005 `accepted` (DEC-020).
  3. **E3** — Persistência SQLite (SoT + Event Log append-only) (`src/persistence.py`); testes `tests/test_persistence.py`; commit `f6d74f6`; DEC-024.
- **Evidência verificável (medida em 2026-11-17, sessão de preparação do pacote):**
  - `python -m pytest --cov=src` → **65 passed**; cobertura total **75,00%** (threshold ≥ 50% — `pyproject.toml`, DEC-018/DEC-022).
  - `make audit` → **verde** (ruff `check .` + mypy `src` + pytest; `make build` placeholder documental; exit fail-closed preservado).
  - Drift registrado: DEC-024 e o painel `docs/00` citam "74,84% cobertura" (medição anterior); a medição atual é **75,00%** — painel atualizado nesta mesma trilha.
- **Decision/Acceptance v0 (embutido em `docs/10` §0.2):** `decision_id` `01M7P3NFTDNKR760KBBBHE8PSV`; `decision_type` `aceite`; `criterio` `Given/When/Then`; `status` **`pending`**; `decided_by` = PO (exclusivo) — decisão explícita pendente; `human_interaction_ref` **obrigatório** e a preencher no ato da decisão; `decided_at`/`rationale` nulos até decisão.
- **Nota (regra de valor):** execução ≠ valor. `done` (E1–E3) ≠ `completed` ≠ `approved`. Este registro **não** declara `approved` de nenhum incremento; `approved` é exclusivo do PO com `evidence` + `decided_by=PO` + `decided_at` (+ `human_interaction_ref` quando a decisão for tomada por interação humana). `rejected → pending` somente com nova evidência.
- **Consequências:** pacote submetido à fila de aceite do PO; nenhuma promoção de status de incremento; critério operacional de `completed` no tracking alvo (`docs/`) e identificadores correlacionáveis/storage de trilha (E4) permanecem `[LACUNA]`.
- **Referência:** DEC-026 (trilha de aceite materializada), DEC-027 (D-V0-02 — registro concorrente do mesmo dia), DEC-019 (D-V0-03), DEC-021 (contrato), DEC-022 (gates), DEC-024 (baseline v0), DEC-018 (stack/thresholds), docs/10 §0.2, docs/11, docs/00.
- **Status final:** **Pending — aguardando aceite explícito do PO** (decisão Classe C; `decided_by`=PO; este registro é Classe B e não decide valor).

---

## ARQUIVO: DEC-029-reestruturacao-sot-governanca.md

---
title: "DEC-029 — Reestruturação SoT + Escalonamento Progressivo de Governança"
date: "2026-11-18"
project: "sdlc-agentico"
status: "vigente (Classe C, 2026-11-18)"
source: "docs/DECISIONS.md (extração DEC-031)"
---

## DEC-029 — Reestruturação SoT + Escalonamento Progressivo de Governança (2026-11-18)

- **Contexto:** análise do áudio "Governança excessiva no desenvolvimento agêntico" (2026-11-18), trazida pelo Mantenedor. Diagnóstico: governança excessiva para um projeto de mantenedor único — duplicação de canônicos (`docs/10` × `docs/11`), telemetria volátil (capacidade/alocação) espalhada por múltiplos canônicos (`docs/20`, `docs/21`, `docs/47`), e change control formal aplicado com a mesma cerimônia a mudanças de qualquer peso. Referências: `docs/00` §0–§8, `docs/10-produto-visao-v0.md`, `docs/20` §0.1, `docs/21`, `docs/47`.
- **Decisão (Classe C, decided_by Lucinei, 2026-11-18):**
  1. **Fusão docs/10+docs/11 → `docs/10-produto-visao-v0.md`:** consolidação da trilha PO em canônico único. Visão, problema, personas e proposta de valor (fonte: docs/11) prevalecem em conflitos sobre MVP (docs/10); escopo MVP (MoSCoW+WSJF), backlog E1–E4 com AC Given/When/Then e DoR, semântica canônica de estados (execução≠operação≠valor), KPIs, mecanismo de feedback/aceite, Decision/Acceptance v0 (`pending`) e pacote de evidência de aceite de E1–E3 (§0.2, DEC-028) preservados. `docs/10-produto-po-visao-mvp-baseline-v0.md` e `docs/11-visao-mvp-v0.md` removidos (`git rm`) no mesmo change set. Referências cruzadas atualizadas nos canônicos vivos; entradas históricas do log (DEC-001…DEC-028) não reescritas — caminhos antigos nelas citados permanecem como registro histórico.
  2. **Telemetria volátil centralizada:** capacidade, alocação, cadência efetiva e afins passam a ter fonte única em `docs/00-painel-gerencial-consolidado.md` §0 "Status dinâmico". `docs/20`, `docs/21` e `docs/47` não carregam mais valores voláteis de capacidade — apontam para `docs/00` §0. [PREMISSA-P7] (40h/sem, DEC-014) marcada como **depreciada/histórica** em todos os canônicos; [PREMISSA-P10] (DEC-027) permanece a referência volátil vigente, **não confirmada com o Mantenedor**.
  3. **Governança escalonada:** para mantenedor único, change control formal **simplificado** — decisões Classe C continuam humanas, explícitas e registradas neste log; mudanças documentais Classe B fluem sem cerimônia adicional de aprovação; nenhuma Classe C é inferida de execução (`done/blocked/partial` ≠ `completed` ≠ `approved`). Escalonamento progressivo: ao crescerema equipe/colaboradores, o formalismo aumenta proporcionalmente.
  4. **Fachada human-friendly:** `docs/ONBOARDING.md` (criado pelo `gerente-produto`, 2026-11-18) registrado como documento de entrada **não canônico** no índice `docs/README.md`; não substitui canônicos nem promove status.
  5. **Não removidos:** `docs/30-arquitetura-tech-lead-baseline-v0.md` (arquitetura) e `docs/48-contrato-canonico-v1-0-0-proposta-v0.md` (contrato v1.0.0) — preservados por decisão explícita.
- **Alternativas consideradas:**
  - (a) Manter docs/10 e docs/11 como canônicos separados — **rejeitada**: duplicação/ambiguidade de SoT sem ganho; divergência de conteúdo entre eles.
  - (b) Remover `docs/30`/`docs/48` no mesmo movimento — **rejeitada**: decisão explícita do Mantenedor de preservá-los; fora do escopo desta reestruturação.
  - (c) Mover telemetria volátil para `docs/20` ou novo arquivo de status — **rejeitada**: `docs/00` é o painel de agregação já lido primeiro; nova fonte criaria segunda SoT.
  - (d) Reduzir governança Classe C — **rejeitada**: Classe C (aceite de valor, promoção de baseline, decisões irreversíveis) permanece humana e exclusiva; o escalonamento afeta apenas o custo cerimonial de mudanças Classe B/documentais.
- **Consequências:**
  - SoT documental reduzida: 14 canônicos numerados + `DECISIONS.md` + `README.md` + `ONBOARDING.md` (não canônico).
  - `docs/00` §0 passa a ser a única fonte de telemetria volátil; demais canônicos referenciam-na.
  - P7 depreciada; P10 mantida pendente de confirmação do Mantenedor.
  - Aceite de valor E1–E3 (DEC-028) permanece **`pending`**, exclusivo do PO — esta reestruturação não decide valor.
  - Nenhuma promoção a `approved`/`completed`; nenhum `docs/evidence/` criado (DEC-005); IDs DEC-001…DEC-028 inalterados (G2).
- **Evidência:** decisão do Mantenedor em 2026-11-18 (Classe C); análise do áudio "Governança excessiva no desenvolvimento agêntico" (2026-11-18); fusão materializada em `docs/10-produto-visao-v0.md` (mesmo change set); `docs/00` §0 e §8.7; `docs/README.md`; `docs/20` §0.1.1, `docs/21`, `docs/47` reconciliados neste change set.
- **Status final:** **vigente (Classe C, 2026-11-18)** — reestruturação documental/SoT e escalonamento de governança; aceite de valor E1–E3 segue `pending` do PO. [Nota posterior: o `pending` de aceite E1–E3 foi decidido e aprovado em **DEC-030** (2026-11-18, Classe C) — E1–E3 `approved`; E4 fora de escopo. Corpo desta entrada preservado como registro histórico.]

---

## ARQUIVO: DEC-030-aceite-valor-e1-e3-aprovado.md

---
title: "DEC-030 — Aceite de valor E1–E3: APROVADO (Classe C)"
date: "2026-11-18"
project: "sdlc-agentico"
status: "vigente (Classe C, 2026-11-18) — aceite de valor E1–E3; E4 fora de escopo"
source: "docs/DECISIONS.md (extração DEC-031)"
---

## DEC-030 — Aceite de valor E1–E3: APROVADO (Classe C, 2026-11-18)

- **Contexto:** DEC-028 (2026-11-17, Classe B) preparou o pacote de evidência de aceite dos incrementos MVP E1–E3 (E1 — contrato canônico v1.0.0 + validador JSON Schema; E2 — máquina de estados `done ⇏ completed ⇏ approved`; E3 — persistência SQLite SoT + Event Log append-only), com `Decision/Acceptance v0` em `docs/10-produto-visao-v0.md` §0.2 (`decision_id` `01M7P3NFTDNKR760KBBBHE8PSV`) em status `pending`, aguardando decisão explícita do PO. Medição do pacote (2026-11-17): **65 testes verdes**, cobertura total **75,00%** (≥ 50% exigido — `pyproject.toml`, DEC-018/DEC-022), `make audit` verde (ruff + mypy + pytest). DEC-029 (2026-11-18) reorganizou o SoT, sem decidir valor. Em **2026-11-18**, numa sessão interativa no OpenCode CLI, o Mantenedor **Lucinei** (PO — único aceitador no MVP) decidiu explicitamente, via pergunta interativa (`question`), resposta **"Aprovar E1–E3 (Classe C)"**: **APROVAR (aceite de valor, Classe C) os incrementos MVP E1, E2 e E3**.
- **Decisão (Classe C, decided_by Lucinei (Mantenedor, PO), 2026-11-18):** **ACEITE DE VALOR APROVADO para E1–E3.** `decision_id` `01M7P3NFTDNKR760KBBBHE8PSV` reutilizado; `decision_type` `aceite`; `criterio` `Given/When/Then`; `status` `pending → approved`; `decided_by` = Lucinei (Mantenedor/PO); `decided_at` = 2026-11-18; `human_interaction_ref` = **"sessão OpenCode 2026-11-18 — decisão explícita do Mantenedor via pergunta interativa (resposta: 'Aprovar E1–E3 (Classe C)')"**; `rationale` = "Aceite de valor explícito do PO em sessão interativa de 2026-11-18; evidências do pacote (65 testes verdes, cobertura 75,00%, make audit verde, commits e54c083/c6b2567/71fc6f6/f6d74f6; DEC-021/DEC-022/DEC-024/DEC-026/DEC-028) revistas e aceitas." Efeitos: `docs/10-produto-visao-v0.md` §0.2 Decision/Acceptance → `approved`; painel `docs/00` (§0 nota, §1 semáforo, adendo §8.8), índice `docs/README.md`, `docs/schemas/painel-status.json` e `AGENTS.md` propagados neste mesmo change set.
- **Limites explícitos (NÃO aprovado por este ato):**
  1. **E4 (H4.1, Should — rastreabilidade ponta a ponta / IDs correlacionáveis)** permanece **fora do escopo e NÃO aprovado**; requer pacote de evidência próprio e decisão Classe C futura do PO.
  2. **KPIs (KPI-1…KPI-6) permanecem não instrumentáveis** — lacuna mantida; nenhuma meta de KPI é promovida a `approved`; KPI-4/KPI-5 seguem metas propostas a calibrar.
  3. **Visão, MVP (como um todo), baseline/canônicos e demais artefatos NÃO são promovidos** por este ato; `approved` aplica-se **SOMENTE a E1–E3** como entrega de valor do MVP.
  4. **Semântica done≠completed≠approved preservada** fora deste aceite; nenhuma transição automática; `completed` operacional segue `[LACUNA]`.
  5. **F-ÚNICO-2 (Evolução) segue em andamento**; este ato não conclui F-ÚNICO-2 nem publica/promove baseline além do aceite.
  6. **Nada foi commitado ao git** por este registro; nenhuma classe/artefato alheio a E1–E3 é afetado.
- **Alternativas consideradas:** (a) Manter `pending` — rejeitada pelo Mantenedor na sessão interativa (decisão explícita registrada); (b) Aprovar também E4 — rejeitada: E4 não tem pacote de evidência nem foi submetido; aprová-lo seria inferência indevida; (c) Promover visão/MVP/KPIs junto — rejeitada: aceite é por incremento, com evidência; visão/MVP-como-um-todo e KPIs não instrumentáveis permanecem como estão.
- **Consequências:** E1–E3 passam a `approved` (valor) no Decision/Acceptance v0 de `docs/10-produto-visao-v0.md` §0.2; `done` (execução) e `completed` (operacional) permanecem distintos de `approved`; `rejected → pending` somente com nova evidência; registro rastreável via `decision_id` `01M7P3NFTDNKR760KBBBHE8PSV` + `human_interaction_ref` (interação humana). Nenhum `docs/evidence/` criado (DEC-005). DEC-028 permanece no histórico como registro do pacote `pending` (não reescrito; status anotado na tabela-resumo como supersedido por DEC-030).
- **Evidência:** decisão explícita do Mantenedor na sessão OpenCode 2026-11-18 (resposta à pergunta interativa: "Aprovar E1–E3 (Classe C)"); `human_interaction_ref` conforme acima; pacote §0.2 de `docs/10-produto-visao-v0.md` (65 testes verdes, cobertura 75,00%, `make audit` verde — medidos 2026-11-17, DEC-028); DEC-021 (contrato v1.0.0), DEC-022 (gates/thresholds), DEC-024 (baseline v0), DEC-026 (AC + handoff), DEC-028 (pacote), DEC-029 (reestruturação SoT, sem decidir valor); commits de implementação `e54c083`, `c6b2567`, `71fc6f6`, `f6d74f6`.
- **Status final:** **vigente (Classe C, 2026-11-18)** — aceite de valor E1–E3 aprovado; E4 e demais artefatos/KPIs/visão-como-um-todo **não aprovados**; F-ÚNICO-2 em andamento.

---

## ARQUIVO: DEC-031-bifurcacao-log-decisoes.md

---
title: "DEC-031 — Bifurcação do log de decisões"
date: "2026-11-18"
project: "sdlc-agentico"
status: "vigente (Classe C, 2026-11-18)"
source: "docs/DECISIONS.md (extração DEC-031)"
---

## DEC-031 — Bifurcação do log de decisões (índice vigente + corpos append-only)

- **Data:** 2026-11-18
- **Classe:** C
- **Decisão:** bifurcar `docs/DECISIONS.md` em índice vigente (`docs/DECISIONS.md`, contendo apenas regra de ouro condensada + tabela-índice + ponteiros) + corpos append-only em `docs/decisions/DEC-NNN-<slug>.md` + quarentena `docs/decisions/arquivo-2026-11-16.md` (seções stale preservadas verbatim).
- **Contexto:** auditoria de complexidade documental (respostas do Mantenedor 2026-11-18; Fases A/B aprovadas e executadas). O log monouso havia crescido a ~704 linhas / ~21–24k tokens, estourando o contexto de 8k.
- **Alternativas rejeitadas:**
  - (a) Manter log monouso (status quo — estoura o contexto de 8k).
  - (b) Apagar seções stale (viola append-only).
  - (c) Promover corpos a status vigente (Classe C requer decisão própria).
- **Consequências:** leitura obrigatória cai de ~21–24k para ~4k tokens; rastreabilidade via `git log --follow` + `docs/decisions/arquivo-2026-11-16.md`; corpos permanecem append-only em `docs/decisions/`; o contrato de leitura do repo é preservado (`docs/DECISIONS.md` continua o arquivo citado por tudo no repo); seções stale congeladas em `docs/decisions/arquivo-2026-11-16.md` (não usar como referência de estado vigente).
- **Decisão tomada em:** sessão OpenCode 2026-11-18 pelo Mantenedor (resposta interativa).
- **Autorização:** execução condicionada a `make audit` = exit 0.

---

## ARQUIVO: DEC-032-kickoff-fase2-evolucao.md

---
title: "DEC-032 — Kickoff formal da Fase 2 (F-ÚNICO-2, Evolução)"
date: "2026-11-18"
project: "sdlc-agentico"
status: "vigente"
classe: "C"
decided_by: "Lucinei (Mantenedor)"
human_interaction_ref: "sessão OpenCode 2026-11-18 (pergunta interativa — 3 respostas: P10 confirmada; fatia Classe B autorizada; DEC-032 de baseline)"
source: "sessão OpenCode 2026-11-18 (pergunta interativa do Mantenedor)"
---

## DEC-032 — Kickoff formal da Fase 2 (F-ÚNICO-2, Evolução)

- **Data:** 2026-11-18
- **Classe:** C
- **Decisão:** kickoff formal da trilha de Evolução (F-ÚNICO-2) registrado como decisão Classe C do Mantenedor.

### a) [PREMISSA-P10] CONFIRMADA

Capacidade do Mantenedor **CONFIRMADA**: ~4–8h/sem (≈ 0,5–1 dia útil/sem), cadência sob demanda, **sem SLA**. DEC-027 e DEC-029 permanecem vigentes.

### b) Escopo autorizado agora (Classe B)

- **Onda 1:** F2.1 (reconciliar backlog E1–E4, tracking `docs/`) + F2.4 (riscos/change control).
- **Onda 2:** F2.2 remanescente (calibrar KPI-4/KPI-5 com dados reais ≥2 iterações ou re-registrar lacuna; corrigir stale de F2.2 em `docs/20`).
- **Fatia técnica Classe B:**
  - F2.0 — corrigir `docs/00` §1 linha 39 (stale × DEC-025).
  - F2.1-téc — `make audit-g2` parametrizado, thresholds lidos do `pyproject.toml`.
  - F2.2-téc — SQLite hardening: WAL/busy_timeout/foreign_keys + `verify_chain()` + testes de corrupção.
  - F2.4-téc — idempotência/dedupe e2e.
  - F2.3-téc — observabilidade mínima: logs JSON + `correlation_id`, sem backend externo.
  - F2.5-téc — mypy incremental endurecido por módulo + limpeza de aliases de `quality_gates.py`; **SEM alterar `fail_under`**.
  - F2.7-téc — ADR draft **NÃO numerado** sobre critério operacional de `completed` + DoD G2→G3 (promoção a `accepted` = Classe C futura).

### c) Gates de saída propostos

- **G-F2-1 (processo):** F2.1 + F2.2 remanescente `done` com evidência.
- **G-F2-2 (qualidade):** `make audit` + `audit-g2` exit 0; cobertura ≥ `fail_under` do `pyproject.toml`; 0 erros críticos.
- **G-F2-3 (valor):** F2.5 Decision/Acceptance do PO por incremento — nunca por inferência.
- **G-F2-4 (fechamento):** painel §0/§1 + `docs/schemas/painel-status.json` + `docs/README.md` consistentes.

Gates têm efeito de governança; **promoção de status do semáforo é decisão humana**.

### d) EXPLICITAMENTE FORA DE ESCOPO (bloqueados até nova decisão Classe C)

- E4/F2.3 (DEC-030);
- G3 verde/operacional e piloto multi-papel como marco;
- LangGraph (CR-009-C, DEC-018);
- CI externo (DEC-018);
- adoção de tracking externo GitHub Issues/Projects (CR-010-C, DEC-027);
- alteração de thresholds (`fail_under=50`, DEC-018/DEC-022);
- promoção de KPIs/metas a `approved`;
- promoção de visão/MVP;
- LICENSE;
- `docs/evidence/` (DEC-005).

### e) Calendário honesto

Sem E4: ~4–8 semanas; com a fatia técnica completa: ~9–18 semanas (≈37 dias-esforço PERT+30%). Nenhuma data prometida; rolling-wave com re-baseline por checkpoint.

### f) Governança escalonada (DEC-029)

Classe B reversível sem cerimônia adicional; Classe C sempre humana e registrada.

- **Decisão tomada em:** sessão OpenCode 2026-11-18 pelo Mantenedor (resposta interativa — 3 respostas: P10 confirmada; fatia Classe B autorizada; DEC-032 de baseline).
- **Autorização:** execução da fatia Classe B autorizada; itens da seção (d) permanecem bloqueados.

---

## ARQUIVO: DEC-033-dedupe-atomico-idempotency-key.md

---
title: "DEC-033 — Dedupe atômico por idempotency_key na persistência (LAC-IDEMP-01; Classe C)"
date: "2026-11-18"
project: "sdlc-agentico"
source: "Mantenedor Lucinei (sessão OpenCode 2026-11-18, pergunta interativa)"
status: "vigente"
classe: "C"
decided_by: "Lucinei (Mantenedor)"
human_interaction_ref: "sessão OpenCode 2026-11-18 (pergunta interativa — LAC-IDEMP-01..05 → Opção A: dedupe atômico via UNIQUE index em idempotency_key)"
---

## DEC-033 — Dedupe atômico por idempotency_key na persistência (LAC-IDEMP-01; Classe C)

- **Data:** 2026-11-18
- **Classe:** C
- **Decisão:** adoção de **dedupe atômico na camada de persistência** para eventos **com** `idempotency_key`. O Mantenedor (Lucinei, PO) decidiu explicitamente em sessão OpenCode 2026-11-18 (pergunta interativa): **LAC-IDEMP-01..05 → Opção A: dedupe atômico (UNIQUE index em `idempotency_key`)**.

### a) Contexto

Fatos técnicos verificados em 2026-11-18 (F2.2/F2.4-téc, DEC-032):

- **LAC-IDEMP-01:** não há dedupe atômico na persistência. `events` é append-only com chain hash, mas `idempotency_key` **não tem** UNIQUE constraint; `insert_event` faz **read-then-insert** (lê o último hash → INSERT) **sem transação/lock**. Consequências verificadas: (i) duas conexões inserindo a mesma chave persistem 2 registros (race determinística — não depende de timing, não existe constraint que a barre); (ii) sob interleaving, dois writers podem encadear sobre o mesmo predecessor, **quebrando `verify_chain()`**.
- **LAC-IDEMP-02:** `tasks` NÃO possui coluna `idempotency_key` — task reentregue não é correlacionável/deduplicável via API. **Fora do escopo desta decisão** (ver seção e).
- **LAC-IDEMP-03:** `list_events(idempotency_key=None)` NÃO filtra por NULL (omite a cláusula); não há como listar apenas eventos sem chave.
- **LAC-IDEMP-04:** via `transition_task`, a `idempotency_key` deriva do `event_id` (`transition:{task_id}:{eid}`); como o `event_id` é aleatório por padrão, a reentrega só é correlacionável se o chamador fixar `event_id`. Reentrega com mesmo `event_id` colapsa na PK `event_id` e a exceção é **ENGOLIDA** (`except Exception: pass` em `src/state.py`, linha ~208) — persistência best-effort silenciosa; falha de INSERT não é sinalizada ao chamador.
- **LAC-IDEMP-05:** dedupe por `idempotency_key` na persistência NÃO existe (por desenho R7/ADR-003); nenhum helper de dedupe existe em `src/` — o consumidor usa `list_events` manualmente.

**Vigente até esta decisão:** ADR-003 (`accepted`, DEC-020) e R7 do Contrato Canônico v1.0.0 (D-V0-05, DEC-021) fixam "reentrega gera novo registro + dedupe no consumidor". O teste `test_reentrega_gera_novo_registro` (`tests/test_persistence.py`) codifica essa semântica. A decisão do Mantenedor **altera essa semântica para eventos com `idempotency_key`** — ver seções b–d.

### b) Decisão (Classe C)

Adotar **dedupe ATÔMICO na persistência** para eventos **COM** `idempotency_key`:

1. **Índice UNIQUE parcial** em `events(idempotency_key)` com cláusula **`WHERE idempotency_key IS NOT NULL`** (eventos sem chave permanecem sem restrição de unicidade).
2. **`insert_event` passa a usar `INSERT ... ON CONFLICT DO NOTHING`** (ou equivalente transacional), de modo atômico.
3. **Contrato de retorno (definido aqui, normativo):** `insert_event(...)` retorna objeto ou tupla contendo **`event_id`** e **`deduplicated: bool`**. Quando `deduplicated=True`:
   - **NÃO** se insere novo registro;
   - **NÃO** se quebra a cadeia (chain hash preservado);
   - **NÃO** se levanta exceção para o chamador — reentrega é idempotente (no-op deduplicado).
   
   O formato concreto (dataclass vs tupla nomeada vs outro) fica **a critério do implementador** na tarefa de implementação seguinte; o contrato `event_id` + `deduplicated: bool` é obrigatório e não negociável.
4. **Chain hash íntegro sob concorrência:** o read-then-insert deixa de existir como janela de corrida — o insert passa a ser transacional/atômico com o índice UNIQUE como arbitro.

### c) Semântica

- **Append-only PRESERVADO** para eventos **sem** `idempotency_key` (keyless permanecem append-only sem dedupe, como hoje).
- **Com key:** reentrega é **idempotente** — no-op deduplicado, sem exceção para o chamador; o registro original permanece; o chain hash não é afetado.
- **Exceções de INSERT NÃO podem mais ser engolidas silenciosamente:** `transition_task` deve **propagar ou logar** (F2.3-téc já loga via observabilidade JSON/`correlation_id`); a escolha entre propagar e logar-envolver fica **a critério do implementador**, considerando o melhor design — mas o silêncio (`except Exception: pass` sem sinalização) é proibido pela semântica desta decisão.
- **Exactly-once fim-a-fim continua NÃO adotado** (ADR-003, seção Alternativas) — o que muda é a fronteira de dedupe: sai da responsabilidade exclusiva do consumidor e passa a ser garantida também na persistência para eventos com chave.

### d) Ajustes normativos derivados (autorizados por esta decisão)

1. **`test_reentrega_gera_novo_registro`** (`tests/test_persistence.py`) **será AJUSTADO** para a nova semântica: reentrega com a mesma chave → **deduplicado** (`deduplicated=True`, sem novo registro). Ajuste de teste é ato de implementação (próxima delegação), autorizado aqui.
2. **Adenda a ADR-003** (`docs/adr/core/ADR-003-idempotencia-dedupe.md`): nova seção `## Adendo 2026-11-18 — DEC-033 (dedupe atômico)` **APPENDED ao final** (corpo `accepted` intacto); item "reentrega gera novo registro" para eventos com `idempotency_key` fica **SUPERSEDED** por DEC-033; o restante (append-only keyless, chain hash, dedupe no consumidor para fluxos sem key) permanece vigente.
3. **`docs/48-contrato-canonico-v1-0-0.md` mencionado como afetado — NÃO alterado nesta tarefa.** Registro apenas: R7 e as seções sobre reentrega (`§(i)` `idempotency_key`; `§(vi)` "Idempotência preservada/histórico mantido (reentrega = novo registro, dedupe no consumidor — R7)") ficam **funcionalmente superseded para eventos com key** até revisão humana futura do contrato (**D-V0-05/DEC-021 segue vigente** até essa revisão). Qualquer revisão do contrato = decisão Classe C futura.

### e) EXPLICITAMENTE NÃO autorizado por este DEC

- **`schema tasks.idempotency_key` (LAC-IDEMP-02)** — permanece lacuna pendente de **nova decisão Classe C**; não implementar.
- Alteração de **thresholds** (`fail_under=50`, DEC-018/DEC-022).
- Alteração de **R7 do contrato** (`docs/48`) nesta tarefa — ver (d)(3); R7 só muda por revisão humana futura do contrato.
- **Promoção de ADR novo:** a adenda a ADR-003 **não é** um ADR `accepted` novo; é adenda a ADR-003 `accepted` (DEC-020). Nenhum ADR é promovido por este DEC.
- **Limpeza de aliases de `persistence.py`** — fora de escopo.
- **LAC-IDEMP-03, LAC-IDEMP-04, LAC-IDEMP-05:** não são resolvidos por este DEC em sua totalidade. LAC-IDEMP-01 e o aspecto de persistência de LAC-IDEMP-05 (dedupe atômico) são cobertos pela seção (b); LAC-IDEMP-03 (`list_events` sem filtro NULL) e LAC-IDEMP-04 (derivação de key a partir de `event_id` + exceção engolida) permanecem como estão, **exceto** pelo contrato de propagação/log de exceções da seção (c), que é autorizado e obrigatório quando a implementação tocar `transition_task`. Decisão específica sobre LAC-IDEMP-03/04, se necessária, exige nova decisão ou a tarefa de implementação respeitando (b) e (c).

### f) Consequências

- **Readers tolerantes à ausência de novo registro em reentrega:** consumidores não podem mais assumir 1 registro por chamada de `insert_event` com a mesma chave; devem inspecionar `deduplicated` quando relevante.
- **Testes ajustados:** `test_reentrega_gera_novo_registro` e testes e2e de reentrega concorrente (`tests/test_idempotency_e2e.py`) serão ajustados na tarefa de implementação para a nova semântica (reentrega same-key → deduplicado); LAC-IDEMP-02 permanece documentado como lacuna.
- **Cobertura preservada:** ≥ `fail_under` lido do `pyproject.toml` (50; DEC-018/DEC-022); gates `make lint` / `make typecheck` / `make test` / `make audit` / `make audit-g2` com **exit 0** exigidos na tarefa de implementação.
- **Painel/README/JSON propagados** neste change set (sem promoção de status; execuções permanecem `done`).
- **Riscos:** divergência temporária entre contrato v1.0.0 (R7, vigente até revisão humana) e comportamento implementado; mitigada pelo registro explícito em (d)(3) e pela adenda a ADR-003. Reentrega com chave derivada de `event_id` aleatório (LAC-IDEMP-04) continua não correlacionável sem chamador fixar `event_id` — lacuna conhecida, não resolvida aqui.

- **Decisão tomada em:** sessão OpenCode 2026-11-18 pelo Mantenedor (resposta interativa — Opção A: Dedupe atômico / UNIQUE index em `idempotency_key`).
- **Autorização:** implementação na próxima delegação (não incluída nesta tarefa; `src/` NÃO tocado aqui).

---

## ARQUIVO: DEC-034-piloto-manual-minimo-desbloqueado.md

---
title: "DEC-034 — Piloto manual mínimo desbloqueado (Classe C)"
date: "2026-11-18"
project: "sdlc-agentico"
source: "Mantenedor Lucinei (sessão OpenCode 2026-11-18, pergunta interativa — resposta 'Desbloquear via Classe C')"
status: "vigente"
classe: "C"
decided_by: "Lucinei (Mantenedor)"
human_interaction_ref: "sessão OpenCode 2026-11-18 (pergunta interativa — desbloqueio do piloto manual mínimo; decisão explícita do Mantenedor)"
---

## DEC-034 — Piloto manual mínimo desbloqueado (Classe C)

- **Data:** 2026-11-18
- **Classe:** C
- **Decisão:** o Mantenedor (Lucinei) decidiu explicitamente, em sessão OpenCode 2026-11-18 (pergunta interativa), **"Desbloquear via Classe C"** o piloto manual mínimo — desfazendo, exclusivamente para esse escopo, o bloqueio registrado em DEC-032.

### a) Contexto

A crítica externa identificou (i) o **custo de governança vs. a capacidade ~4–8h/sem do mantenedor único** e (ii) os **gates locais insuficientes como evidência de operação real**; a recomendação foi um **piloto manual curto e rastreável com uma tarefa real pequena**. DEC-032 (2026-11-18) bloqueou "piloto" até nova decisão Classe C.

### b) Decisão (Classe C)

**FICA DESBLOQUEADO exclusivamente o piloto manual mínimo:** uma tarefa real pequena, rastreável, com registro manual (mecanismo atual: git + log de decisões + painel) de **TEMPO DE REVISÃO, RETRABALHO e ACEITE**; **SEM ferramenta nova, SEM processo novo, SEM cerimônia adicional** (consistente com DEC-029).

O piloto desta sessão = a própria resolução dos **gaps 2.1–2.4 da crítica** (demanda real do Mantenedor): executada via subagentes com evidência, gates (`make lint`/`make test`/`make audit` exit 0) e commits locais `92a17ec` (docs) e `17f8297` (teste de guarda de drift). O registro pós-execução (tempos/retrabalho/aceite) será feito no fechamento da sessão, sob decisão/aceite do Mantenedor.

### c) Aceite

O aceite do resultado do piloto é **ato exclusivo do Mantenedor/PO** (semântica de estados mantida: execução ≠ `completed` ≠ `approved`). **Nada é promovido a `approved` por esta decisão.**

### d) O que NÃO muda (mantém-se bloqueado até Classe C própria)

E4; G3; CR-009-C; CR-010-C; adoção de ferramenta externa de tracking; promoção do DRAFT `docs/adr/core/DRAFT-criterio-completed-e-dod-g2-g3.md`; KPIs (lacuna mantida, DEC-026/DEC-030); LAC-IDEMP-02..05; `docs/48-contrato-canonico-v1-0-0.md` intocado; `docs/decisions/DEC-001…033` e `arquivo-2026-11-16.md` NÃO são reescritos (append-only).

### e) Lacunas remanescentes

Métricas de revisão/retrabalho/aceite **NÃO estão instrumentadas** (proposital); instrumentar somente com evidência do piloto concluído, por nova decisão Classe C (ou B, conforme o escopo).

- **Decisão tomada em:** sessão OpenCode 2026-11-18 pelo Mantenedor (resposta interativa — "Desbloquear via Classe C").

---

## ARQUIVO: DEC-035-aceite-piloto-kpis-proposta.md

---
title: "DEC-035 — Aceite do piloto manual mínimo + proposta de faixa de KPIs (Classe C)"
date: "2026-11-18"
project: "sdlc-agentico"
source: "Mantenedor Lucinei (sessão OpenCode 2026-11-18, perguntas interativas — 'Sim, aceito o piloto'; 'Propor instrumentação mínima')"
status: "vigente"
classe: "C"
decided_by: "Lucinei (Mantenedor)"
human_interaction_ref: "sessão OpenCode 2026-11-18 (perguntas interativas — aceite do piloto; faixa de KPIs proposta)"
---

## DEC-035 — Aceite do piloto manual mínimo + proposta de faixa de KPIs (Classe C)

- **Data:** 2026-11-18
- **Classe:** C
- **Decisão:** o Mantenedor (Lucinei) decidiu explicitamente, em sessão OpenCode 2026-11-18 (perguntas interativas), **"Sim, aceito o piloto"** (aceite do resultado do piloto manual mínimo) e **"Propor instrumentação mínima"** (faixa de KPIs proposta — NÃO aprovada, nada implementado).

### a) Contexto

DEC-034 (2026-11-18, Classe C) desbloqueou o piloto manual mínimo, determinando que "o registro pós-execução (tempo de revisão, retrabalho e aceite) será feito no fechamento da sessão, sob decisão do Mantenedor". O piloto foi executado **nesta sessão** (2026-11-18): a própria resolução dos **gaps 2.1–2.4 da crítica externa** (demanda real do Mantenedor).

### b) Registro do piloto (dados literais)

- **Janela:** sessão 2026-11-18 (~21:24–22:35 -03).
- **Demanda real do Mantenedor:** "Resolver os gaps identificados" (gaps 2.1–2.4) da crítica externa.
- **Execução:** subagentes code-implementer (correções A→D), quality-gate-scaffold (`tests/test_status_drift.py`), session-commit.
- **Gates:** `make audit` exit 0 antes e depois; suíte 100 → 104 testes (novos 4 de drift); cobertura 79,02% ≥ fail_under=50; `make lint` exit 0.
- **Commits locais (sem push):** `92a17ec` (docs gaps 2.1/2.3), `17f8297` (teste guarda drift), `7193647` (DEC-034 piloto desbloqueado).
- **Retrabalho:** 1 iteração de lint (E501 no teste novo — corrigido na mesma sessão pelo quality-gate-scaffold).
- **Falha(s):** 1 (E501, tipo flaky/ambiente trivial).
- **Desvio estrutural:** o gate canônico `~/.agents/AGENTS.md`/`~/.agents/orchestrator.py` NÃO existe no ambiente — verificações substituídas pelos gates nativos do repo (`make lint`/`make test`/`make audit`). Compliance-audit indisponível (caminho da skill inexistente) — não invocado.
- **Trechos stale detectados pela revisão pós-tarefa** (painel §8; contagens) — corrigidos no fechamento (DEC-034).
- **Aceite do resultado do piloto:** Mantenedor Lucinei, 2026-11-18, pergunta interativa ("Sim, aceito o piloto"). O aceite **NÃO** promove valor/E4/KPIs/nenhum artefato (semântica de estados mantida).

### c) Aceite

O Mantenedor (Lucinei), em 2026-11-18, na sessão OpenCode 2026-11-18 (pergunta interativa), **aceitou o resultado do piloto manual mínimo**. O aceite aplica-se **exclusivamente ao resultado do piloto** (registro acima). **Nenhuma execução/artefato é promovido a `completed`/`approved` por esta decisão**; aceite de valor permanece ato exclusivo do PO; E4 e demais artefatos seguem não aprovados (DEC-030). Semântica de estados mantida: execução ≠ `completed` ≠ `approved`.

### d) Proposta mínima de KPIs instrumentáveis (NÃO APROVADA)

**Nada implementado agora.** Proposta enviada para **Classe C própria na próxima sessão**; até a decisão, KPIs seguem lacuna (DEC-026/DEC-030).

KPIs propostos:

1. **tempo de revisão humana por demanda** (min);
2. **nº de iterações de retrabalho por entrega**;
3. **taxa de aceite pelo PO** (aceitas/rejeitadas);
4. **lead time demanda→entrega** (dias).

**Instrumentação proposta:** reuso da telemetria local existente (`src/observability.py` — JSON logs + `Metrics` in-memory; `correlation_id`) + git/log de decisões — **SEM ferramenta/plataforma externa e SEM processo novo** (consistente com DEC-029).

**Custo estimado:** 1–1,5 dia. **Classe C ao decidir; Classe B ao implementar, se aprovado.**

### e) O que NÃO muda (todos inalterados)

KPIs seguem **lacuna** até a decisão (Classe C própria, próxima sessão); E4; G3; CR-009-C; CR-010-C; DRAFT critério `completed`; LAC-IDEMP-02..05; adoção de ferramenta de tracking (externa) — todos inalterados. `docs/48-contrato-canonico-v1-0-0.md` intocado. `docs/decisions/DEC-001…034` e `arquivo-2026-11-16.md` **NÃO reescritos** (append-only).

- **Decisão tomada em:** sessão OpenCode 2026-11-18 pelo Mantenedor (respostas interativas — "Sim, aceito o piloto"; "Propor instrumentação mínima").

---

## ARQUIVO: DEC-036-ratificacao-00-vigente-fail-under-80.md

---
title: "DEC-036 — Ratificação docs/00 vigente + fail_under=80 no gate de cobertura"
date: "2026-11-19"
project: "sdlc-agentico"
source: "Mantenedor Lucinei (Classe C, decidido em sessão 2026-11-19)"
status: "vigente"
classe: "C"
decided_by: "Lucinei (Mantenedor)"
human_interaction_ref: "sessão 2026-11-19 (ratificação Classe C; registro desta entrada)"
---

## DEC-036 — Ratificação docs/00 vigente + fail_under=80 no gate de cobertura

- **Data:** 2026-11-19
- **Classe:** C
- **Decisão:** o Mantenedor (Lucinei) ratificou explicitamente, em sessão 2026-11-19, dois itens: (1) `docs/00-painel-gerencial-consolidado.md` = **vigente**; (2) `pyproject.toml` `tool.coverage.report.fail_under = 80` (e `--cov-fail-under=80` em `addopts`) = **ratificado**, substituindo o fail_under=50 de DEC-018/DEC-022.

### a) Contexto

- **Divergência detectada (fatia Classe B de 2026-11-18/19):** o front matter de `docs/00-painel-gerencial-consolidado.md` declarava `status: "vigente"` (e `last_reviewed: "2026-11-18"`), enquanto o índice `docs/README.md` listava o mesmo artefato com status `condicional`. Divergência registrada; desempate exige decisão humana Classe C (proibição de resolver silenciosamente).
- **`pyproject.toml` pré-modificado:** na sessão 2026-11-19, o `pyproject.toml` já se encontrava com `fail_under = 80` (`[tool.coverage.report]`) e `addopts = "-ra --cov=src --cov-report=term-missing --cov-fail-under=80"` (`[tool.pytest.ini_options]`), com comentário de ratificação Classe C apontando para esta DEC-036 — a alteração estava pendente de ratificação explícita do Mantenedor.
- **Aprovação:** o Mantenedor Lucinei, em sessão 2026-11-19, ratificou ambos os itens (Classe C). Esta é a decisão Classe C que formaliza a ratificação.

### b) Decisão (2 itens)

1. **`docs/00-painel-gerencial-consolidado.md` = `vigente`** — reconcilia a divergência (front matter `vigente` × índice `docs/README.md` `condicional`). O índice (`docs/README.md`) passa a refletir `vigente` para este artefato.
2. **`pyproject.toml` `fail_under = 80`** (`tool.coverage.report.fail_under`) **e** `--cov-fail-under=80` em `addopts` — **ratificados**; substituem o fail_under=50 estabelecido por DEC-018/DEC-022. O gate de cobertura do repo passa a exigir ≥ 80%.

### c) Evidência

- **Gate verificado VERDE nesta sessão (2026-11-19):** `make audit-g2` **exit 0** (ruff + mypy `src` + pytest com cobertura ≥ `fail_under` lido do `pyproject.toml` + SAST `ruff --select S src/`).
- **Suíte:** **177 testes** passando; **cobertura 93,94%** (≥ fail_under=80).
- **Diff `pyproject.toml`:** `fail_under` 50 → 80 em `[tool.coverage.report]`; `--cov-fail-under=80` em `addopts`; cabeçalho do arquivo (`cobertura >= 80%`); comentário de ratificação Classe C (2026-11-19, DEC-036) junto a `[tool.mypy]`.
- **Testes novos:** `tests/test_coverage_boost.py` (fatia de testes escrita por subagente; nenhum `src/` alterado; teste acoplado `test_stubs_sqlite_and_pyproject` (em `tests/test_phase1_langgraph.py`) tornado threshold-agnostic — lê o `fail_under` real do `pyproject.toml`).
- **[LACUNA]:** identificador formal de interação (ex.: `decision_id`/`human_interaction_ref` estruturado) não consta no registro disponível; a decisão está ancorada na sessão 2026-11-19 (Classe C) informada pelo Mantenedor. Horário exato da sessão: [LACUNA].

### d) Consequências

- `docs/README.md`: índice atualizado — `00-painel-gerencial-consolidado.md` passa a `vigente`; contagens de corpos/índice (`DECISIONS.md` e `decisions/`) atualizadas para DEC-036; data da última atualização → 2026-11-19.
- `docs/DECISIONS.md`: índice atualizado para DEC-036 (tabela-índice, cabeçalho, ponteiros); data do front matter → 2026-11-19.
- `docs/00-painel-gerencial-consolidado.md`: banner `> **O que é:** ...` atualizado — documento `vigente` no índice (ratificado pelo Mantenedor 2026-11-19 — DEC-036). Nenhum outro trecho alterado.
- `docs/schemas/painel-status.json`: rederivado/atualizado de forma coerente (derivado; `derivation_note` inalterada) — `decisions_log` (DEC-001..036 + entrada DEC-036), `aggregation_status.phase` (177 testes, 93,94%) e `proxima_acao_recomendada` (estado atual) atualizados; fatos históricos de DEC-030/DEC-033/DEC-035 mantêm os números originais.
- `AGENTS.md`: apenas menções de "índice vigente"/contagens de DEC atualizadas para DEC-036 (sem outras alterações).
- **Nada mais promovido:** nenhum outro artefato/status foi alterado ou promovido por esta decisão.

### e) Regra de ouro (mantida)

Execução ≠ `completed` ≠ `approved`. Esta DEC-036 **não** promove E4, KPIs, G3, CR-009-C, CR-010-C, DRAFT `completed`, nem nenhum outro artefato/status. Aceite de valor permanece ato exclusivo do PO; KPIs seguem lacuna; demais bloqueios mantidos. Entradas anteriores do log (DEC-001…DEC-035) **NÃO reescritas** (append-only).

- **Decisão tomada em:** sessão 2026-11-19 pelo Mantenedor Lucinei (Classe C).

---

## ARQUIVO: DEC-037-reorganizacao-sot-agents.md

---
title: "DEC-037 — Reorganização do SoT de agente para `.agents/`"
date: "2026-11-19"
project: "sdlc-agentico"
source: "Mantenedor Lucinei (Classe C, decidido em sessão 2026-11-19)"
status: "vigente"
classe: "C"
decided_by: "Lucinei (Mantenedor)"
human_interaction_ref: "sessão 2026-11-19 (Classe C; registro desta entrada)"
---

## DEC-037 — Reorganização do SoT de agente para `.agents/`

- **Data:** 2026-11-19
- **Classe:** C
- **Decisão:** o Mantenedor (Lucinei) decidiu, em sessão 2026-11-19, reorganizar o SoT (Source of Truth) de agente do repo: a documentação consumida/produzida por agentes passa a residir em **`.agents/`** (padrão de mercado), separando-a da documentação voltada ao público humano (`docs/`). Esta é a decisão Classe C que formaliza a reorganização (Opção A, aprovada).

### a) Contexto

- **Necessidade:** separar público humano (`docs/`) de agente (`.agents/`) — padrão de mercado para repositórios com agentic SDLC.
- **Mapa de referências (pré-migração) mostrou:** gate de teste com paths hard-coded (`docs/DECISIONS.md`, `docs/decisions/`, `docs/schemas/painel-status.json`); `tools/` com default schema path; **158 refs textuais** distribuídas pelo repo.
- **Aprovação:** o Mantenedor Lucinei, em sessão 2026-11-19, aprovou a reorganização (Opção A). Esta DEC-037 formaliza a execução.

### b) Decisão (Opção A aprovada)

1. **Movimentos (com `git mv`, preservando histórico):**
   - `docs/DECISIONS.md` → `.agents/DECISIONS.md`
   - `docs/decisions/` → `.agents/decisions/`
   - `docs/schemas/` → `.agents/schemas/`
   - `docs/examples/` → `.agents/examples/`
2. **Stubs não-canônicos** nos caminhos antigos mais citados: `docs/DECISIONS.md` (stub) e `docs/decisions/README.md` (stub) — redirecionantes; não são fonte de verdade; não editar.
3. **Reescrita path-only** de refs em arquivos editáveis (AGENTS.md, docs/ vivos, ADRs vivos, ONBOARDING, testes, tools, `src` — `DEFAULT_SCHEMA_PATH` path-only).
4. **Imutáveis intocados:** `docs/historico/**` e os corpos `.agents/decisions/DEC-*.md` — refs stale aceitas **por design** (append-only / histórico imutável).
5. **Gate verificado VERDE (fatia anterior, 2026-11-19):** `make audit-g2` **exit 0** (ruff + mypy `src` + pytest com cobertura ≥ `fail_under` lido do `pyproject.toml` + SAST `ruff --select S src/`) — **177 testes**, **cobertura 93,94%**.
6. **Nenhuma promoção adicional de status:** E4, KPIs, G3, DRAFT `completed`, CR-009-C/CR-010-C permanecem intocados.

### c) Evidência

- **`git status`** (fatia anterior): renames staged `R`/`RM` para `.agents/DECISIONS.md`, `.agents/decisions/**`, `.agents/schemas/painel-status.json` (e demais schemas/examples); stubs `docs/DECISIONS.md` e `docs/decisions/README.md` criados.
- **`make audit-g2` exit 0** — 177 testes, cobertura 93,94% (≥ fail_under=80, lido do `pyproject.toml`).
- **Grep residual:** nenhuma ref a `docs/DECISIONS.md` / `docs/decisions/` / `docs/schemas/` / `docs/examples/` fora das categorias permitidas (stubs redirecionantes; corpos `.agents/decisions/DEC-*.md` append-only; `docs/historico/**` imutável; `historico_commits.log` — log histórico, não canônico).
- **[LACUNA]:** identificador formal de interação (ex.: `decision_id`/`human_interaction_ref` estruturado) não consta no registro disponível; a decisão está ancorada na sessão 2026-11-19 (Classe C) informada pelo Mantenedor. Horário exato da sessão: [LACUNA].

### d) Consequências

- `.agents/DECISIONS.md`: índice atualizado para DEC-001…DEC-037 (tabela-índice, cabeçalho, ponteiros); front matter `date` → 2026-11-19.
- `.agents/schemas/painel-status.json` (derivado): `decisions_log` atualizado para DEC-001..037 (+ entrada DEC-037); `proxima_acao_recomendada` acrescenta nota de DEC-037; fatos históricos mantidos.
- `docs/README.md`: contagens (`DEC-001…DEC-037`; `37 corpos`; `38 arquivos`) e menções de índice vigente atualizadas para DEC-037; linha do índice referente a `.agents/DECISIONS.md`/`decisions/` menciona DEC-037.
- `AGENTS.md`: menções de "índice vigente"/contagens atualizadas para DEC-037.
- Índice e derivados consistentes com DEC-001…DEC-037.
- **Nada mais promovido:** nenhum outro artefato/status foi alterado ou promovido por esta decisão.

### e) Regra de ouro (mantida)

Execução ≠ `completed` ≠ `approved`. Esta DEC-037 **não** promove E4, KPIs, G3, CR-009-C, CR-010-C, DRAFT `completed`, nem nenhum outro artefato/status. Aceite de valor permanece ato exclusivo do PO (E1–E3, DEC-030). KPIs seguem lacuna; demais bloqueios mantidos. Entradas anteriores do log (DEC-001…DEC-036) **NÃO reescritas** (append-only).

- **Decisão tomada em:** sessão 2026-11-19 pelo Mantenedor Lucinei (Classe C).

---

## ARQUIVO: DEC-038-lote-mem-v2-destravamento.md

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

---

## ARQUIVO: DEC-039-ratificacao-aprovacao-operacional-classe-c.md

---
title: "DEC-039 — Ratificação da aprovação operacional Classe C e contrato da CLI (DEC-HUM-01)"
date: "2026-11-23"
project: "sdlc-agentico"
source: "Mantenedor Lucinei (Classe C, ratificação humana explícita pré-Fatia 1 / TECH-01)"
status: "vigente"
classe: "C"
decided_by: "Lucinei (Mantenedor)"
human_interaction_ref: "sessão OpenCode 2026-11-23 — ratificação explícita de DEC-HUM-01 e aprovação de implementation_plan.md"
---

## DEC-039 — Ratificação da aprovação operacional Classe C e contrato da CLI (DEC-HUM-01)

- **Data:** 2026-11-23
- **Classe:** C
- **Decidido por:** Lucinei (Mantenedor)
- **Referência:** ratificação explícita de DEC-HUM-01 e aprovação do plano `implementation_plan.md` em sessão OpenCode 2026-11-23
- **Status:** vigente (Classe C)

### a) Contexto

- Durante o planejamento do fechamento dos gaps funcionais do SDLC agêntico local (TECH-01 a TECH-05), identificou-se a necessidade de estabelecer a semântica formal para o subcomando CLI `approve-task`, evitando qualquer conflito entre a autorização operacional técnica e o aceite de valor do produto pelo PO.
- A decisão DEC-HUM-01 foi ratificada pelo Mantenedor como gate humano prévio à implementação da Fatia 1 (TECH-01, commits `476504f` e `895847b`), formalizando-se agora nesta entrada canônica append-only.

### b) Decisão

1. **Aprovação Operacional $\neq$ Aceite de Valor:** A aprovação realizada via subcomando CLI `approve-task` possui caráter **estritamente operacional** (autorização humana explícita para continuidade/desbloqueio técnico de tarefas Classe C no banco SQLite local). Ela **NUNCA** atribui ou infere o status `approved` de valor de produto (ato exclusivo do PO, deliberado e registrado formalmente em `.agents/DECISIONS.md`).
2. **Ações Operacionais Permitidas (`--action` obrigatório):**
   - `complete`: Para tarefas cujo resultado de execução foi inspecionado e considerado satisfatório pelo operador humano. A transição de estado permitida é `blocked -> completed`.
   - `unblock`: Para tarefas que demandam reexecução após ajuste de contexto, ambiente ou parâmetros. A transição de estado permitida é `blocked -> ready`.
3. **Contrato do Evento `approval.granted` (Check 7):**
   O evento de aprovação persistido no Event Log deve conter obrigatoriamente:
   - `task_id` (UUID ou ID da tarefa);
   - `correlation_id` (ULID de correlação);
   - `decided_by` (identificação não-vazia do humano decisor);
   - `decided_at` (timestamp ISO-8601 UTC não-vazio);
   - `evidence` (lista não-vazia de evidências/hashes verificadas);
   - `human_interaction_ref` (referência não-vazia de rastreabilidade humana);
   - `action` (`complete` ou `unblock`).
4. **Idempotência Determinística Context-Aware:**
   Reentregas com a mesma chave e payload coincidente são deduplicadas deterministicamente (no-op seguro, exit code 0). Reentregas com a mesma chave e payload divergente disparam conflito fail-closed com `EXIT_CLI_IDEMPOTENCY_CONFLICT` (exit code 13).

### c) Evidência

- **Commits associados no Git:**
  - `476504f chore(sdlc): registro pre-implementacao tech-01-approve-task`
  - `895847b feat(cli): adiciona subcomando approve-task para revisao operacional Classe C (TECH-01)`
- **Validação:** `make audit-g2` verde, com suíte validando Check 7 e Check 5 com `verdict: PASS`.

### d) Consequências

- O write path (`src/sdlc_cli/approve_task.py`) e o audit path (`src/sdlc_cli/audit_task.py`) passam a compartilhar rigorosamente os mesmos requisitos e guardas de transição e rastreabilidade.
- O índice `.agents/DECISIONS.md` é atualizado para cobrir a faixa DEC-001…DEC-039.

---

## ARQUIVO: DEC-040-servidor-mcp-read-only.md

---
title: "DEC-040 — Servidor MCP Local Read-Only (PROD-01a)"
date: "2026-11-24"
project: "sdlc-agentico"
source: "Mantenedor Lucinei (Classe C, autorizacao de kickoff PROD-01a)"
status: "vigente"
classe: "C"
decided_by: "Lucinei (Mantenedor)"
human_interaction_ref: "sessao OpenCode 2026-11-24 — aprovacao de implementation_plan.md e kickoff da spec .kiro/specs/sdlc-mcp-production"
---

## DEC-040 — Servidor MCP Local Read-Only (PROD-01a)

- **Data:** 2026-11-24
- **Classe:** C
- **Decidido por:** Lucinei (Mantenedor)
- **Referência:** aprovação do plano `implementation_plan.md` e kickoff da especificação `.kiro/specs/sdlc-mcp-production` em sessão OpenCode 2026-11-24
- **Status:** vigente (Classe C)

### a) Contexto

- Com a conclusão das Fatias TECH-01 a TECH-05 e a ratificação de DEC-039 (fechamento dos gaps funcionais da CLI e auditoria com 341 testes verdes), o SDLC Agêntico opera localmente de forma determinística via comandos de terminal.
- Para habilitar agentes de IA autônomos (OpenCode, Antigravity/AGY, Kiro-CLI, Cursor, Claude Code) a orquestrarem e consultarem o sistema por meio de suas interfaces nativas de *tool-use*, fez-se necessária a implementação de um servidor de protocolo padrão Model Context Protocol (MCP - especificação 2024-11-05).
- A especificação detalhada em `.kiro/specs/sdlc-mcp-production/` estabelece uma estratégia de entrega em fatias seguras (*thin slice*), iniciando pela fase **PROD-01a (Read-Only)**.

### b) Decisão

1. **Kickoff Autorizado da Fase PROD-01a (Read-Only):**
   Fica autorizada a implementação do servidor MCP local em `src/sdlc_mcp/`, operando sobre transporte `stdio` (JSON-RPC 2.0).
2. **Escopo Estrito de Ferramentas (4 Tools Read-Only):**
   - `sdlc_get_task_status`: consulta detalhada de tarefa delegando para `status.get_task` via `open_readonly`.
   - `sdlc_list_tasks`: listagem de tarefas com filtros opcionais delegando para `list_tasks._list_tasks` via `open_readonly`.
   - `sdlc_audit_task`: execução dos 8 quality checks delegando para `audit_task.run_audit(task_id, db_path=...)`.
   - `sdlc_get_metrics`: coleta de KPIs observáveis delegando para `metrics.collect_metrics(db=PersistenceDB(..., readonly=True))`.
3. **Escopo Excluído / Bloqueado:**
   - Comandos mutáveis como `sdlc_run_task` e ingestão de planos em lote permanecem expressamente fora do escopo imediato até que haja modelagem de ameaças (*threat model*) aprovada formalmente.
4. **Isolamento Estrito de Streams:**
   - O stream `stdout` é reservado exclusivamente para mensagens JSON-RPC 2.0 válidas.
   - Todo log estruturado, diagnóstico ou tracing deve ser direcionado exclusivamente para `stderr`.
5. **Governança HITL e Regra de Ouro (DEC-001 / DEC-039):**
   - Quando uma tarefa consultada estiver no status `blocked` (exigência de Classe C), o retorno de `sdlc_get_task_status` deve anexar o bloco canônico `human_action_required` com a instrução exata para o operador humano executar `python3 -m src.sdlc_cli approve-task ...`.
   - Reitera-se a regra fundamental: aprovação operacional via CLI/MCP **NUNCA** atribui ou infere o status `approved` de valor de produto (ato exclusivo do PO em `.agents/DECISIONS.md`).

### c) Evidência

- **Especificação formal:** `.kiro/specs/sdlc-mcp-production/{requirements.md, design.md, tasks.md}`
- **Baseline de partida:** Commit `62f9b49`, 341 testes passando, 89.56% de cobertura (`fail_under=80`).
- **Validação:** `make audit-g2` exit 0 mantido em cada incremento sob disciplina WIP=1.

### d) Consequências

- O ecossistema passa a dispor de um ponto de integração seguro e não invasivo para clientes MCP locais.
- O índice `.agents/DECISIONS.md` é atualizado para cobrir a faixa DEC-001…DEC-040.

---

## ARQUIVO: DEC-041-skill-e-hardening-mcp-prod-02-05.md

---
title: "DEC-041 — Skill Agêntica e Hardening MCP (PROD-02 e PROD-05)"
date: "2026-11-24"
project: "sdlc-agentico"
source: "Mantenedor Lucinei (Classe C, autorizacao de kickoff PROD-02 e PROD-05)"
status: "vigente"
classe: "C"
decided_by: "Lucinei (Mantenedor)"
human_interaction_ref: "sessao OpenCode/AGY 2026-11-24 — aprovacao de implementation_plan.md e kickoff de PROD-02 e PROD-05"
---

## DEC-041 — Skill Agêntica e Hardening MCP (PROD-02 e PROD-05)

- **Data:** 2026-11-24
- **Classe:** C
- **Decidido por:** Lucinei (Mantenedor)
- **Referência:** aprovação do `implementation_plan.md` em 2026-11-24 (`prossiga`) após conclusão de PROD-01a (`5f7146d`).
- **Status:** vigente (Classe C)

### a) Contexto

- A fase PROD-01a (Servidor MCP Local Read-Only, DEC-040) foi concluída tecnicamente em `5f7146d` (362 testes verdes, 89.02% cobertura, `make audit-g2` exit 0).
- Os specs para as fases seguintes foram detalhados em `.kiro/specs/sdlc-mcp-skill/`, `.kiro/specs/sdlc-mcp-ingest/`, `.kiro/specs/sdlc-mcp-write/` e `.kiro/specs/sdlc-mcp-hardening/`.
- Conforme recomendado no plano aprovado, as fatias documentais e de configuração de baixo risco (**PROD-02** e **PROD-05**) precedem a implementação de escrita/ingestão (**PROD-03**) e o bloqueado **PROD-04** (`sdlc_run_task`, dependente de threat model).

### b) Decisão

1. **Kickoff Autorizado das Fases PROD-02 (Skill Agêntica) e PROD-05 (Hardening):**
   Fica autorizada a criação da skill `.agents/skills/sdlc-operator/SKILL.md` (PROD-02) e dos artefatos de configuração e manual operacional (`.agents/examples/mcp-client-config.json` e atualização de `docs/50-manual-operacional-cli.md`, PROD-05).
2. **Escopo Estrito:**
   - Apenas documentação, templates de configuração de clientes MCP e checklists de segurança operacional (`chmod 0600`).
   - Nenhum código Python novo é introduzido nesta decisão.
3. **Escopo Pendente / Bloqueado:**
   - **PROD-03** (`ingest-plan` / `sdlc_ingest_plan`): aguarda confirmação das lacunas (`conflict` vs silêncio, limite de 500 tasks) e DEC dedicada antes de implementação de código.
   - **PROD-04** (`sdlc_run_task`): permanece **bloqueado** até threat model aprovado por decisão Classe C separada (DEC-040 §b(3)).
4. **Governança e Regra de Ouro (DEC-001 / DEC-039):**
   - A skill deve proibir explicitamente autoaprovação Classe C e inferência de `approved` a partir de `done`/`completed`.

### c) Evidência

- **Especificações formais:** `.kiro/specs/sdlc-mcp-skill/`, `.kiro/specs/sdlc-mcp-hardening/` (e drafts futuros `sdlc-mcp-ingest/`, `sdlc-mcp-write/`).
- **Baseline de partida:** Commit `5f7146d`, 362 testes passando, 89.02% de cobertura (`fail_under=80`), `make audit-g2` exit 0.

### d) Consequências

- Agentes de IA passam a dispor de instruções formais (`SKILL.md`) e clientes MCP locais de templates de configuração reproduzíveis.
- O índice `.agents/DECISIONS.md` é atualizado para cobrir a faixa DEC-001…DEC-041.

---

## ARQUIVO: DEC-042-ingestao-em-lote-prod-03.md

---
title: "DEC-042 — Ingestão em Lote de Tarefas (PROD-03)"
date: "2026-11-24"
project: "sdlc-agentico"
source: "Mantenedor Lucinei (Classe C, autorizacao de kickoff PROD-03)"
status: "vigente"
classe: "C"
decided_by: "Lucinei (Mantenedor)"
human_interaction_ref: "sessao OpenCode/AGY 2026-11-24 — autorizacao explicita 'prossiga com implementação da prod=03'"
---

## DEC-042 — Ingestão em Lote de Tarefas (PROD-03)

- **Data:** 2026-11-24
- **Classe:** C
- **Decidido por:** Lucinei (Mantenedor)
- **Referência:** autorização explícita do Mantenedor em 2026-11-24 (`prossiga com implementação da prod=03`) após conclusão técnica de PROD-02 e PROD-05 (`7bc8c94`).
- **Status:** vigente (Classe C)

### a) Contexto

- As fases PROD-01a (DEC-040), PROD-02 e PROD-05 (DEC-041) foram concluídas tecnicamente, mantendo `make audit-g2` exit 0 (362 testes, 89.02% cobertura).
- A especificação `.kiro/specs/sdlc-mcp-ingest/` define a fase **PROD-03 (Ingestão em Lote)**: schema versionado `sdlc.ingest.plan.v1`, módulo de domínio `src/ingest.py`, subcomando CLI `ingest-plan` e tool MCP `sdlc_ingest_plan`.
- As lacunas registradas em `tasks.md` de PROD-03 ficam resolvidas no escopo desta autorização com os padrões propostos no spec:
  1. Limite máximo de tarefas por plano: **500** (`maxItems: 500`).
  2. Conflito de `task_idempotency_key` (chave já existente com `task_id` divergente ou `title` divergente): classificado explicitamente como `conflict` no relatório (nunca fusão silenciosa, DEC-033).

### b) Decisão

1. **Kickoff Autorizado da Fase PROD-03 (Ingestão em Lote):**
   Fica autorizada a implementação do schema `.agents/schemas/ingest-plan-v1.schema.json`, do módulo de domínio `src/ingest.py`, do subcomando CLI `src/sdlc_cli/ingest_plan.py` e da ferramenta MCP `sdlc_ingest_plan` (`src/sdlc_mcp/tools/ingest.py`).
2. **Escopo Estrito (Insert-Only):**
   - A ingestão apenas insere tarefas na tabela `tasks` (via `PersistenceDB.insert_task()`), com deduplicação atômica DEC-033 e compensação/rollback em caso de erro não-dedupe.
   - **Proibido** executar tarefas durante a ingestão (`run_task` permanece separado).
3. **Escopo Bloqueado Mantido:**
   - **PROD-04** (`sdlc_run_task` via MCP): permanece **bloqueado** até threat model aprovado por decisão Classe C separada (DEC-040 §b(3)).
4. **Governança e Regra de Ouro (DEC-001 / DEC-039):**
   - Execução técnica da ingestão **nunca** promove status operacional nem constitui aceite de valor do PO.

### c) Evidência

- **Especificação formal:** `.kiro/specs/sdlc-mcp-ingest/{requirements.md, design.md, tasks.md}`
- **Baseline de partida:** Commit `7bc8c94`, 362 testes passando, 89.02% de cobertura (`fail_under=80`), `make audit-g2` exit 0.

### d) Consequências

- Operadores e agentes podem carregar lotes de até 500 tarefas de forma idempotente e auditável via CLI ou MCP.
- `tools/list` no servidor MCP passa a expor 5 ferramentas (4 read-only + `sdlc_ingest_plan`).
- O índice `.agents/DECISIONS.md` é atualizado para cobrir a faixa DEC-001…DEC-042.

---

## ARQUIVO: DEC-043-threat-model-e-kickoff-prod-04.md

---
title: "DEC-043 — Threat Model e Kickoff PROD-04 (sdlc_run_task e sdlc_replay_task)"
date: "2026-11-24"
project: "sdlc-agentico"
source: "Mantenedor Lucinei (Classe C, aprovacao de threat model e kickoff PROD-04)"
status: "vigente"
classe: "C"
decided_by: "Lucinei (Mantenedor)"
human_interaction_ref: "sessao OpenCode/AGY 2026-11-24 — aprovacao explicita '/plan aprovado' do implementation_plan.md"
---

## DEC-043 — Threat Model e Kickoff PROD-04 (`sdlc_run_task` e `sdlc_replay_task`)

- **Data:** 2026-11-24
- **Classe:** C
- **Decidido por:** Lucinei (Mantenedor)
- **Referência:** aprovação explícita do Mantenedor (`/plan aprovado`) em 2026-11-24 sobre o `implementation_plan.md` com Threat Model STRIDE para PROD-04.
- **Status:** vigente (Classe C)

### a) Contexto

- As fases PROD-01a (DEC-040), PROD-02, PROD-05 (DEC-041) e PROD-03 (DEC-042) foram concluídas tecnicamente (`b5b1a1e`, 375 testes, 88.65% cobertura, `make audit-g2` exit 0).
- Para tornar o sistema operacional ponta a ponta via MCP, restava aprovar o Threat Model da fase PROD-04 (`sdlc_run_task`), bloqueado por DEC-040 §b.3.

### b) Decisão

1. **Threat Model Aprovado (`.kiro/specs/sdlc-mcp-write/threat-model.md`):**
   Fica aprovado o modelo de ameaças STRIDE e autorizado o kickoff de **PROD-04** sob os controles fail-closed abaixo:
   - `sdlc_run_task` restrita exclusivamente a `executor="local"` (`LocalDeterministicExecutor`); `executor="command"` permanece **bloqueado** via MCP.
   - `approve-task` permanece **exclusivamente CLI-only** (nunca exposta via MCP).
   - `db_path` obrigatório, com extensão `.db` e rejeição de path traversal (`..`).
   - Payload HITL canônico (DEC-039) obrigatório quando `task_status == "blocked"` (Classe C).
2. **Paridade Read-Only (`sdlc_replay_task`):**
   Autorizada a inclusão da tool `sdlc_replay_task` (read-only) para completar a paridade de observabilidade com a CLI.
3. **Sincronização Documental:**
   Autorizada atualização da skill `.agents/skills/sdlc-operator/SKILL.md` e do manual `docs/50-manual-operacional-cli.md` para cobrir todas as 7 ferramentas MCP.

### c) Evidência

- **Threat Model & Spec:** `.kiro/specs/sdlc-mcp-write/{requirements.md, threat-model.md, design.md, tasks.md}`
- **Baseline de partida:** Commit `b5b1a1e`, 375 testes passando, 88.65% de cobertura (`fail_under=80`), `make audit-g2` exit 0.

### d) Consequências

- O servidor MCP passa a expor 7 ferramentas cobrindo ingestão, execução local segura, consulta, listagem, auditoria, replay e métricas.
- O índice `.agents/DECISIONS.md` é atualizado para cobrir a faixa DEC-001…DEC-043.

---

## ARQUIVO: DEC-044-aceite-valor-prod-01a-05.md

---
title: "DEC-044 — Aceite de valor PO: PROD-01a, PROD-02, PROD-03, PROD-04, PROD-05"
date: "2026-11-25"
project: "sdlc-agentico"
source: "Mantenedor Lucinei (PO/PM) — sessão Antigravity 2026-11-24/25"
status: "vigente (Classe C)"
dec_id: "DEC-044"
classe: "C"
decided_by: "Lucinei (Mantenedor/PO)"
human_interaction_ref: "sessão Antigravity 2026-11-24 → /plan aprovado...inicie a implementação"
superseded_by: "—"
---

# DEC-044 — Aceite de valor PO: PROD-01a, PROD-02, PROD-03, PROD-04, PROD-05

**Classe de autonomia desta elaboração:** Registro documental de decisão Classe C tomada pelo
Mantenedor humano Lucinei em sessão Antigravity (2026-11-24 → 2026-11-25).

> **Regra de ouro (DEC-001):** Execução ≠ completed ≠ approved. Este registro formaliza o aceite
> de valor PO, ato exclusivo do Mantenedor/PO (Lucinei), explicitado via aprovação humana de plano
> (`/plan aprovado...inicie a implementação`) em sessão interativa.

---

## 1. Decisão

**O Mantenedor/PO (Lucinei)** aceita formalmente o valor entregue pelas seguintes fases de produção,
após implementação técnica concluída e gates `make audit-g2` exit 0 (379 testes, 88,61%):

| Fase | Incremento | Descrição | Commit de evidência |
|---|---|---|---|
| **PROD-01a** | Servidor MCP stdio read-only | 4 tools: `sdlc_get_task_status`, `sdlc_list_tasks`, `sdlc_audit_task`, `sdlc_get_metrics`; separação de streams; handoff HITL alinhado a DEC-039 | `5f7146d` |
| **PROD-02** | Skill Agêntica `sdlc-operator` | `.agents/skills/sdlc-operator/SKILL.md`; skill de operação do servidor MCP para agentes IA | `da54ad5` |
| **PROD-03** | Ingestão em lote `ingest-plan` | Schema `sdlc.ingest.plan.v1`, `src/ingest.py`, CLI `ingest-plan`, tool MCP `sdlc_ingest_plan`; limite 500 tasks; `conflict` explícito | `b5b1a1e` |
| **PROD-04** | `sdlc_run_task` + `sdlc_replay_task` | Sob threat model STRIDE aprovado (DEC-043); `executor=local` restrito; `db_path` validado; HITL DEC-039 obrigatório em Classe C | `db90f1c` |
| **PROD-05** | Hardening MCP + documentação | `.agents/examples/mcp-client-config.json`; seção MCP em `docs/50-manual-operacional-cli.md` | `7bc8c94` |

**Gate final verificado antes deste aceite:**
- `make audit-g2` exit 0: 379 testes passando, cobertura 88,61% (≥ `fail_under=80` lido de `pyproject.toml`)
- `mypy` 39 arquivos ok, 0 erros
- `ruff --select S src/` 0 findings críticos

---

## 2. Escopo do aceite

### ✅ Incluído neste aceite de valor

- PROD-01a: servidor MCP local read-only operacional.
- PROD-02: skill agêntica `sdlc-operator` para agentes IA.
- PROD-03: ingestão em lote com schema versionado.
- PROD-04: execução local de tarefas com guardrails STRIDE.
- PROD-05: hardening e documentação operacional MCP.
- 7 tools MCP ativas: `sdlc_ingest_plan`, `sdlc_run_task`, `sdlc_get_task_status`, `sdlc_list_tasks`, `sdlc_audit_task`, `sdlc_replay_task`, `sdlc_get_metrics`.

### ❌ Explicitamente fora do escopo (não aprovados)

- **E4** — fora do escopo desde DEC-030; requer pacote próprio e nova decisão Classe C do PO.
- **KPIs instrumentáveis** — permanecem como lacuna (proposta mínima pendente de Classe C).
- **G3 (gate de segurança avançado)** — não declarado.
- **CR-009-C (LangGraph)** — dormente.
- **CR-010-C (ferramenta externa de tracking)** — pendente.
- **LAC-IDEMP-02..05** — remanescentes (schema tasks, `list_events` NULL, derivação de key, exceção engolida).
- **Aceite do DRAFT ADR critério `completed`** — promoção = Classe C futura.

---

## 3. Lacunas mantidas

- `gerador_painel_status_ausente` — FECHADA nesta sessão pela implementação de
  `tools/generate_painel_status.py` (Classe B, condicional; tornar gate obrigatório = Classe C futura).
- Demais lacunas de `.agents/schemas/painel-status.json > lacunas_consolidadas` permanecem abertas.

---

## 4. Evidências

| Evidência | Referência |
|---|---|
| Aprovação humana explícita do Mantenedor | `/plan aprovado...inicie a implementação` (sessão Antigravity 2026-11-24) |
| Gate final pre-aceite | `make audit-g2` exit 0 — 379 passed, 88,61%, mypy ok |
| Commits implementados | `5f7146d`, `da54ad5`, `7bc8c94`, `b5b1a1e`, `db90f1c` |
| Spec de referência | `.kiro/specs/sdlc-mcp-production.md` (draft) |
| DECs anteriores | DEC-040, DEC-041, DEC-042, DEC-043 (kickoffs e threat model) |

---

## 5. Efeitos

- Status de PROD-01a..05 passa de `done (execução)` para `accepted (valor PO, DEC-044, Classe C)`.
- `painel-status.json > aggregation_status` deve refletir este aceite na próxima regeneração.
- Próximo incremento de valor (E4, nova fase PROD, etc.) exige nova decisão Classe C do PO.
- Push para `origin/master` autorizado nesta mesma sessão (aprovação do Mantenedor).

---

*Registro append-only. Nunca reescrever.*

---

## ARQUIVO: DEC-045-hardening-arquitetural-interfaces-documentacao.md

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

---

## ARQUIVO: PROPOSTA-contrato-n6-2026-11-19.md

---
title: "PROPOSTA — Decisão de contrato N6: divergências ADR-005 × docs/10 × schema v1.0.0 (2026-11-19)"
date: "2026-11-19"
project: "sdlc-agentico"
source: "executor operacional (tarefa #4 — proposta, não decisão)"
status: "aceita conceitualmente em 2026-11-19 (Mantenedor): Opção B; implementação adiada para após freeze+4 tarefas"
---

# PROPOSTA — Contrato N6: divergências entre ADR-005, docs/10 e schema v1.0.0

> **Este arquivo é uma PROPOSTA. Não é decisão. Nada aqui foi aplicado.**
> Nenhuma das opções foi executada. Quem decide é o Mantenedor (Classe C).

## Contexto resumido — as 4 divergências (audit §3, confirmadas em 2026-11-19)

Fontes lidas: `docs/adr/core/ADR-005-modelo-estados-autonomia.md` (status `accepted`),
`docs/10-produto-visao-v0.md` §3 ("Semântica Canônica de Estados"), `.agents/schemas/contract-v1.0.0.schema.json`.

| # | Divergência | ADR-005 | docs/10 §3 | schema v1.0.0 |
|---|---|---|---|---|
| (a) | `gate técnico (go\|condicional\|no_go)` | Presente — camada explícita de gate técnico ("gate técnico (`go/condicional/no_go`)") | **Ausente** — §3 só cobre execução (`done/blocked/partial`), operacional (`completed`) e valor (`pending/approved/rejected`); nenhuma camada de gate | **Parcial** — `condicional` existe em `state_value`, mas sem `gate_status`, sem `go`/`no_go`, sem discriminador de camada |
| (b) | `condicional` em `state_value` sem discriminador de camada | Implícito na camada de gate | Ausente de §3 | Presente em `state_value` (enum: `done, blocked, partial, completed, approved, rejected, pending, condicional`) — mistura gate com valor/execução sem desambiguar |
| (c) | `execution_status` (`done\|blocked\|partial`) duplicado em `state_value` | Camadas distintas (execução ≠ gate ≠ valor) | Distingue §3.1 (execução) / §3.2 (operacional) / §3.3 (valor) | `execution_status` é enum próprio (`done/blocked/partial`) **e** os mesmos valores reaparecem em `state_value` — duplicação literal |
| (d) | `go` / `no_go` ausentes de qualquer enum | Presentes (`go/condicional/no_go`) | Ausentes | **Ausentes** — nenhum enum do schema contém `go` ou `no_go` |

## Opção A — "Schema é a verdade; ADR-005 vira rationale histórico"

- **Mudanças:** 1 linha em ADR-005 (nota de "camada de gate é operacional, não de estado")
- **Schema:** nenhuma alteração
- **Custo:** ~30 min
- **Prós:** zero risco de quebrar consumidores atuais; menor diff possível
- **Contras:** `condicional` continua em `state_value` (misturado sem discriminador);
  ADR-005 `accepted` fica sem efeito normativo real na camada de gate; divergência (d) persiste

## Opção B — "Bump schema para 1.1 (4 camadas + gate_status)"

- **Mudanças:**
  - Adicionar `gate_status: null | go | condicional | no_go` (nullable)
  - Remover `condicional` de `state_value`
  - Unificar `execution_status` em `status`
  - Adicionar regra `if/then`: se `decision_status == "pending"` então `gate_status` obrigatório
- **Schema:** 1 mudança breaking (bump `1.0.0 → 1.1`)
- **Custo:** ~2–3h (inclui atualizar validador/testes/docs se o mantenedor autorizar)
- **Prós:** alinha com ADR-005; elimina ambiguidade permanentemente; camadas separadas por design
- **Contras:** consumidores de v1.0.0 podem quebrar se não aceitarem o campo novo;
  requer atualizar `schema_version`const, validador (`tools/validate_contract.py`) e testes;
  decisão de versionamento (1.1 vs 2.0) também precisa ser humana

## Opção C — "Congelar como está + nota de divergência conhecida"

- **Mudanças:** 1 arquivo `DIVERGENCIA-CONHECIDA.md` em `.agents/schemas/` registrando as
  4 divergências + motivo de não resolver agora
- **Custo:** ~10 min
- **Prós:** mínimo esforço; documenta honestamente; nenhuma quebra
- **Contras:** divergência persiste; futuro audit reabre o tema; não resolve nada tecnicamente;
  `condicional` segue ambíguo para consumidores

## Tabela comparativa

| Dimensão | Opção A | Opção B | Opção C |
|---|---|---|---|
| Custo | ~30 min | ~2–3h | ~10 min |
| Impacto em consumidores v1.0.0 | Nenhum | Breaking (campo novo obrigatório no caso `pending`) | Nenhum |
| Alinha schema ↔ ADR-005 | Parcial (só nota) | Total | Nenhum |
| Elimina ambiguidade `condicional` | Não | Sim | Não (documentada) |
| Risco de regressão | Baixo | Médio (validador/testes/exemplos) | Nenhum |
| Dívida técnica remanescente | Alta (mistura persiste) | Baixa | Alta (registrada) |
| Reversibilidade | Alta | Média (bump é irreversível sem novo bump) | Total |

## Recomendação (proposta — decisão humana pendente)

**Recomendação desta agente: Opção B** — é a única que resolve as 4 divergências na raiz,
alinha o contrato com o ADR-005 `accepted` e elimina a ambiguidade de camadas em vez de
documentá-la ou contorná-la. O custo (~2–3h) é compatível com a capacidade declarada
(~4–8h/sem, DEC-032) e cabe em uma fatia Classe B após a decisão Classe C do mantenedor.

Ressalvas honestas:
- Se o mantenedor priorizar **zero risco de quebrar consumidores hoje**, Opção A é o
  meio-termo aceitável — mas deve ser encarada como paliativo, não resolução.
- Se o tema não for prioridade agora, Opção C é legítima desde que registrada como
  dívida com gatilho de reavaliação explícito.
- Qualquer opção escolhida **não** altera `docs/10` §3 nem ADR-005 por si só — a opção B
  exigiria change set próprio (schema + validador + testes + docs), com decisão humana.

**Nada foi aplicado. Aguardando escolha do Mantenedor (Classe C).**


## Decisão do Mantenedor (2026-11-19)

**Opção B aceita conceitualmente** (bump schema 1.0.0 → 1.1: 4 camadas + `gate_status`).

**Implementação ADIADA** para após cumprir AMBOS:
1. 4 semanas de freeze de governança (sem novas DECs estruturais)
2. 4 tarefas reais executadas (não-governança)

**Justificativa (Mantenedor):** testar 1.0.0 em uso antes de trocar por 1.1 teórico;
freeze + uso real expõem se as 4 divergências importam em prática.

**Nada foi implementado em 2026-11-19.** Esta é decisão conceitual, não implementação.

— Decidido por: Lucinei (Mantenedor, Classe C)

---

## ARQUIVO: PROPOSTA-reclassificacao-classe-c-2026-11-19.md

---
title: "PROPOSTA — Reclassificação de DECs Classe C (2026-11-19)"
date: "2026-11-19"
project: "sdlc-agentico"
source: "executor operacional (tarefa #3 — proposta, não decisão)"
status: "aceita parcialmente em 2026-11-19 (Mantenedor): A+B integral + DEC-034 → B; DEC-004/023/024 mantidas em C"
---

# PROPOSTA — Reclassificação de DECs Classe C (2026-11-19)

> **Este arquivo é uma PROPOSTA. Não é decisão. Nada aqui foi aplicado.**
> Reclassificar Classe C exige decisão humana (Classe C). Nenhum status de DEC foi alterado.

## Premissa

27/37 DECs são Classe C; esse número indica saturação — a classe não diferencia mais
o que exige decisão humana irreversível. **Meta: ≤ 10 Classe C.**

As 27 DECs abaixo foram lidas nos corpos `.agents/decisions/DEC-NNN-*.md` em 2026-11-19
(HEAD ba45672) e categorizadas. Categorias:

- **A) Ratificação de decisão já tomada** → candidata a Classe B (ou A, se puramente registro)
- **B) Registro/planejamento/consolidação** → candidata a Classe B
- **C) Decisão real nova, irreversível** → permanece Classe C
- **D) Ambígua / requer discussão humana** → mantém C por default

## Tabela de categorização (27 DECs Classe C)

| ID | Título (resumido) | Categoria | Nova classe proposta | Justificativa (1 linha) |
|---|---|---|---|---|
| DEC-001 | Criação do log canônico de decisões (CR-012) | B | B | Consolida decisões pré-existentes (adendos/painel) em trilha única; sem irreversibilidade nova |
| DEC-002 | docs/40 RACI validado como vigente (CR-001) | A | B | Ratificação/validação de artefato existente; sem conteúdo novo |
| DEC-003 | Inclusão condicional canônicos 41–45 + sha256 | C | C (mantém) | Decisão real: inclusão condicional + política de referência externa; consequências duradoutras |
| DEC-004 | LICENSE: nenhuma por ora (CR-003) | D | C (default) | "Por ora" é reversível — não é irreversível strictu sensu; requer desempate humano |
| DEC-005 | docs/evidence/ REJEITADA (CR-004) | C | C (mantém) | Rejeição com consequência normativa (segunda SoT proibida); contorno exige nova decisão |
| DEC-006 | Kickoff D-V0-01/02 — 6 decisões Classe C | C | C (mantém) | 6 decisões fundacionais (stack adiado, repo-alvo, sem CI, mantenedor único, cadência, tracking) |
| DEC-009 | D-V0-03 — Aceite do PO visão/MVP (pauta) | B | B | Pauta/proposta aguardando decisão; registro de planejamento, não decisão tomada |
| DEC-010 | D-V0-04 — Baseline técnica e ADRs (pauta) | B | B | Pauta/proposta aguardando decisão; registro de planejamento, não decisão tomada |
| DEC-011 | D-V0-05 — Contrato canônico v1.0.0 (pauta) | B | B | Pauta/proposta aguardando decisão; registro de planejamento, não decisão tomada |
| DEC-012 | D-V0-06 — Gates/thresholds unificados (pauta) | B | B | Pauta/proposta aguardando decisão; registro de planejamento, não decisão tomada |
| DEC-018 | D-V0-01 resolvido (Opção B): stack mínima Python 3.12 | C | C (mantém) | Decisão real: stack, thresholds absolutos e desbloqueio de F-ÚNICO-1; mudar depois tem custo |
| DEC-019 | D-V0-03 — Aceite do PO aprovado e materializado | A | B | Ratificação/materialização da pauta DEC-009/DEC-015 pelo Mantenedor |
| DEC-020 | D-V0-04 — Baseline técnica e ADRs accepted | A | B | Ratificação: promove ADRs A–G a `accepted`; pauta DEC-010/DEC-016 já existia |
| DEC-021 | D-V0-05 — Contrato canônico v1.0.0 adotado | A | B | Ratificação: adoção da proposta DEC-011; migração aditiva já delineada |
| DEC-022 | D-V0-06 — Política unificada de gates/thresholds | A | B | Ratificação: adota política proposta em DEC-012; parâmetros já delineados |
| DEC-023 | Política de segredos: os.environ, nunca hardcode | C | C (mantém) | Política normativa nova e vinculante para todo código futuro (proibição + mascaramento) |
| DEC-024 | Baseline v0 consolidada; F-ÚNICO-2 iniciada | C | C (mantém) | Decisão real: publica baseline e inicia F-ÚNICO-2; muda o estado do projeto |
| DEC-026 | Aceite de valor PO — incrementos MVP (E1–E3) — materialização | B | B | Materializa AC/handoff/KPIs sem decidir valor; `approved` permaneceu pendente |
| DEC-029 | Reestruturação SoT + Escalonamento Progressivo de Governança | C | C (mantém) | Decisão estrutural: fusão de canônicos, telemetria centralizada, governança escalonada |
| DEC-030 | Aceite de valor E1–E3: APROVADO | C | C (mantém) | Decisão de valor irreversível-ish (aceite do PO); ato de maior peso do log |
| DEC-031 | Bifurcação do log de decisões (índice + corpos) | C | C (mantém) | Decisão estrutural sobre o próprio SoT de decisões; consequências de navegação permanentes |
| DEC-032 | Kickoff formal da Fase 2 (F-ÚNICO-2, Evolução) | C | C (mantém) | Decisão real: confirma P10, autoriza fatia Classe B, define gates de saída e exclusões |
| DEC-033 | Dedupe atômico por idempotency_key (LAC-IDEMP-01) | C | C (mantém) | Decisão técnica real que altera semântica (reentrega → no-op deduplicado); supersede ADR-003 parcial |
| DEC-034 | Piloto manual mínimo desbloqueado | D | C (default) | Desbloqueio reversível e limitado; pode ser visto como operacional — requer desempate humano |
| DEC-035 | Aceite do piloto manual mínimo + proposta de faixa de KPIs | A | B | "Sim, aceito o piloto" ratifica resultado do piloto; KPIs ficam como proposta não aprovada |
| DEC-036 | Ratificação docs/00 vigente + fail_under=80 | A | B | Ratificação explícita pelo título; atenção: altera gate de cobertura — revisar impacto antes de rebaixar |
| DEC-037 | Reorganização do SoT de agente para `.agents/` | C | C (mantém) | Decisão estrutural real: migração SoT para `.agents/` com stubs e paths reescritos |

## Contagem por categoria

| Categoria | Quantidade | DECs |
|---|---|---|
| A — Ratificação de decisão já tomada | 7 | DEC-002, DEC-019, DEC-020, DEC-021, DEC-022, DEC-035, DEC-036 |
| B — Registro/planejamento/consolidação | 6 | DEC-001, DEC-009, DEC-010, DEC-011, DEC-012, DEC-026 |
| C — Decisão real nova, irreversível | 12 | DEC-003, DEC-005, DEC-006, DEC-018, DEC-023, DEC-024, DEC-029, DEC-030, DEC-031, DEC-032, DEC-033, DEC-037 |
| D — Ambígua / discussão humana | 2 | DEC-004, DEC-034 |
| **Total** | **27** | |

## Se a proposta for aceita

- Reclassificadas para **Classe B**: 7 (A) + 6 (B) = **13 DECs**
- Permanecem **Classe C**: 12 (C) + 2 (D, por default) = **14 DECs**
- **Redução: 27 → 14** Classe C

**A meta ≤ 10 NÃO é atingida por esta proposta.** Atingir ≤ 10 exigiria o mantenedor
reconsiderar também itens hoje em C — candidatos naturais (a juízo humano, não desta
agente): DEC-023 (política segredos, provavelmente Classe B operacional) e DEC-024
(consolidação + início F-ÚNICO-2, talvez B), ou promover os 2 itens D após discussão.
Nenhuma dessas extrapolações está proposta aqui — apenas sinalizadas para o humano.

## Notas e ressalvas

- Reclassificação **não** altera conteúdo, histórico nem status de vigência — apenas a
  *classe de autonomia* atribuída ao ato decisório, para fins de cerimônia/governança.
- DEC-036 altera gate de cobertura (fail_under 50→80): rebaixar a classe B reduz
  cerimônia, não o efeito normativo do gate; o humano deve confirmar se aceita isso.
- DEC-037 (esta reorganização) foi tratada como C estrutural; se o mantenedor considerar
  "padrão de mercado" puramente operacional, pode reavaliar — não proposto aqui.
- Pauta DECs (009–012) permanecem B independente da reclassificação das decisões que
  as ratificaram (019–022).
- **Nada foi aplicado.** Esta proposta aguarda decisão humana (Classe C).


## Decisão do Mantenedor (2026-11-19)

**Aplicado:**

| Categoria | DECs | Ação |
|---|---|---|
| A (7) | DEC-002, 019, 020, 021, 022, 035, 036 | Reclassificadas → B |
| B (6) | DEC-001, 009, 010, 011, 012, 026 | Reclassificadas → B |
| D parcial | DEC-034 | Reclassificada → B (desbloqueio, não irreversível) |
| D parcial | DEC-004 (LICENSE) | Mantida em C — propriedade intelectual não reversível de fato |
| C | DEC-023 (segredos) | Mantida em C — segurança vinculante, não cerimônia |
| C | DEC-024 (baseline v0 + F-ÚNICO-2) | Mantida em C — início de fase é irreversível-ish |
| C (resto, 10) | DEC-003, 005, 006, 018, 029, 030, 031, 032, 033, 037 | Mantidas em C |

**Resultado:** 27 → 13 Classe C (27 − 7 − 6 − 1 = 13).

**Meta ≤10 não atingida** — decisão humana consciente, não limitação da proposta.
Os 13 Classe C restantes são decisões reais: fundacionais (003, 005, 006, 018),
estruturais (029, 031, 037), de valor (030), de fase (024), técnicas irreversíveis
(033) e políticas (023). Reavaliar após as 4 tarefas reais.

**Nota operacional:** esta decisão NÃO altera o campo Classe na coluna do índice
`.agents/DECISIONS.md` (que é registro histórico). A nova classe vale para governança
prospectiva — próximo DEC similar a um reclassificado pode ser tratado como B. O
índice continua mostrando a classe original (registro histórico).

— Decidido por: Lucinei (Mantenedor, Classe C)

---

## ARQUIVO: arquivo-2026-11-16.md

---
title: "DECISIONS — arquivo 2026-11-16"
date: "2026-11-18"
project: "sdlc-agentico"
source: "docs/DECISIONS.md (seções stale movidas verbatim em DEC-031, 2026-11-18)"
status: "histórico"
---

> Conteúdo preservado verbatim em 2026-11-18 (DEC-031); não usar como referência de estado vigente — ver índice `docs/DECISIONS.md`.

## Decisões pendentes (Classe C, aguardando)

| ID | Decisão pendente | Tipo | Dono(s) recomendado(s) | Observação |
|---|---|---|---|---|
| D-V0-03 | **Aceite do PO** sobre visão, escopo MVP (M1–M3), semântica de estados e metas/KPIs iniciais | Valor (Classe C no efeito de aceite) | PO (A/R); PM/TL (C) | Não inferir `approved`; pacote mínimo de evidência + Given/When/Then |
| D-V0-04 | Aprovar **baseline técnica e ADRs iniciais (A–G)** e convenção/numeração canônica de ADRs | Arquitetura/governança técnica (Classe C) | TL propõe; humano aprova (Mantenedor) | `adr_ref` indefinido até decisão; sem número atribuído |
| D-V0-05 | Consolidar **contrato canônico v1.0.0** (resumo + envelope + estados + correlação + `schema_version`) e taxonomia operacional (`completed`/tracking) | Contrato (adoção pode exigir aprovação) | TL + PO + PM | Base para idempotência/rastreabilidade/gates |
| D-V0-06 | Definir **política unificada de gates/evidência e thresholds** (ex.: cobertura) lidos do projeto-alvo quando aplicável | Qualidade | TL, PM, PO | Evitar hardcode; "no new errors" sobre baseline declarada |
| CR-008-C | **Unificação de gates** (gates incrementais G0–G3 × mapeamento design t2/t5 × `exit_code → AgentState`) | Qualidade/arquitetura (Classe C) | TL propõe; Mantenedor (A) | Depende de D-V0-06; `Makefile` inexistente neste repo |
| CR-009-C | Stack/LangGraph — **dormente**: só se um kickoff futuro decidir stack | Stack/arquitetura (Classe C) — condicional a D-V0-01 futura | TL propõe; Mantenedor (A) | D-V0-01 resolvido (DEC-018); LangGraph permanece condicional (CR-009-C dormente até decisão de adoção); máquina de estados Python pura (src/) é a baseline |
| CR-010-C | Ferramenta de tracking externa — **avaliar para escala** (DEC-027, 2026-11-17): recomendado GitHub Issues (+ Projects para kanban) quando iniciar escala; adoção exige decisão Classe C do Mantenedor | Governança/tracking (Classe C) — condicional a D-V0-02/escala futura | PM propõe; Mantenedor (A) | Hoje sem efeito: DEC-006(vi) vigente — `docs/` é a trilha; CR-010-C dormente até decisão Classe C |
| CR-013-publicação | **Publicação do baseline canônico v0** (após reconciliação via `docs/47`) | Baseline/publicação (Classe C) | Mantenedor (A); PO/PM/TL (C/R) | Bloqueada por D-V0-03/04/05/06 + DEC-008 |
| CR-006 | **Numeração/convenção ADR** canônica (`docs/adr/core/ADR-<NNN>-…`?) | Convenção/numeração (Classe C) | TL propõe; Mantenedor (A) | Parte de D-V0-04; ADRs A–G propostos e sem número |
| CR-007-C | **Adoção do contrato v1.0.0** (in-repo/SoT; `schema_version`; estados) | Contrato/adoção (Classe C) | TL + PO + PM; Mantenedor (A) | Depende de D-V0-05 |

*Nota:* CR-011 (segredos) **não** está nesta tabela porque está registrado como `[LACUNA]` aberta com gatilho definido — ver DEC-007.

*Nota (DEC-016, 2026-11-16): a unificação de gates (CR-008-C) foi registrada como proposta documental (Classe B) em DEC-016 item 3 — G0–G3 × exit_code → AgentState × contrato v1.0.0, com thresholds parametrizados (fail-closed, exit_code 6) até o projeto-alvo existir. Materialização (Makefile/pyproject.toml) somente após D-V0-06 decidida + projeto-alvo existente. Dívida técnica documental registrada em DEC-016 item 6 (sem backlog separado). Convenção de numeração de ADRs (D-V0-04) proposta como `docs/adr/core/ADR-<NNN>-<slug-kebab>.md` com numeração local reiniciando em ADR-001 (decisão do Mantenedor no grill-with-docs, rodada 1). Nenhuma promoção a `approved`/`completed`; nenhum ADR numerado; nenhum diretório criado. [ATUALIZADO 2026-11-16: materialização concluída — ADR-001…ADR-007 (proposed) + Makefile/pyproject.toml (parametrizados).]

## Propagação pendente (atualizado em 2026-11-16 — MU-0.3)

Status após a reconciliação MU-0.3 (executada em 2026-11-16, registrada em DEC-013):

1. `docs/40` front matter `status: "condicional"` → `vigente` (DEC-002) + linha de evidência + índice/painel — **EXECUTADO** em MU-0.3 (DEC-013 item 2). Matriz RACI inalterada.
2. `docs/README.md`: entradas para `docs/DECISIONS.md` e `docs/46` + contagem de canônicos — **EXECUTADO** em MU-0.3 (DEC-013 item 3); DIV-6 fechado.
3. `docs/00` §5/§8: refletir DEC-001…DEC-013 (D-V0-01/02 resolvidas conforme DEC-006; fila de CRs parcialmente decidida) + adendo §8.4 — **EXECUTADO PARCIALMENTE** em MU-0.3 (DEC-013 item 4); D-V0-03/04/05/06 permanecem abertas (DEC-009…DEC-012).
4. `docs/20`: `[PREMISSA-P1]` quinzenal substituída por "sob demanda, sem SLA" (DEC-006(v)) + bloco §0 + cadência + normativos — **EXECUTADO** em MU-0.3 (DEC-013 item 1).
5. Recalcular sha256 **completos** dos normativos externos (DEC-003) — **EXECUTADO** em MU-0.3 (pin exato verificado via `sha256sum`: `163e0aad…` / `776af494…`); sem divergência. (Dono: TL — concluído.)
6. `docs/47` (roadmap único de reconciliação) — criado em 2026-11-16 pelo TL (proposta condicional, status `condicional`); revisão/reconciliação conduzida em sessão própria (DEC-008); **NÃO editado** nesta sessão (restrito). Permanece pendente de validação do Mantenedor e de D-V0-05/06.
7. D-V0-01 resolvido (DEC-018, 2026-11-17): propagar status "RESOLVIDO" para `docs/00` §5/§8, `docs/20` (R8 mitigado), `docs/30` (lacuna removida, thresholds reais), `docs/45` (stack mínima definida), `docs/47` (F-ÚNICO-1 desbloqueada, §6 atualizado) e `docs/README.md` — **EXECUTADO** (change set tech-lead, 2026-11-17).
8. D-V0-02 registrado/resolvido para a escala atual (DEC-027, 2026-11-17): capacidade real (~4-8h/sem) e recomendação de tracking para escala registradas; propagação para `docs/00`, `docs/20`, `docs/21`, `docs/40`, `docs/47` — **EXECUTADO** (change set gerente-projeto, 2026-11-17). Adoção de ferramenta externa permanece pendente de decisão Classe C (CR-010-C).

9. DEC-030 registrado (2026-11-18): aceite de valor E1–E3 aprovado (Classe C, decided_by Lucinei); propagação para `docs/10-produto-visao-v0.md` (§0.2 Decision/Acceptance → `approved`), `docs/00-painel-gerencial-consolidado.md` (§0 nota/estado, §1 semáforo, adendo §8.8), `docs/schemas/painel-status.json` (`aggregation_status`, `decisions_log`, `lacunas_consolidadas`, `decisoes_pendentes`, `proxima_acao_recomendada`), `docs/README.md` (índice + observação de governança) e `AGENTS.md` (linha da DEC-030) — **EXECUTADO** (change set gerente-projeto, 2026-11-18). E4 permanece fora do escopo e não aprovado.

## Adendo — Propostas do trio (2026-11-16) — classificação binária

Propostas de decisão emitidas pelos 3 gestores (PO/PM/TL) na sessão atual, reconciliadas pelo `gerente-projeto` em modo documental (sem código; sem promoção a `approved`/`completed`; sem criação de `docs/evidence/`; sem numeração de ADRs). Critério de classificação: **[RESOLVIDO-PROPOSTA]** quando há consenso condicional de substância entre os gestores e pauta despachável; **[BLOQUEIO-CRITICO]** quando a pauta permanece bloqueada por lacuna/decisão humana não resolvida.

| Pauta | Decisão Recomendada | Classificação | Evidência/ressalva |
|---|---|---|---|
| DEC-009 (D-V0-03 — aceite PO visão/MVP/estados/KPIs) | Sim | [RESOLVIDO-PROPOSTA] | PO: DEC-009 Sim + DEC-011 Sim + D-V0-01 manter adiada + F-ÚNICO-1 modo documental; critérios mínimos de aceite (Given/When/Then) e KPIs iniciais. PM/TL: consenso condicional. |
| DEC-010 (D-V0-04 — baseline técnica + ADRs A–G + convenção sem números) | Sim | [RESOLVIDO-PROPOSTA] | PM: DEC-010 Sim (baseline técnica documental + ADRs A–G proposed + convenção sem números); R8 reavaliado (M×A Alto, mitigação ativa), R10/R11 mitigados. TL: estrutura técnica de ADRs neutra (adr_ref="none", human_review único escritor técnico de approved). |
| DEC-011 (D-V0-05 — contrato canônico v1.0.0) | Sim | [RESOLVIDO-PROPOSTA] | PO: DEC-011 Sim (adoção contrato v1.0.0) + AC Given/When/Then + KPIs. TL: contrato v1.0.0 + "no new errors"/G0–G3. PM: consenso condicional, divergência residual de ritmo. |
| DEC-012 (D-V0-06 — política unificada de gates/evidência/thresholds) | Sim | [RESOLVIDO-PROPOSTA] | TL: DEC-012 Sim (política parametrizada, "no new errors" sobre baseline declarada, G0–G3, exit_code 6 fail-closed). PM: trilha TL (schemas offline), trilha PO (AC/KPIs/handoff), trilha PM (R8/R10/R11), gatilho de implementação. |
| D-V0-01 implementação (stack/repo/infra/CI) | Sim (Opção B, 2026-11-17) | [RESOLVIDO] | DEC-018: stack mínima Python 3.12 + pytest + ruff + mypy (sem CI externo); pyproject.toml real (cobertura ≥50%, 0 erros críticos); F-ÚNICO-1 desbloqueada. LangGraph permanece condicional (CR-009-C). |
| Publicação do baseline canônico v0 (CR-013-publicação) | — | [BLOQUEIO-CRITICO] | Bloqueada por D-V0-03/04/05/06 + DEC-008; reconciliação via `docs/47` pendente. |

**Riscos e premissas (propostas do trio):**
- [RISCO] R8 (estagnação por stack adiada) | M×A (Alto) | mitigação ativa (trilha TL schemas offline, trilha PO AC/KPIs/handoff, trilha PM R8/R10/R11, gatilho de implementação) | PM/TL
- [RISCO] R10/R11 (drift documental; bus factor 1) | M×M | mitigados (reconciliação MU-0.3; registro em DECISIONS) | PM
- [PREMISSA] Modo documental F-ÚNICO-1: sem código até gatilho de implementação (D-V0-01 resolvido) | — | manter adiado; não prometer prazo sem buffer | PM
- [PREMISSA] Buffer PERT+30% mantido; cadência sob demanda sem SLA (DEC-006(v)) | — | não prometer prazo sem buffer | PM

**Próximas ações:**
1. Despachar DEC-009…DEC-012 para o Mantenedor (Classe C) — Dono: gerente-projeto — Prazo: sob demanda.
2. Manter F-ÚNICO-1 em modo documental (sem código) até resolução de D-V0-01 — Dono: tech-lead/gerente-produto — Prazo: sob demanda.
3. Registrar gatilho de implementação quando D-V0-01 for decidido — Dono: gerente-projeto — Prazo: sob demanda.

## Rodapé

Aprovados (decisão humana explícita, Classe C): DEC-001…DEC-006, DEC-009…DEC-012, DEC-014…DEC-016, DEC-018…DEC-024, DEC-026 (materialização executada em 2026-11-17), DEC-029 (reestruturação SoT, 2026-11-18) e **DEC-030 (aceite de valor E1–E3, 2026-11-18 — Classe C, decided_by Lucinei (Mantenedor, PO))**. DEC-007 fechado por DEC-023 (política de segredos materializada); DEC-008, DEC-013, DEC-017, DEC-025 registrados (Classe B). DEC-026 MATERIALIZADO (aceite de valor do PO para incrementos MVP — AC Given/When/Then + handoff PR→aceite + KPIs calibrados). D-V0-01 RESOLVIDO (DEC-018); D-V0-03/04/05/06 APROVADOS E MATERIALIZADOS (DEC-019…DEC-022); DEC-007 FECHADO (DEC-023); baseline v0 PUBLICADA (DEC-024); **D-V0-02 REGISTRADO/RESOLVIDO PARA A ESCALA ATUAL (DEC-027, Classe B, 2026-11-17)** — capacidade estimada [PREMISSA-P10] (telemetria volátil: `docs/00` §0 "Status dinâmico" — DEC-029; valor registrado lá), tracking = `docs/` (DEC-006(vi), vigente); adoção de ferramenta externa para escala (GitHub Issues/Projects) pendente de decisão Classe C do Mantenedor (CR-010-C). DEC-028 registrado (Classe B; 2026-11-17) — pacote de evidência de aceite de valor E1–E3 preparado (`decision_id` `01M7P3NFTDNKR760KBBBHE8PSV`); **aceite decidido e aprovado por DEC-030 (2026-11-18, Classe C): E1–E3 `approved` (`human_interaction_ref` = sessão OpenCode 2026-11-18, pergunta interativa, "Aprovar E1–E3 (Classe C)"); E4 fora do escopo e NÃO aprovado; KPIs não instrumentáveis (lacuna mantida); visão/MVP-como-um-todo e demais artefatos NÃO promovidos.** **DEC-029 registrado (Classe C, 2026-11-18)** — Reestruturação SoT + Escalonamento Progressivo de Governança: fusão `docs/10`+`docs/11` → `docs/10-produto-visao-v0.md`; telemetria volátil centralizada em `docs/00` §0; [PREMISSA-P7] (40h/sem) depreciada/histórica; change control simplificado para mantenedor único; `docs/ONBOARDING.md` (não canônico) criado pelo gerente-produto; `docs/30` e `docs/48` preservados. **DEC-030 registrado (Classe C, 2026-11-18)** — aceite de valor E1–E3 APROVADO; limites explícitos: E4 e demais incrementos/artefatos não aprovados; semântica done≠completed≠approved preservada fora deste aceite; F-ÚNICO-2 segue em andamento. A ausência de decisão humana explícita em qualquer item ⇒ não aprovado.

---

## ARQUIVO: arquivo-status-2026-11-19.md

---
title: "ARQUIVO — entradas não-vigentes do índice de decisões Classe C (2026-11-19)"
date: "2026-11-19"
project: "sdlc-agentico"
source: "executor operacional (tarefa #1 — intervenção 2026-11-19, HEAD ba45672)"
status: "arquivo"
note: "arquivado em 2026-11-19 (intervenção #1); para reabrir, mover de volta ao índice + nova DEC"
---

# ARQUIVO — entradas não-vigentes arquivadas em 2026-11-19

## Critério de arquivamento

Entradas cujo `status` **não é** `vigente` no índice (`.agents/DECISIONS.md`) em 2026-11-19.
A tabela abaixo é uma **foto** do status no momento do arquivamento — não altera, promove
ou rebaixa o status de nenhuma DEC. Os corpos append-only em
`.agents/decisions/DEC-NNN-<slug>.md` permanecem intocados e são a fonte completa.

Nenhuma entrada foi deletada; corpos permanecem em `.agents/decisions/`.
Este arquivo é um registro de navegação/histórico, não uma decisão.

## Entradas arquivadas (15)

| ID | Data | Título | Status no momento do arquivamento | Motivo do arquivamento (curto) |
|---|---|---|---|---|
| DEC-007 | 2026-11-16 | Política de segredos permanece [LACUNA] (CR-011) | registrado — `[LACUNA]` aberta | superseded por DEC-023 (2026-11-17) |
| DEC-008 | 2026-11-16 | Reconciliação do baseline v0 planejada (CR-013) | registrado — planejamento | superseded por DEC-024 (baseline consolidada) |
| DEC-009 | 2026-11-16 | D-V0-03 — Aceite do PO visão/MVP/estados/KPIs (pauta) | aprovado (Classe C) | superseded por DEC-019 (materializado) |
| DEC-010 | 2026-11-16 | D-V0-04 — Baseline técnica e ADRs A–G (pauta) | aprovado (Classe C) | superseded por DEC-020 (ADRs accepted) |
| DEC-011 | 2026-11-16 | D-V0-05 — Contrato canônico v1.0.0 (pauta) | aprovado (Classe C) | superseded por DEC-021 (contrato adotado) |
| DEC-012 | 2026-11-16 | D-V0-06 — Gates/evidência/thresholds unificados (pauta) | aprovado (Classe C) | superseded por DEC-022 (política unificada) |
| DEC-013 | 2026-11-16 | Reconciliação MU-0.3 concluída | registrado — concluído (MU-0.3) | registro de execução concluída; sem vigência operacional |
| DEC-014 | 2026-11-16 | Grill-with-docs — pendências bloqueantes PM | aprovado (Classe C) | superseded por DEC-027 (parcial; DEC-029 deprecia P7) |
| DEC-015 | 2026-11-16 | Consolidação PO da pauta D-V0-03 (proposta) | aprovado (Classe C) | superseded por DEC-019…DEC-022 |
| DEC-016 | 2026-11-16 | Consolidação TL das pautas D-V0-04/05/06 (proposta) | aprovado (Classe C) | superseded por DEC-019…DEC-022 |
| DEC-017 | 2026-11-16 | Mudança de identidade: documentação + gates/CI | registrado | registro de mudança já incorporada; sem vigência operacional |
| DEC-025 | 2026-11-17 | Reconciliação de docs/41 e docs/45 para contrato v1.0.0 | concluído (Classe B) | execução concluída; sem vigência operacional |
| DEC-026 | 2026-11-17 | Aceite de valor PO — incrementos MVP (E1–E3) | Materializado (Classe C) | superseded por DEC-030 (aceite explícito E1–E3) |
| DEC-027 | 2026-11-17 | D-V0-02 — Capacidade ~4-8h/sem; tracking docs/ | registrado (Classe B) | registrado; sem vigência operacional no índice |
| DEC-028 | 2026-11-17 | Pacote de evidência de aceite E1–E3 preparado | aprovado via DEC-030 (era ~~Pending~~) | superseded por DEC-030 |

## Notas

- Motivo "superseded por DEC-NNN" reflete a coluna `superseded_by` do índice no momento
  do arquivamento (2026-11-19, HEAD ba45672); não é decisão nova.
- Para reabrir qualquer entrada: mover a linha de volta ao índice **e** registrar nova
  decisão Classe C (conforme nota do front matter).
- Contagem de corpos preservados: 37/37 (`ls .agents/decisions/DEC-*.md`).

---

## ARQUIVO: dicionario-termos-tecnicos.md

---
title: Dicionário Técnico SDLC Agêntico v0 (Profundo)
date: 2026-11-18
project: sdlc-agentico
source: docs/
status: done
version: 1.0.0
tags: [governance, tech, llm, quality, slang, deep-scan]
---

# Dicionário Técnico SDLC Agêntico v0 (Profundo)

> **Fonte de Verdade:** Este glossário foi gerado via varredura integral (`deep-scan`) de todos os artefatos canônicos do repositório (`docs/`, `src/`, `tools/`).
> **Regra de Ouro:** Termos não listados aqui devem ser considerados fora do escopo padrão ou registrados como `[LACUNA]`.

---

## 📂 Categorias e Definições

### 1. Governança, Processos e Ciclo de Vida (SDLC)
*   **Baseline (v0):** Estado inicial ou referência técnica estabelecida como ponto de partida para o projeto. No SDLC Agêntico, refere-se à versão pública da documentação e implementação da Fase 1.
*   **Fase X (F-ÚNICO-X):** Designação para etapas do ciclo de vida do projeto. Ex: `F-ÚNICO-1` (Validação), `F-ÚNICO-2` (Evolução). Cada fase tem objetivos, entregas e critérios de aceite distintos.
*   **Incremento (E1–En):** Unidade atômica de valor ou funcionalidade entregue dentro de uma Fase. O aceito de valor é exclusivo do PO; execução ≠ aprovação.
*   **PO (Product Owner):** Responsável pelo aceite de valor dos incrementos. A aprovação do PO é o único evento que eleva um incremento a `accepted`.
*   **PM (Project Manager):** Responsável pela governança, plano e baseline do projeto.
*   **TL (Tech Lead):** Responsável pela arquitetura técnica e decisões técnicas (`docs/30-*`).
*   **Class C:** Nível de decisão formalizado que exige aprovação humana explícita para alterar o estado do projeto ou documentação canônica.
*   **DEC (Decision Record):** Abreviação para "Decision". Ex: `DEC-032`. Registra decisões formais, regras e mudanças de direção.
*   **ADR (Architecture Decision Record):** Registra decisões técnicas específicas (`docs/adr/core/`). Diferente de DEC, foca em "como" e "porquê" técnico, mas também é fonte de verdade.
*   **Kickoff:** Evento formal de início de uma nova fase ou grande iniciativa (ex: Kickoff da Fase 2).
*   **Acceptance of Value:** Processo pelo qual o PO valida que um incremento atende aos requisitos de negócio. É a única forma de `approved`.

### 2. Documentação, Estrutura e Rastreabilidade
*   **Append-only:** Padrão de escrita onde novos dados são adicionados ao final do arquivo sem sobrescrever o histórico anterior. Usado em `docs/decisions/` para garantir auditabilidade imutável.
*   **Front Matter:** Seção inicial de um arquivo Markdown (ex: `title`, `date`, `project`, `status`) usada para metadados estruturados e rastreabilidade automática.
*   **Canônico:** Documento que serve como referência oficial e permanente, não descartável. Alterações devem ser propagadas ao índice principal.
*   **Índice Vigente:** Tabela de artefatos (geralmente em `docs/README.md` ou `DECISIONS.md`) que mapeia o status e localização dos documentos canônicos.
*   **Conflito:** Situação onde há divergência entre documentos ou decisões. A regra do projeto é registrar como `[LACUNA]` e escalar, evitando resolução silenciosa.
*   **Lacuna (`[LACUNA]`):** Termo usado para documentar conflitos, lacunas de evidência ou divergências que não podem ser resolvidas localmente e exigem escalabilidade formal. É o "padrão" para quando documentos entram em conflito.
*   **Status Dinâmico:** Estado volátil do sistema (ex: `done`, `blocked`, `partial`) que é derivado automaticamente das decisões e testes, servindo como telemetria para o painel gerencial.
*   **Fonte Única de Verdade:** Princípio de que um arquivo específico contém a informação mais atual e confiável, evitando duplicação ou versões desatualizadas.

### 3. Qualidade de Software, Testes e Gates
*   **Cobertura ≥ Threshold:** Métrica obrigatória onde a cobertura de testes deve ser maior ou igual ao valor mínimo definido (ex: 50% em `pyproject.toml`).
*   **Exit Code:** Código numérico retornado por um comando (`make audit`, `pytest`) indicando sucesso (0) ou falha (não-zero).
*   **Threshold:** Limite mínimo ou máximo estabelecido para uma métrica de qualidade.
*   **Suíte de Testes:** Conjunto completo de testes que devem passar para considerar a fase como concluída.
*   **Gates Funcionais:** Pontos de controle obrigatórios na pipeline de desenvolvimento (via Makefile). Se não forem atendidos, o processo é bloqueado.
*   **Fail-closed:** Mecanismo de gate que impede o avanço do processo se uma verificação falhar, gerando um erro de saída (`exit code` não zero).
*   **Makefile / Targets:** Arquivo de automação usado para definir alvos (`lint`, `test`, `audit`). Os gates são implementados como targets no Makefile.
*   **No New Errors:** Princípio de que novas falhas não devem ser introduzidas sobre a baseline declarada.
*   **Audit:** Processo de verificação de conformidade (G0–G3) executado via `make audit`.

### 4. Desenvolvimento, Ferramentas e Código
*   **Entry Point:** Ponto de entrada principal para execução (ex: CLI invocado via subprocess nos testes).
*   **Stack Tecnológico:** Conjunto de tecnologias usadas na implementação (no SDLC Agêntico: Python 3.12, pytest, ruff, mypy).
*   **Shim:** Pequeno código ou arquivo que atua como interface intermediária (ex: `tools/contract_validator.py`). Mantido por compatibilidade, mas adiciona camadas de abstração.
*   **Drift (Deriva):** Desvio da implementação ou documentação em relação à baseline declarada. O projeto opera sob a regra "no new errors" sobre a baseline; drift não autorizado é tratado como falha de qualidade.
*   **Git / Branches:** `master` é a branch única atual. Pushes na `master` exigem autorização explícita do Mantenedor. Branches são usadas apenas para novas funcionalidades ou refatoração massiva.
*   **Conventional Commits:** Convenção de mensagens de commit em PT-BR com escopo (`docs(baseline): ...`).

### 5. Inteligência Artificial e LLMs (Configuração e Uso)
*   **Autocomplete Model:** Modelo especializado para geração de sugestões de código, otimizado para velocidade e baixa latência (`maxTokens` baixo).
*   **Context Length:** Limite máximo de tokens que o modelo pode processar em uma única solicitação.
*   **Local vs. Remoto:** Diferença entre modelos rodando no próprio hardware (`localhost`) versus chamados via API externa (com custo e risco de quota).
*   **Ollama:** Serviço local para execução de modelos de linguagem grandes (LLMs) diretamente na máquina.
*   **Provider:** Fonte ou serviço que fornece o modelo de linguagem (ex: `ollama`, `gemini`).
*   **Temperature:** Parâmetro de controle de aleatoriedade na geração de texto. Valor baixo favorece precisão/código; valor alto favorece criatividade.
*   **Context Providers:** Tipos de contexto fornecidos ao LLM (`code`, `docs`, `diff`, `terminal`, `problems`, `folder`, `codebase`).

### 6. Segurança e Privacidade
*   **Audit Trail:** Registro completo de ações e decisões, garantindo que qualquer alteração possa ser rastreada e verificada.
*   **Hardcode:** Prática não recomendada de inserir chaves de API ou senhas diretamente em arquivos de configuração visíveis (como `config.yaml` público). Recomenda-se uso de Secret Manager ou `.env`.
*   **Secret Manager:** Serviço seguro para armazenamento e gerenciamento de segredos (ex: Google Secret Manager).
*   **SAST (Static Application Security Testing):** Verificação estática de segurança executada via `ruff --select S`.

### 7. Siglas e Abreviações Específicas do Projeto
*   **DEC-NNN:** Identificador único para uma Decisão Classe C. Ex: `DEC-032`.
*   **ADR-NNN-<slug>:** Identificador único para um Architecture Decision Record. Ex: `ADR-001`.
*   **G0-G3:** Níveis de Gates de segurança/qualidade validados em `make audit`.
*   **F-ÚNICO-X:** Designação para uma Fase única do SDLC.
*   **E1–En:** Identificadores para Incrementos de valor dentro de uma Fase.
*   **Mantenedor:** Role responsável por validar mudanças no repositório, merges na `master` e gestão de branches.

### 8. Jargão e Gírias do Ecossistema SDLC Agêntico
*   **[LACUNA]:** Termo usado para indicar uma divergência, lacuna de evidência ou conflito que não pode ser resolvido localmente e deve ser escalado formalmente. É o "padrão" para quando documentos entram em conflito.
*   **Approved/Accepted:** Status de valor concedido pelo PO. Nunca inferido por execução; requer aprovação explícita.
*   **Done/Blocked/Partial:** Estados de execução (não operacionais). Diferente de `Approved`.
*   **Tech Debt:** Dever técnico acumulado, mas no SDLC Agêntico é mitigado estritamente pelos Gates e Baselines.

---

*Última atualização: 2026-11-18 | Fonte: Varredura Completa do Repositório SDLC Agêntico (Deep Scan)*
