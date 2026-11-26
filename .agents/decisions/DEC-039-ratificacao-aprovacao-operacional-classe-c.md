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
