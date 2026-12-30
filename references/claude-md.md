# Referência Exclusiva: Anthropic Claude Code (`CLAUDE.md`)

Regras universais de escrita positiva e higiene estão no `SKILL.md`. Aqui constam apenas o **propósito oficial**, as **fronteiras** e as **particularidades exclusivas** do **Claude Code** (doc. oficial dez/2026).

## 1. Propósito Oficial e Fronteiras com Recursos Irmãos
- **`CLAUDE.md` / `CLAUDE.local.md`:** contexto persistente lido no início da sessão (injetado como mensagem de usuário após o system prompt) para comandos de build/teste, arquitetura e regras verificáveis válidas no projeto inteiro. Para injetar regras diretamente no system prompt em scripts ou automações, use a flag `--append-system-prompt`.
- **`.claude/rules/*.md` (com `paths:`):** regras condicionais carregadas sob demanda apenas quando o Claude trabalha em arquivos/diretórios que casam com os globs declarados.
- **Skills (`SKILL.md`):** sucessor oficial dos antigos `.claude/commands/`; concentre ali procedimentos multi-etapa e workflows sob demanda acionados por `/skill-name` ou relevância.
- **Hooks (`PreToolUse`, `InstructionsLoaded`) e `permissions.deny`:** imposição determinística obrigatória; `CLAUDE.md` atua como contexto orientador, enquanto Hooks e permissões aplicam travas rígidas.
- **Auto Memory (`MEMORY.md`):** índice mantido pelo próprio Claude em `~/.claude/projects/<project>/memory/` (`user`, `feedback`, `project`, `reference`), limitado às primeiras **200 linhas ou 25 KB** (tópicos extras carregam sob demanda).

## 2. Hierarquia de Carregamento (Concatenação do Amplo ao Específico)
1. **Managed policy (organizacional, imune a `claudeMdExcludes`):** macOS `/Library/Application Support/ClaudeCode/CLAUDE.md`, Linux/WSL `/etc/claude-code/CLAUDE.md`, Windows `C:\Program Files\ClaudeCode\CLAUDE.md` ou chave `"claudeMd"` em `managed-settings.json`.
2. **Global / Usuário:** `~/.claude/CLAUDE.md` (ou `$CLAUDE_CONFIG_DIR/CLAUDE.md`) e `~/.claude/rules/*.md`.
3. **Ancestrais acima do `cwd`** (exceto `/`) até o `cwd`.
4. **Projeto (versionado):** `./CLAUDE.md` ou `./.claude/CLAUDE.md`, além de `./.claude/rules/**/*.md` sem `paths`.
5. **Local (pessoal, no `.gitignore`):** `./CLAUDE.local.md` (anexado após `CLAUDE.md`).
6. **Subdiretórios e regras `paths:` (sob demanda):** carregam ao ler/editar arquivos naquela pasta (inclusive `cat`/`head`; `sed -i` não dispara). Diretórios `--add-dir` exigem `CLAUDE_CODE_ADDITIONAL_DIRECTORIES_CLAUDE_MD=1`.

## 3. Frontmatter, Imports `@` e Limites Oficiais
- **`.claude/rules/*.md`:** frontmatter YAML opcional onde **`paths`** é o único campo lido (lista YAML ou string por vírgulas; teto de **1.000 padrões expandidos / 4 MiB**; escape `[` literal com `\[`; YAML inválido faz a regra carregar como global, depurável com `claude --debug`).
- **Comentários HTML (`<!-- ... -->`):** removidos antes da injeção no contexto (úteis para notas humanas sem gastar tokens).
- **Imports (`@path/to/import`):** expandidos inline (organizam, mas consomem tokens) até **4 saltos**; relativos ao arquivo que contém o `@import`; espaços exigem `\ `; no Windows use `/`; imports fora do `cwd` pedem aprovação.
- **Limites:** alvo **< 200 linhas** por `CLAUDE.md`; arquivos `> 4 MiB` são ignorados; em contexto 200K o aviso inicia em `40.000` caracteres.

## 4. Compatibilidade com `AGENTS.md` e Auditoria
- **Suporte nativo (v2.1.277+):** o modo padrão (`claude-md-or-agents-md`) lê `AGENTS.md` apenas quando inexiste `CLAUDE.md`/`.claude/CLAUDE.md`/`CLAUDE.local.md` no `cwd` ou acima (ajuste em `/config` -> `Project instructions`: `claude-md-and-agents-md`, `claude-md`, `managed-only`). `AGENTS.local.md` e `AGENTS.override.md` não são lidos; para ponte garantida, use `./CLAUDE.md` contendo apenas `@AGENTS.md`.
- **Auditoria nativa:** use `/init`, `/memory`, `/context all` e `/doctor prompt-audit` (v2.1.283+). Para compartilhar regras pessoais entre git worktrees, importe `@~/.claude/meu-projeto.md`.

## 5. Exemplo Mínimo em Prompts Positivos (`.claude/rules/api.md`)

```markdown
---
paths:
  - "src/api/**/*.ts"
---
- Valide todos os payloads de entrada na borda da rota com o schema tipado antes de chamar serviços.
- Retorne códigos HTTP semânticos e mensagens de erro estruturadas no contrato padrão da API.
- Registre um teste de regressão na fronteira da rota sempre que alterar validações ou contratos.
```
