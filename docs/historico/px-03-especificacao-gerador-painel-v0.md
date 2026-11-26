---
title: "PX-03 — Especificação do gerador determinístico do painel (D3, LAC-D3-GERADOR)"
date: "2026-11-22"
project: "sdlc-agentico"
source: "ATA R3 D3/LAC-D3-GERADOR; .agents/schemas/painel-status.json; docs/README.md; AGENTS.md"
status: "condicional"
classe_autonomia: "B"
px: "PX-03"
---

> **HISTÓRICO/ARQUIVADO — consulta sob demanda.** Não é fonte de verdade vigente; preservado para rastreabilidade. Estado atual: ver `docs/00`, `docs/README.md`, `.agents/DECISIONS.md`, `AGENTS.md`.

# PX-03 — Especificação do gerador determinístico do painel (D3, LAC-D3-GERADOR)

> **Guardrail (obrigatório):** Artefato documental Classe B, `condicional`. **Não promove status** a `approved/accepted/completed`. **Não infere decisão Classe C.** Execução ≠ completed ≠ approved. Esta PX especifica; não implementa o gerador. Tornar o gerador gate obrigatório/política de CI é **Classe C**.

## 1) Decisão/Contexto

- **D3 = B, `decidido_com_ressalva`** (ATA R3, `docs/historico/ata-r3-consenso-d1-d12-2026-11-22.md`, D3): JSON derivado nunca fonte primária manual; gerador ausente = `[LACUNA]` + reconciliação manual rastreada; `--check`/diff; diff zero pós-DEC afetante.
- **LAC-D3-GERADOR = aberta** (ATA R3, §6): gerador determinístico ausente; JSON derivado nunca fonte primária manual; reconciliar manualmente até gerador.
- **Fonte de verdade declarada:** `.agents/DECISIONS.md` + `.agents/decisions/*` (corpos append-only). `.agents/schemas/painel-status.json` é artefato **derivado, não canônico** (docs/README.md, § "Artefatos derivados"; AGENTS.md, "Fontes de verdade e layout").
- **Política vigente:** "PROIBIDO: editar o JSON à mão. OBRIGATÓRIO: regenerar a partir de .agents/DECISIONS.md a cada novo DEC (derivação declarada no derivation_note do próprio JSON). Anti-pattern: 'quick fix' direto no JSON. Recuperação: descartar a edição manual, regenerar e, se o JSON não refletir DECISIONS.md, registrar [LACUNA] — nunca divergir silenciosamente." (docs/README.md).

## 2) Escopo

### Incluído
- Especificar contrato CLI, determinismo, entradas/saídas, campos, tratamento de erro e política de reconciliação manual enquanto gerador ausente.
- Definir modo `--check` read-only para detecção de drift.

### Não-escopo
- Implementar o gerador nesta PX.
- Tornar gerador/check gate obrigatório ou política de CI (Classe C).
- Editar `.agents/schemas/painel-status.json` manualmente.
- Alterar canônicos 00/10/20/30/40/48/ADRs aceitos.
- Promover status.

## 3) Conteúdo principal

### 3.1 Entradas e saídas

| Item | Valor |
|---|---|
| Entradas canônicas | `.agents/DECISIONS.md` (índice vigente) + `.agents/decisions/DEC-*.md` (corpos append-only) + `.agents/decisions/arquivo-*.md` somente se explicitamente incluído por regra declarada (default: ignorar arquivo congelado como fonte de estado vigente, exceto metadados de quarentena já registrados) |
| Saída | `.agents/schemas/painel-status.json` (JSON derivado, não canônico) |
| Fonte primária | **Sempre** as decisões/entradas canônicas; JSON nunca é fonte primária manual |
| Modo padrão | Geração determinística (write) — somente quando implementado e autorizado pelo fluxo do repo |
| Modo `--check` | Read-only: compara saída gerada em memória com JSON em disco; **não escreve** |

### 3.2 Contrato CLI proposto

> Especificação de interface. Implementação ausente = `[LACUNA]`.

```text
python3 tools/generate_painel_status.py [--check] [--out .agents/schemas/painel-status.json] [--decisions .agents/DECISIONS.md] [--decisions-dir .agents/decisions]
```

| Argumento | Comportamento |
|---|---|
| `--check` | Read-only. Calcula JSON determinístico; compara com arquivo de saída. Exit 0 se idêntico; exit != 0 se drift ou erro. Não modifica arquivo. |
| `--out` | Caminho de saída (default: `.agents/schemas/painel-status.json`). |
| `--decisions` | Caminho do índice DECISIONS (default: `.agents/DECISIONS.md`). |
| `--decisions-dir` | Diretório de corpos DEC (default: `.agents/decisions`). |
| `--help` | Uso. |

Códigos de saída propostos (a confirmar no ato da implementação; não conflitar com `src/exit_codes.py` se integrado):

