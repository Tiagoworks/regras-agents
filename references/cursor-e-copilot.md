# Referência Exclusiva: Cursor e GitHub Copilot

Regras universais de escrita positiva e higiene estão no `SKILL.md`. Aqui constam apenas o **propósito oficial**, as **fronteiras** e as **particularidades exclusivas** de **Cursor** e **GitHub Copilot** (doc. oficial dez/2026).

## 1. Cursor (`.cursor/rules/*.mdc`, User/Team Rules e `AGENTS.md`)

- **Propósito oficial e fronteiras:**
  - **Project Rules (`.cursor/rules/*.mdc`):** instruções em nível de sistema versionadas no repositório para codificar conhecimento de domínio, arquitetura e padrões recorrentes com escopo por diretório/glob.
  - **Skills (`SKILL.md` em `.agents/skills/` ou `.cursor/skills/`):** procedimentos multi-etapa sob demanda com `scripts/`, `references/` e `assets/`. O comando `/migrate-to-skills` converte regras *Apply Intelligently* e Slash Commands em Skills (mantendo regras `alwaysApply`, `globs` e User Rules intactas).
  - **Notepads:** descontinuado e removido em outubro de 2025; migre diretrizes para Rules/`AGENTS.md` e checklists para Commands ou Skills.
- **Caminhos e precedência (`Team Rules -> Project Rules -> User Rules`):**
  - **Projeto:** `.cursor/rules/*.mdc` e `AGENTS.md` (raiz e subpastas aninhadas; mais próximo prevalece).
  - **Global:** *User Rules* na UI (`Customize -> Rules`, aplicado ao Agent/Chat).
  - **Team / Enterprise:** *Team Rules* no dashboard com glob opcional e trava `Enforce this rule` (use junto com controles técnicos de segurança).
- **Frontmatter YAML em `.mdc` (4 modos oficiais):**
  1. **Always Apply:** `alwaysApply: true` (ignora `globs` e `description`).
  2. **Apply to Specific Files:** `alwaysApply: false` + `globs: "**/*.ts,**/*.tsx"`.
  3. **Apply Intelligently:** `alwaysApply: false` + `description: "..."` (sem `globs`).
  4. **Apply Manually:** `alwaysApply: false` sem `globs` nem `description` (acionado via `@nome-da-regra`).
- **Limites e pegadinhas:** manter cada regra **< 500 linhas**; `@arquivo` atua apenas como ponteiro (não faz inline); na Agents Window, `.md` sem `.mdc` em `.cursor/rules/` é ignorado, enquanto na Terminal UI `.mdc` em subpastas não é lido; regras não afetam Tab autocomplete.

## 2. GitHub Copilot (`.github/copilot-instructions.md`, `*.instructions.md`, `REVIEW.md` e `AGENTS.md`)

- **Propósito oficial e fronteira em 5 camadas:**
  - **Custom instructions:** comportamento persistente do repositório (resumo, stack, sequência validada de bootstrap/build/test/lint, workarounds reais e checks de CI; alvo **<= 2 páginas**).
  - **Prompt Files (`.prompt.md`):** prompts reutilizáveis de tarefa única (public preview em VS Code, Visual Studio e JetBrains).
  - **Agent Skills (`SKILL.md`):** fluxos repetíveis sob demanda com scripts e templates.
  - **Hooks:** comandos shell determinísticos disparados em eventos do agente.
  - **Custom Agents:** perfis especializados com persona, restrição de ferramentas e servidores MCP próprios (no Copilot CLI, instruções do repositório não entram automaticamente em custom subagents).
- **Caminhos oficiais e frontmatter:**
  - **Repositório inteiro:** `.github/copilot-instructions.md`.
  - **Por caminho:** `.github/instructions/**/*.instructions.md` com `applyTo` (globs por vírgula) e `excludeAgent` opcional (`"code-review"` ou `"cloud-agent"`, ignorado no CLI). No GitHub.com web, aplica ao Cloud Agent e Code Review (não ao Chat web).
  - **Agent instructions e Review:** `AGENTS.md` (qualquer pasta; mais próximo vence), `CLAUDE.md` / `GEMINI.md` (raiz no GitHub.com e CLI; não lidos no VS Code Chat/Code Review) e `REVIEW.md` (específico para Copilot code review no GitHub.com).
  - **Global (CLI e VS Code):** `~/.copilot/copilot-instructions.md` e `~/.copilot/instructions/**/*.instructions.md` (extras no CLI via `COPILOT_CUSTOM_INSTRUCTIONS_DIRS`).
- **Imports, precedência e pegadinhas:**
  - Imports `@path` funcionam apenas no Copilot CLI (recursivo, caminhos relativos dentro do repo, em `copilot-instructions.md`, `AGENTS.md` e `CLAUDE.md`).
  - Precedência no GitHub.com: **Personal -> Path-specific -> Repo-wide -> `AGENTS.md` -> Organization**; CLI e IDEs combinam tudo sem ordem fixa de desempate.
  - Em PRs, o Copilot code review lê instruções da **head branch** (do PR), até ~1.000 linhas recomendadas. No CLI, alterações exigem nova sessão (`/new`) e podem ser auditadas com `/instructions`.

## 3. Exemplos Mínimos em Prompts Positivos

Regra condicional no Cursor (`.cursor/rules/ui.mdc`):

```markdown
---
description: Padrões de componentes React
globs: "src/components/**/*.tsx"
alwaysApply: false
---
- Tipifique props com interfaces nomeadas e reutilize tokens do design system em vez de valores hexadecimais avulsos.
```

Regra por caminho no GitHub Copilot (`.github/instructions/api.instructions.md`):

```markdown
---
applyTo: "src/api/**/*.ts"
excludeAgent: "code-review"
---
- Valide payloads na borda da rota com o schema tipado e retorne erros estruturados no contrato padrão da API.
```
