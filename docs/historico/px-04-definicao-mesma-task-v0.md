---
title: "PX-04 — Definição Canônica de Mesma Task para D4"
date: "2026-11-22"
project: "sdlc-agentico"
source: "PX-04 (EXECUÇÃO B, sob aval delegado R3 D1-D12 já registrado); ata R3 docs/historico/ata-r3-consenso-d1-d12-2026-11-22.md"
status: "condicional"
classe_autonomia: "B"
px: "PX-04"
decision_ref: "D4 (R3, decidido_com_ressalva); BLK-R2-02"
---

> **HISTÓRICO/ARQUIVADO — consulta sob demanda.** Não é fonte de verdade vigente; preservado para rastreabilidade. Estado atual: ver `docs/00`, `docs/README.md`, `.agents/DECISIONS.md`, `AGENTS.md`.

> **Guardrail (obrigatório):** Este artefato define semântica de valor (PO) para destravar a especificação de D4. **Não declara** `approved/accepted/completed`. **Não autoriza** implementação de D4. **Não infere** DEC Classe C. Execução ≠ completed ≠ approved. A direção técnica aditiva mencionada na R3 (`tasks.idempotency_key TEXT NULL + UNIQUE parcial WHERE NOT NULL`) permanece **não autorizada** até: definição PO (este artefato, sujeito a revisão), DEC Classe C formal, migração aditiva/backward-compatible, compatibilidade e verificação R5/`audit-g2` verde.

## 1) Definição textual curta
Duas solicitações/itens representam a **mesma task** quando compartilham o mesmo **objetivo de valor verificável**, aplicado ao **mesmo objeto/escopo-alvo** e dentro do **mesmo contexto de entrega** (projeto + incremento/janela de planejamento acordada), de modo que executá-las separadamente não produziria incremento de valor distinto. Diferenças de canal, sessão, remetente, horário ou formulação textual não criam nova task quando esse tríplice é equivalente; mudança material no resultado esperado, critério de aceite ou objeto-alvo configura **task distinta** ou **nova versão** somente mediante decisão explícita do owner/PO.

## 2) Tabela de atributos
| Atributo | Papel na identidade | Classificação | Observação de valor (PO) | Critério técnico derivado |
|---|---|---|---|---|
| **Objetivo de valor verificável** (resultado/efeito esperado) | Núcleo da identidade | **Obrigatório** | Duas solicitações só são a mesma task se buscam o mesmo resultado de valor. | TL define representação/canonização; não inferir por similaridade textual pura. |
| **Objeto/escopo-alvo** (artefato, componente, fluxo, entidade afetada) | Núcleo da identidade | **Obrigatório** | Mesmo objetivo sobre objetos diferentes = tasks diferentes. | TL define granularidade do alvo (ex.: arquivo, endpoint, regra, doc). |
| **Contexto de entrega** (projeto + incremento/janela de planejamento/iteração acordada) | Delimita vigência | **Obrigatório** | A identidade é **por janela de planejamento/incremento acordado**, não atemporal absoluta. Reabertura em janela posterior exige vínculo explícito de continuidade. | TL define campo/chave de contexto; `[LACUNA]` modelo formal de janela. |
| **Critérios de aceite / Definition of Done de valor** | Qualifica equivalência | **Obrigatório para confirmar equivalência** | Se os critérios mudam materialmente, não é a mesma entrega de valor. | TL pode modelar hash/versão de critérios; PO decide materialidade. |
| **Owner/solicitante responsável** | Governança | **Opcional** | Mesmo pedido de solicitantes diferentes pode ser mesma task; owner decide consolidação. | Metadado, não chave primária por padrão. |
| **Canal/sessão/ferramenta de origem** | Rastreabilidade | **Opcional (não identitário)** | Canal/sessão diferentes não criam identidade distinta. | Guardar como proveniência/auditoria. |
| **Texto/formulação literal** | Sinal fraco | **Opcional (não identitário)** | Texto similar é indício, não prova. | Pode alimentar detecção, nunca decisão final autônoma de valor. |
| **`task_id` técnico existente** | Identificador interno | **Excludente como regra de negócio** | Dois `task_id` diferentes não provam tasks diferentes se forem duplicatas; mesmo `task_id` não cobre reentrega pré-criação. | TL distingue identidade técnica de identidade de negócio. |
| **Estado de execução** (`todo/done/blocked/...`) | Ciclo de vida | **Excludente** | Mesmo trabalho em estado diferente continua sendo a mesma task; estado não define identidade. | Sem impacto na chave de identidade. |
| **Timestamp isolado** | Evidência temporal | **Excludente** | Horários diferentes não criam/negam identidade por si. | Útil para auditoria/dedupe window técnica, não para semântica de valor. |
| **Estimativa/esforço isolado** | Planejamento | **Excludente** | Reestimativa não cria nova task. | Mudança de estimativa = atualização, não nova identidade. |