| Código | Significado |
|---|---|
| 0 | Sucesso / sem drift (`--check`) |
| 1 | Drift detectado (`--check`) ou erro de validação |
| 2 | Erro de entrada/leitura/parse |
| 3 | Erro de escrita (modo geração) |

`[LACUNA]` — mapeamento final de exit codes deve ser alinhado ao catálogo do projeto antes da implementação.

### 3.3 Determinismo

O gerador deve ser determinístico:

- Mesmas entradas => bytes idênticos de saída (normalização de newline, encoding UTF-8, ordenação estável).
- Ordenação de chaves/campos definida pelo schema/projeto; arrays com ordem semanticamente relevante preservada conforme regra declarada.
- Sem timestamps gerados em tempo de execução, exceto campo explícito de derivação se já previsto pelo formato vigente e derivável deterministicamente das entradas.
- Sem dependência de ambiente local (locale, timezone, path absoluto) no conteúdo.

### 3.4 Campos mínimos esperados

Alinhado ao formato observado e à política do README:

| Campo | Tipo | Regra |
|---|---|---|
| `derived` | bool | `true` |
| `derivation_note` / origem | string/obj | Rastreabilidade da derivação |
| `aggregation_status` | string/obj | Conforme painel vigente |
| `lacunas_consolidadas` | array | Derivado de fontes canônicas |
| `decisoes_pendentes` | array | Derivado de fontes canônicas |
| `no_go_flags` | array/obj | Conforme painel vigente |
| `proxima_acao_recomendada` | string/obj | Conforme painel vigente |

`[LACUNA]` — o schema exato/versão dos campos deve ser confirmado pelo JSON vigente e pela política do projeto antes da implementação; esta PX não fixa schema novo.

### 3.5 Modo `--check` (read-only)

- Não escreve arquivo.
- Compara saída canônica gerada com conteúdo em disco.
- Em caso de diferença: reporta diff resumido (campo/caminho), exit != 0.
- Em caso de igualdade: exit 0.
- Deve ser seguro para execução local e futura integração em gate (integração em gate = Classe C).

### 3.6 Política enquanto gerador ausente (LAC-D3-GERADOR)

Enquanto o gerador não estiver implementado:

1. `[LACUNA]` permanece aberta (LAC-D3-GERADOR).
2. `.agents/schemas/painel-status.json` **nunca é fonte primária manual**.
3. Reconciliação manual é permitida somente como medida rastreada, com evidência no commit/ata/DEC afetante, e deve buscar diff zero pós-DEC afetante.
4. Edição manual ad-hoc/"quick fix" é proibida (política do README/AGENTS).
5. Divergência detectada: registrar `[LACUNA]`/ressalva e reconciliar; nunca divergir silenciosamente.

### 3.7 Tratamento de erro

| Situação | Comportamento esperado |
|---|---|
| Entrada ausente/ilegível | Erro explícito, exit != 0 |
| Parse DEC inválido | Erro explícito com arquivo/linha quando possível |
| Campo obrigatório ausente | Erro explícito; não gerar JSON parcial silencioso |
| Drift em `--check` | Exit != 0, diff reportado |
| Escrita falha | Exit != 0, sem corrupção silenciosa (escrita atômica recomendada na implementação) |

## 4) Lacunas/riscos

- `[LACUNA]` LAC-D3-GERADOR: gerador não implementado.
- `[LACUNA]` Schema exato do JSON derivado não congelado nesta PX.
- `[LACUNA]` Mapeamento final de exit codes.
- Risco: reconciliação manual introduzir drift; mitigação: `--check` futuro + disciplina de diff zero pós-DEC.
- Risco: tornar gate obrigatório sem decisão Classe C; mitigação: explicitar C.

## 5) Próximas ações

| Ação | Responsável sugerido | Classe | Condição |
|---|---|---|---|
| Confirmar schema/campos do JSON derivado vigente | PM/TL | B | Antes da implementação |
| Implementar gerador + `--check` read-only | TL | B, condicional | Spec estável; sem tornar gate obrigatório |
| Integrar `--check` como gate obrigatório/política CI | PM/TL + Mantenedor | **C** | Decisão Classe C explícita |
| Enquanto ausente, reconciliar manualmente com rastreabilidade | PM/TL | B | A cada DEC afetante |

## 6) Resumo de evidência

| Item | Evidência | Estado |
|---|---|---|
| ATA R3 D3/LAC-D3-GERADOR | `docs/historico/ata-r3-consenso-d1-d12-2026-11-22.md` | condicional |
| JSON derivado atual | `.agents/schemas/painel-status.json` | derivado, não canônico |
| Política de derivação | `docs/README.md` § "Artefatos derivados"; `AGENTS.md` | vigente |
| PX-03 (esta spec) | este arquivo | condicional, não implementa |
