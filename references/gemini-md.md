# Referência Exclusiva: Ecossistema Google (`GEMINI.md`, Gemini/Antigravity CLI, Android Studio, Code Assist, Firebase Studio e Jules)

Regras universais de escrita positiva e higiene estão no `SKILL.md`. Aqui constam apenas o **propósito oficial**, as **fronteiras** e as **particularidades exclusivas** de arquivos de instrução do ecossistema Google (doc. oficial dez/2026).

## 1. Base Comum Google (`GEMINI.md` e `@import`)
- **Propósito oficial:** fornecer contexto persistente do projeto, persona e guias de estilo em Markdown puro (sem frontmatter obrigatório) sem repetir a cada prompt.
- **Imports (`@`):** suportam `@./arquivo.md`, `@../shared/guia.md`, `@./subpasta/file.md` e `@/caminho/absoluto/file.md` (no Gemini CLI, até **5 níveis** com detecção de ciclo, ignorando `@` em crases/blocos de código).
- **Limite físico:** sem teto rígido documentado para `GEMINI.md` no Gemini CLI (mire em `~100` linhas por arquivo).

## 2. Gemini CLI e Antigravity CLI (`agy`)
- **Gemini CLI:** concatena (1) `~/.gemini/GEMINI.md` -> (2) workspace e ancestrais até `.git` -> (3) subdiretórios *Just-in-time* (JIT) ao acessar arquivos até `trusted root`. Comandos: `/memory show`, `/memory add`, `/memory reload` (`/memory refresh`). Para ler `AGENTS.md`, configure `.gemini/settings.json` com `{ "context": { "fileName": "AGENTS.md" } }` (prefira string única devido à Issue #19872; em extensões a chave é `contextFileName`).
- **Antigravity CLI (`agy`, sucessor para tier gratuito/Google One desde 18/06/2026):**
  - **Propósito e fronteira oficial:** *Rules* guardam restrições e invariantes persistentes; **Skills** guardam workflows multi-etapa sob demanda.
  - **Escopo acumulativo:** lê `AGENTS.md`/`GEMINI.md` (sempre ativos), regras em pasta `rules/*.md` dentro de `.agents` (e globais em `~/.gemini/config/rules/*.md`), além de manifesto `rules.json` dentro de `.agents` (`inherits`, `entries`, `exclude`, `include_only`) para incluir subpastas (varredura padrão é rasa).
  - **Frontmatter obrigatório em `rules/*.md`:** `trigger` (`always_on` | `model_decision` com `description` | `glob` com `globs` | `manual`). Omitir frontmatter ou usar camelCase (`alwaysOn`) descarta a regra silenciosamente.
  - **Sintaxes `@` e limites:** `@[label](path)` faz inline removendo frontmatter; `@filename` vira ponteiro canônico. Teto de **24 KB** por arquivo (após inline) e orçamento agregado de **20.000 tokens** para globais + `always_on` (acima disso, maiores viram ponteiros `<path>: <description>`). No CLI não há JIT em subpastas nem menção `@` para `manual`.

## 3. Android Studio e Android CLI
- **Propósito e fronteiras oficiais:**
  - **`AGENTS.md` / `GEMINI.md`:** comportamento geral sempre anexado ao início do prompt e compartilhado no VCS de forma neutra de IDE (requer Narwhal 4 Canary 4+; Narwhal 3 usava `AGENT.md`). Se ambos existirem na mesma pasta usando Gemini, **`GEMINI.md` vence**.
  - **Prompt Library Rules (`/.idea/project.prompts.xml`):** escopo global privado (*IDE-level*) e de projeto (*Project-level*), combinados com `AGENTS.md` em cada prompt (desmarcáveis no painel *Context*; Prompts salvos aceitam `$SELECTION` e `$CURRENT_FILE`).
  - **Android Skills (`SKILL.md` em `.skills/` ou `.agent/skills/`):** tarefas e workflows Android sob demanda (alvo 10k a 20k caracteres; invocação manual via `@skill-name`; gerenciadas via `android skills list/add`).
- **Android CLI e ACP:** a **Android CLI** (`android init`, `~/.androidrc`) leva fluxos agênticos Android para qualquer agente/CI; no Android Studio, o **ACP** dá acesso direto ao grafo do projeto, build e emulador. Dica oficial para `AGENTS.md`: instruir o agente a anexar `.md` em URLs de `developer.android.com` (ou enviar `Accept: text/markdown`).

## 4. Gemini Code Assist, Firebase Studio e Google Jules
- **Gemini Code Assist (GitHub Code Review):** `.gemini/styleguide.md` define convenções estáticas universais de revisão de PR (combinado com o guia de grupo no *Developer Connect* quando existir). Ajustes operacionais (`comment_severity_threshold`, `max_review_comments`) ficam em `.gemini/config.yaml`, e aprendizados dinâmicos de PRs vão para a memória persistente automática.
- **Firebase Studio (ex-Project IDX):** instruções de sistema para o chat interativo padrão (no *Prototyper*, abra *New Chat* para usar). Precedência oficial: `.idx/airules.md` -> `GEMINI.md` -> `.gemini/styleguide.md` -> `AGENTS.md` -> `cursorrules`. Seções oficiais recomendadas: `# Persona`, `# Coding-specific guidelines`, `# Overall guidelines` e `# Project context`. Recarregue sem rebuild digitando `load GEMINI.md` ou `load airules.md` no chat.
- **Google Jules:** lê `AGENTS.md` na raiz para entender arquitetura, agentes/ferramentas e dicas leves de ambiente; instalações pesadas e snapshots de VM ficam no *Environment Setup Script* (*Run and Snapshot*).

## 5. Exemplos Mínimos em Prompts Positivos (`GEMINI.md` e `.gemini/styleguide.md`)

```markdown
@./AGENTS.md

## Ajustes exclusivos do ecossistema Google
- No Gemini CLI, rode `/memory show` após alterar regras em monorepos.
- Ao consultar `developer.android.com`, anexe `.md` à URL ou envie `Accept: text/markdown`.
```

```markdown
## Revisão de Pull Requests (.gemini/styleguide.md)
- Exija testes unitários para toda mudança em regras de negócio e fronteiras de API.
- Use exceções específicas e logs estruturados ao tratar falhas em serviços.
```