## 3) Exemplos Given/When/Then
### GWT-1 — Positiva: mesma task (reentrega por canal/sessão diferente)
- **Given** uma task registrada no incremento atual com objetivo "corrigir validação do envelope canônico para rejeitar `status=approved` em resumo de execução", mesmo objeto-alvo (`src/contract_validator.py` + contrato associado) e mesmos critérios de aceite.
- **When** outra solicitação chega por sessão/canal diferente, com texto ligeiramente diferente, pedindo o mesmo resultado no mesmo incremento.
- **Then** o sistema deve reconhecer como **mesma task** (candidata a dedupe), preservar a task canônica e registrar a reentrega como evidência/proveniência, sem criar nova task de valor.

### GWT-2 — Negativa: tasks diferentes (mesmo tema, objeto/resultado diferente)
- **Given** uma task no incremento atual para "adicionar dedupe atômico de eventos por `idempotency_key`" (objeto: `events`).
- **When** chega solicitação para "adicionar dedupe de tasks por semântica de mesma task" (objeto: `tasks`, critério de valor diferente).
- **Then** deve ser tratada como **task diferente**, pois o objeto-alvo e o resultado de valor são distintos, ainda que compartilhem o tema "idempotência".

### GWT-3 — Fronteira: mudança material de critério/escopo
- **Given** uma task canônica para "definir semântica de mesma task para especificação de D4" com critério de aceite "definição suficiente para especificar, sem implementar".
- **When** uma nova solicitação pede "implementar D4 com migração, índice e testes em produção".
- **Then** **não** é a mesma task de entrega: é task distinta (ou fase posterior bloqueada) porque o resultado esperado e critério de aceite mudaram materialmente; deve ser vinculada como dependente/sucessora, não deduplicada como idêntica.

### GWT-4 — Fronteira/ambígua: texto similar, contexto de janela diferente
- **Given** uma task concluída/encerrada no incremento anterior com mesmo objetivo e objeto, sem reabertura formal.
- **When** chega nova solicitação com texto quase idêntico após o fechamento da janela de planejamento.
- **Then** o sistema deve classificar como **ambígua** por padrão: não deduplicar silenciosamente na task antiga; sinalizar ao PO/owner para decidir entre "reabertura/continuidade" ou "nova task" com vínculo histórico. `[LACUNA]` define regra operacional de reabertura.

### GWT-5 — Negativa operacional: duplicata aparente com aceite de valor diferente
- **Given** duas solicitações com mesmo título "ajustar gate de cobertura" no mesmo incremento.
- **When** uma exige "manter `fail_under` lido de `pyproject.toml` (80)" e a outra exige "baixar cobertura para 70% para destravar entrega".
- **Then** **não** são a mesma task; os critérios de aceite são conflitantes e o valor esperado é oposto. Deve-se bloquear merge automático e escalar ao PO para decisão explícita (Classe C se afetar política/gate aprovado).

