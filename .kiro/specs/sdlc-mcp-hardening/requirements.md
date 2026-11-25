# Requirements: Hardening e Configuração de Clientes MCP (PROD-05)

> **Status:** draft
> **Criado:** 2026-11-24
> **Atualizado:** 2026-11-24
> **Baseline:** 362 testes, 89.02% cobertura, commit `5f7146d`
> **Classe:** B (revisão; kickoff requer DEC-041 Classe C)
> **Fase:** PROD-05 — Hardening

---

## 1. Sumário Executivo

- **Produto:** Hardening operacional do servidor MCP: configurações de clientes, manual atualizado e validação de permissões SQLite.
- **Problema central:** O servidor MCP está implementado mas não há configuração de referência para clientes (OpenCode, AGY, Kiro, Cursor, Claude Code); o manual operacional (`docs/50`) não menciona o MCP; e as permissões do arquivo SQLite não estão explicitamente validadas.
- **Usuário-alvo:** Operador humano configurando um cliente MCP local; agente que lê o manual operacional.
- **Escopo:** Apenas arquivos de configuração e documentação; sem código Python novo.

---

## 2. Contexto e Referências

| Assunto | Fonte de verdade |
|---|---|
| Servidor MCP implementado | `src/sdlc_mcp/server.py` (PROD-01a) |
| Manual operacional atual | `docs/50-manual-operacional-cli.md` |
| Exemplos existentes | `.agents/examples/envelope-valid.json` |
| Entrypoint MCP | `python3 -m src.sdlc_mcp [--db <caminho>]` |
| Configuração cliente OpenCode | `~/.opencode/config.json` (formato conhecido) |

---

## 3. Classificação MoSCoW

| Funcionalidade | Classificação | Justificativa |
|---|---|---|
| Config exemplo para clientes MCP (US-01) | **Must-have** | Sem config de referência, operador não sabe como conectar o cliente ao servidor. |
| Atualização de `docs/50` com seção MCP (US-02) | **Must-have** | Manual deve cobrir o novo entrypoint MCP para operadores. |
| Validação de permissões SQLite 0600 (US-03) | **Should-have** | Recomendação de segurança; sem ela, o banco pode ser lido por outros usuários. |
| Seção de troubleshooting no manual (US-04) | **Should-have** | Facilita diagnóstico de problemas comuns (MCP não inicia, JSON inválido, DB ausente). |

---

## 4. User Stories

### US-01: Configuração de clientes MCP
**Como** operador configurando um cliente MCP local
**Quero** ter um arquivo de configuração de referência
**Para** conectar OpenCode/AGY/Kiro/Cursor/Claude Code ao servidor sem configuração manual

**Acceptance Criteria:**
- [ ] `.agents/examples/mcp-client-config.json` existe com seção `mcpServers`
- [ ] Config cobre: OpenCode, AGY CLI e formato genérico MCP
- [ ] Inclui o `command` correto: `python3 -m src.sdlc_mcp` com `--db` configurável
- [ ] Inclui comentário/nota sobre caminho absoluto do projeto

### US-02: Manual operacional atualizado com seção MCP
**Como** operador ou agente que lê o manual
**Quero** encontrar uma seção dedicada ao servidor MCP
**Para** entender como integrar o MCP ao fluxo operacional

**Acceptance Criteria:**
- [ ] `docs/50-manual-operacional-cli.md` ganha seção `## N. Servidor MCP (PROD-01a)`
- [ ] Seção documenta: invocação, handshake, 4 tools, parâmetro `--db`
- [ ] Seção referencia a Skill agêntica (`PROD-02`) quando disponível
- [ ] Manual mantém status `condicional` (não promover sem decisão Classe C)

### US-03: Validação de permissões SQLite
**Como** operador de segurança
**Quero** garantir que o arquivo SQLite não é lido por outros usuários
**Para** proteger dados operacionais do SDLC

**Acceptance Criteria:**
- [ ] Script/checklist documenta `chmod 0600 <caminho-do-db>`
- [ ] Manual menciona a recomendação de permissão
- [ ] (Opcional) `make audit` verifica permissão do arquivo padrão se configurado

### US-04: Troubleshooting no manual
**Como** operador com problema de configuração
**Quero** encontrar guia de troubleshooting no manual
**Para** resolver problemas comuns sem depender de suporte

**Acceptance Criteria:**
- [ ] Seção `Troubleshooting MCP` cobre: servidor não inicia, JSON na resposta é inválido, banco não encontrado, cliente não conecta
- [ ] Cada problema tem sintoma, causa provável e solução

---

## 5. Requisitos Funcionais

### RF-001 — Arquivo de configuração de clientes MCP
**Must-have:** US-01
**Requisito:** `.agents/examples/mcp-client-config.json` com configurações de referência para os principais clientes MCP locais.

**Formato mínimo:**
```json
{
  "mcpServers": {
    "sdlc-mcp": {
      "command": "python3",
      "args": ["-m", "src.sdlc_mcp", "--db", "/caminho/para/sdlc.db"],
      "cwd": "/caminho/absoluto/para/sdlc-agentico"
    }
  }
}
```

### RF-002 — Seção MCP em `docs/50`
**Must-have:** US-02
**Requisito:** Adicionar seção ao manual operacional documentando o servidor MCP como interface alternativa à CLI, com exemplos de configuração e referência à Skill agêntica.

### RF-003 — Recomendação de permissões SQLite
**Should-have:** US-03
**Requisito:** Manual documenta `chmod 0600 <db>` como prática recomendada; script opcional de verificação.

### RF-004 — Seção de troubleshooting
**Should-have:** US-04
**Requisito:** Seção dedicada em `docs/50` com problemas comuns e soluções.

---

## 6. Non-Functional Requirements

| ID | Requisito | Valor |
|----|-----------|-------|
| NFR-01 | Sem código Python novo | PROD-05 é puramente documental + config |
| NFR-02 | Rastreabilidade | Referências explícitas a DEC-040, DEC-039, `src/sdlc_mcp/` |
| NFR-03 | Consistência | Config de cliente deve coincidir com entrypoint real (`python3 -m src.sdlc_mcp`) |
| NFR-04 | Índice atualizado | `docs/README.md` indexa qualquer novo artefato em `docs/` |

---

## 7. Out of Scope

- Código Python novo
- Autenticação do servidor MCP (stdio local não requer auth)
- Multi-usuário ou server remoto

---

## 8. Lacunas

- `[LACUNA]` Formato exato de configuração MCP para cada cliente (OpenCode, AGY, Kiro) pode variar entre versões — verificar documentação do cliente antes de publicar config.
- `[LACUNA]` Caminho padrão do banco (`--db`) não está definido globalmente — operador configura por sessão.

---

## References

- `#[[file:../../src/sdlc_mcp/server.py]]` — Entrypoint e argparse do servidor
- `#[[file:../../docs/50-manual-operacional-cli.md]]` — Manual a atualizar
- `#[[file:../../.agents/examples/]]` — Exemplos existentes
