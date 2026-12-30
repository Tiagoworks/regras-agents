# Referência Exclusiva: AWS, Cognition (Windsurf/Devin), Cline, Roo Code, Aider, Junie, OpenCode e Zed

Regras universais de escrita positiva e higiene estão no `SKILL.md`. Aqui constam apenas o **propósito oficial**, as **fronteiras** e as **particularidades exclusivas** de cada plataforma (doc. oficial dez/2026).

## 1. Ecossistema AWS (Kiro e Amazon Q Developer)
- **Kiro (`.kiro/steering/*.md` e `AGENTS.md`):**
  - **Propósito e fronteiras:** *Steering* guarda conhecimento persistente do projeto (padrões, decisões e exemplos), separado de **Skills** (`SKILL.md` sob demanda), **Hooks** (automação por evento) e **Powers** (MCP + conhecimento). Custom Agents exigem declarar `"resources": ["file://.kiro/steering/**/*.md"]`.
  - **3 Foundation Files na IDE:** `product.md` (propósito e negócio), `tech.md` (stack e restrições) e `structure.md` (pastas, nomenclatura e arquitetura).
  - **Frontmatter (linha 1) e recursos:** `inclusion: always | fileMatch | manual | auto` (`fileMatchPattern` em `fileMatch`; `name` + `description` em `auto`; CLI V1/V2 carrega só `always`, V3 suporta os 4). Referências vivas `#[[file:caminho]]`, `#[[file:caminho:inicio-fim]]` e `#[[folder:pasta]]`. Avisos em **40.000 chars**/arquivo e **100.000 chars** somados em `always`. `AGENTS.md` é sempre incluído.
- **Amazon Q Developer (`.amazonq/rules/*.md`):** biblioteca de regras do projeto em Markdown e *Memory Bank* autogerado em `.amazonq/rules/memory-bank/` (`product.md`, `structure.md`, `tech.md`, `guidelines.md`). **Ciclo de vida:** Q CLI virou Kiro CLI (dez/2025) e plugins de IDE encerram suporte em **30/04/2027** (planeje migração para Kiro).

## 2. Cognition (Windsurf e Devin Desktop / CLI)
- **Windsurf:** *Rules* (`.windsurf/rules/*.md` com `trigger: always_on | model_decision | glob | manual`, `global_rules.md` e Enterprise MDM) e `AGENTS.md` (raiz = `always_on`; subpasta = auto-glob) guardam regras versionadas e compartilháveis; *Memories* são automáticas e locais (0 créditos); *Workflows* rodam manualmente via `/workflow`; *Skills* trazem procedimentos sob demanda. **Limites rígidos:** **12.000 chars**/regra e **6.000 chars** em `global_rules.md`.
- **Devin Desktop / Local (rebrand do Windsurf em 02/06/2026):** recomenda manter Rules e `AGENTS.md` mínimos e delegar procedimentos para **Skills** (no Devin Local, Rules + Skills substituem Memories e Workflows). Prefere `.devin/rules/*.md` e `.devin/global_rules.md` (prevalece sobre `.windsurf/global_rules.md`), suporta `AGENTS.local.md` e controla importações via `read_config_from` em `config.json`. **Pegadinha Enterprise:** falha de permissão `root`/Admin em regras de sistema em `Devin` pula a regra sem fallback para `Windsurf`.

## 3. Cline e Roo Code
- **Cline:** *Rules* (`.clinerules/` e `.cline/rules/`, ambos lidos, com frontmatter `paths:` onde YAML inválido faz *fail open*) guardam convenções persistentes ou por glob; **Skills** (`< 5k` tokens em `.cline/skills/`) guardam fluxos sob demanda e scripts; *Memory Bank* (`memory-bank/`) é ativado por regra dedicada. Status: Cline unindo-se à Replit (créditos até 15/01/2027).
- **Roo Code:** `.roo/rules/` aplica a todos os modos; `.roo/rules-{modeSlug}/` especializa um modo (`code`, `architect`, `debug`); **Custom Modes** (`.roomodes`) definem identidade (`roleDefinition`), `whenToUse` e restrição de edição (`fileRegex`). Ordem fixa de injeção coloca `rules-{modeSlug}` -> `AGENTS.md` -> `rules/`. **Pegadinha:** modo em `.roomodes` com mesmo `slug` de modo global faz sobrescrita total (sem merge); pasta vazia cai para `.roorules`.

## 4. Aider, JetBrains Junie, OpenCode e Zed
- **Aider (`CONVENTIONS.md`):** diretrizes enxutas carregadas em modo somente leitura via `--read` ou `.aider.conf.yml` (`read:`) com `cache-prompts: true` para *prompt caching* (sem autodiscovery de `AGENTS.md`).
- **JetBrains Junie:** contexto persistente separado de *Skills*, *Slash Commands*, *Subagents* e *Hooks*. **Armadilha de precedência:** se `.junie/AGENTS.md` existir, ele roda **exclusivamente** e impede o carregamento de `AGENTS.md` da raiz, `.junie/playbook.md` e `.junie/rules/*.md`. Para combinar várias fontes, use `AGENTS.md` na raiz + `.junie/playbook.md` + `.junie/rules/*.md`. Global: `~/.junie/AGENTS.md`.
- **OpenCode:** `AGENTS.md` (global `~/.config/opencode/AGENTS.md` + ascendentes até a raiz; fallback `CLAUDE.md` por pasta; subpastas carregam *lazy*) + `instructions` em `opencode.json(c)` (globs e URLs com timeout de **5s**), separado de *Agents*, *Commands*, *Skills* e *Permissions*. Hot-reload vale para global/ascendentes; subpastas *lazy* exigem nova sessão.
- **Zed:** substituiu o antigo *Rules* por **Instructions** (`AGENTS.md` always-on, pessoal em `~/.config/zed/AGENTS.md`) e **Skills** (`SKILL.md` sob demanda em layout plano, orçamento 50 KB de catálogo, protegidas contra edição sem aprovação). Loader **first-match** no projeto (`.rules` -> `.cursorrules` -> `.windsurfrules` -> `.clinerules` -> `.github/copilot-instructions.md` -> `AGENT.md` -> `AGENTS.md` -> `CLAUDE.md` -> `GEMINI.md`): um `.rules` ou `.cursorrules` antigo bloqueia `AGENTS.md`.

## 5. Coexistência Sem Duplicação (Fonte Única em `AGENTS.md`)
- Mantenha as regras universais do projeto em `./AGENTS.md` e conecte ferramentas que pedem bridge com ponteiro mínimo: Claude Code (`./CLAUDE.md` com `@AGENTS.md`), Gemini CLI (`context.fileName: "AGENTS.md"` ou `GEMINI.md` com `@./AGENTS.md`) e Aider (`read: AGENTS.md`).
- Nas demais IDEs, `AGENTS.md` carrega nativamente (no Zed, remova `.rules`/`.cursorrules` antigos; no Junie, mantenha na raiz para combinar com `.junie/rules/*.md`).

## 6. Exemplos Mínimos em Prompts Positivos

Regra condicional no Kiro (`.kiro/steering/api.md`):

```markdown
---
inclusion: fileMatch
fileMatchPattern: "src/api/**/*.ts"
---
- Valide todos os parâmetros de rota com schema explícito e mantenha contratos alinhados a #[[file:openapi.yaml]].
```

Regra condicional no Windsurf / Devin (`.devin/rules/testes.md`):

```markdown
---
trigger: glob
globs: "**/*.test.ts"
---
- Escreva asserções determinísticas sobre o comportamento público do módulo usando dados de teste isolados.
```