## 4) Comportamento esperado ao detectar "mesma task"
| Situação detectada | Comportamento esperado (valor/UX) | Justificativa de valor | Ação humana |
|---|---|---|---|
| **Equivalência forte** (objetivo, objeto, contexto e critérios equivalentes) | **Avisar + deduplicar por referência**: manter a task canônica, registrar a nova solicitação como reentrega/proveniência, não criar nova task de valor. | Evita retrabalho, inflação de backlog e dupla contagem de valor. | Nenhuma, salvo configuração de notificação. |
| **Equivalência provável, mas com diferença menor não material** (ex.: redação, evidência adicional) | **Avisar + anexar como evidência/comentário** na task canônica; não fundir automaticamente campos normativos. | Preserva rastreabilidade sem perder informação. | Owner pode confirmar. |
| **Ambiguidade relevante** (janela diferente, critério possivelmente material, owner diferente com escopo incerto) | **Bloquear criação automática como "mesma" + avisar + solicitar decisão de merge/reabertura/nova task**. | Evita perda de valor ou fusão indevida. | **PO/owner decide** merge, versão ou nova task. |
| **Conflito material** (critérios de aceite conflitantes, objeto parcialmente sobreposto, risco de alterar valor aprovado) | **Bloquear dedupe/fusão automática + escalar** ao PO; registrar `[LACUNA]/conflito`. | Protege integridade do valor e de decisões Classe C/gates. | **Decisão explícita do PO**; se afetar política/gate/aceite, pode exigir Classe C. |
| **Solicitação repetida após task concluída/aprovada** | **Não reabrir silenciosamente**. Avisar estado atual e exigir decisão explícita: reabertura (se política permitir), nova task de regressão, ou descarte justificado. | `done/completed/approved` não são intercambiáveis; evita falsos positivos de valor. | PO decide; aceite/reabertura conforme governança. |

**Regra de valor:** dedupe de task **nunca** deve ser silenciosa quando houver perda potencial de informação, mudança de escopo ou efeito em aceite/gate. A ação padrão segura é **avisar + preservar rastreabilidade + escalar ambiguidade ao owner/PO**.

## 5) Prioridade para resolver BLK-R2-02
| Item | Prioridade | Método | Justificativa | Dependências |
|---|---|---|---|---|
| Definição PO de "mesma task" (PX-04) | **Must** | MoSCoW | Desbloqueia especificação de D4; sem isso, qualquer implementação de dedupe de task corre risco de deduplicar valor errado. | Ata R3 D4; este artefato. |
| Revisão TL da especificabilidade técnica da definição | **Must** | MoSCoW | Traduz semântica de valor em critério técnico verificável sem inferir valor. | PX-04 aceito para especificação (não implementação). |
| DEC Classe C para autorizar implementação D4 | **Must** | MoSCoW | D4 altera comportamento de persistência/domínio; implementação não autorizada sem DEC. | PX-04 + especificação TL/PM + migração. |
| Migração aditiva/backward-compatible + verificação R5/audit-g2 | **Must** | MoSCoW | Guardrail de segurança operacional e compatibilidade. | DEC Classe C. |
| Modelo formal de janela/reabertura | **Should** | MoSCoW | Reduz ambiguidade GWT-4; pode ser decidido no pacote de especificação D4. | PO/PM/TL. |
| UX de notificação/merge manual | **Could** | MoSCoW | Melhora operabilidade, mas não bloqueia definição inicial. | Pós-DEC/especificação. |

## 6) Lacunas remanescentes
| ID | Lacuna | Dono | Impacto | Próxima ação |
|---|---|---|---|---|
| `[LACUNA-PX04-01]` | Modelo formal de "janela de planejamento/incremento acordado" (atemporal, por incremento, por release, por sessão?) não está canonizado para dedupe de task. | PM + PO | Alto: afeta GWT-4 e risco de dedupe incorreto entre ciclos. | Definir no pacote de especificação D4 antes de DEC Classe C. |
| `[LACUNA-PX04-02]` | Critério objetivo de "mudança material" em objetivo/escopo/critério de aceite. | PO | Alto: determina fronteira mesma task vs nova versão/task distinta. | PO propor rubrica mínima (ex.: mudança de critério de aceite, objeto-alvo ou resultado verificável = material). |
| `[LACUNA-PX04-03]` | Política de reabertura de task encerrada/aprovada vs criação de nova task de regressão. | PO + PM | Médio/Alto: afeta rastreabilidade de valor e semântica done/completed/approved. | Alinhar com governança de estados e Decision/Acceptance. |
| `[LACUNA-PX04-04]` | Representação técnica da chave de identidade (normalização, hash, campos, colisão) — intencionalmente fora do escopo PO. | TL | Alto para implementação; não bloqueia definição de valor. | TL especificar após PX-04, sem implementar. |
| `[LACUNA-PX04-05]` | Comportamento em lote/importação/migração de tasks legadas sem chave de identidade. | TL + PM | Médio: risco de duplicatas históricas ou falsa equivalência. | Incluir plano de backfill/migração aditiva no D4. |

## 7) Critério de aceite da definição (para PX-04)
Esta definição é **suficiente para D4 ser especificada (não implementada)** quando:
- [ ] O TL consegue derivar, sem inferir valor, um critério técnico candidato de identidade/deduplicação a partir dos atributos obrigatórios/excludentes.
- [ ] O PM consegue identificar dependências, riscos e ponto de decisão Classe C sem promover status.
- [ ] Os exemplos GWT cobrem ao menos caso positivo, negativo e fronteira/ambígua, com comportamento esperado explícito.
- [ ] As lacunas remanescentes têm dono e impacto, e nenhuma exige inferência silenciosa para especificar D4.
- [ ] O artefato declara explicitamente: **sem `approved/accepted/completed`**, **sem autorização de implementação D4**, **sem DEC Classe C inferida**.

**Resultado desta autoavaliação PX-04:** os itens acima estão **atendidos no nível documental**; a suficiência final para avançar à especificação depende da revisão cruzada TL/PM e da decisão de encaminhamento pelo Orchestrator/Mantenedor. Não há aprovação implícita.

## 8) Respostas objetivas às perguntas
| Pergunta | Resposta PO |
|---|---|
| Quais atributos mínimos tornam duas solicitações/itens "a mesma task" do ponto de vista de valor? | **Objetivo de valor verificável + objeto/escopo-alvo + contexto de entrega (projeto/incremento/janela acordada)**; critérios de aceite equivalentes são obrigatórios para confirmar equivalência. |
| A identidade é atemporal, por iteração/sessão ou por janela definida? | **Por janela de planejamento/incremento acordada** (não atemporal; sessão/canal são irrelevantes). Reabertura fora da janela é ambígua e exige decisão explícita. |
| Se escopo/critérios/dono mudarem, continua mesma task (versão) ou vira outra task? | Mudança de **dono** isolada: pode continuar mesma task. Mudança **material** de escopo/objeto/critério de aceite/resultado esperado: **vira task distinta ou nova versão somente por decisão explícita do PO/owner**; nunca fusão silenciosa. |
| Solicitações de canais/sessões diferentes com texto similar são mesma task? Quem decide merge? | Podem ser mesma task **somente** se o tríplice objetivo-escopo-contexto for equivalente; texto similar não basta. **PO/owner decide merge** em casos ambíguos/conflitantes; equivalência forte pode ser deduplicada por referência com aviso. |
| Ao detectar mesma task, o comportamento esperado é deduplicar, bloquear, fundir, versionar ou avisar? | Padrão seguro: **avisar + deduplicar por referência** na equivalência forte; **avisar + anexar** na diferença menor; **bloquear + escalar ao PO/owner** na ambiguidade/conflito; **não reabrir silenciosamente** task encerrada/aprovada. |
| Qual evidência mínima o PO aceita para considerar a definição suficiente para D4 ser especificada (não implementada)? | Definição textual inequívoca + tabela de atributos + GWT positivo/negativo/fronteira + comportamento de duplicata + lacunas com dono/impacto + declaração explícita de não-aprovação/não-autorização. |
| O que explicitamente NÃO conta como mesma task? | Mesmo tema com objeto/resultado diferente; critérios de aceite materialmente diferentes/conflitantes; mudança material de escopo; mesmo texto em janela encerrada sem decisão de reabertura; mera similaridade textual; mesmo `task_id`/estado/timestamp/estimativa usados como substituto de semântica de valor. |

## 9) Próximo handoff (sem autorizar implementação)
1. **PM/TL (revisão cruzada):** validar especificabilidade técnica e lacunas operacionais; sem promover status.  
2. **TL (após revisão):** propor especificação D4 (contrato, migração aditiva/backward-compatible, compatibilidade, verificação R5, `audit-g2`) — **somente especificação**.  
3. **PM:** preparar pacote de decisão Classe C para D4, incluindo BLK-R2-02, `[LACUNA-PX04-01..05]` e evidências.  
4. **Mantenedor/PO (Classe C):** decidir autorização formal antes de qualquer implementação D4.  
