# Referência Exclusiva: Padrão Aberto AGENTS.md (AAIF, AI Studio e OpenAI Codex)

Regras universais de escrita positiva e higiene estão no `SKILL.md`. Aqui constam apenas o **propósito oficial**, as **fronteiras** e as **particularidades exclusivas** de `AGENTS.md`.

## 1. Propósito Oficial da Spec Aberta (`agents.md` / AAIF)
- **Para que serve:** atuar como um "`README` para agentes" sob governança da *Agentic AI Foundation* (Linux Foundation), concentrando em um local previsível as instruções operacionais voltadas a agentes de código enquanto o `README.md` continua limpo e introdutório para humanos.
- **Formato e escopo:** Markdown puro sem frontmatter nem sintaxe nativa de `@import`; nome exato `AGENTS.md` na raiz e opcionalmente em subpastas de monorepos (o arquivo mais próximo do arquivo editado prevalece; prompts explícitos do usuário vencem tudo). A spec recomenda incluir visão geral, comandos de build/teste, estilo, testes, segurança e convenções de PR/commit.

## 2. Google AI Studio (Modo Agents)
- **Propósito oficial:** definir comportamento, persona e instruções de sistema pré-carregadas para o agente em sandbox, mantendo workflows especializados sob demanda em `.agents/skills/<nome>/SKILL.md`.
- **Caminho e limites:** arquivo `AGENTS.md` dentro da pasta oculta `.agents` na raiz do workspace. *Inline Files* têm teto de **100 KB**; mire abaixo de **30 KB** no AI Studio Build (`> 200 KB` dispara erro `Ran for 0s`).
- **Pegadinha:** após a 1ª mensagem da sessão, ambiente montado e allowlist de rede ficam travados (altere criando nova sessão/fork com o `Environment ID`).

## 3. OpenAI Codex (CLI / IDE / Web)
- **Propósito oficial:** fornecer acordos de trabalho, comandos de build/teste, expectativas do repositório e revisão no GitHub antes de qualquer tarefa, deixando formatação e lint sob responsabilidade do CI.
- **Caminhos e descoberta (máximo 1 arquivo por diretório):**
  - **Global (`CODEX_HOME`, padrão `~/.codex`):** `AGENTS.override.md` ou `AGENTS.md` (carrega fora do orçamento de bytes do projeto).
  - **Projeto (da raiz `.git` até o `CWD`):** por diretório escolhe na ordem: (1) `AGENTS.override.md`, (2) `AGENTS.md`, (3) nomes em `project_doc_fallback_filenames` no `config.toml`.
  - **Precedência:** concatena da raiz para baixo; o mais próximo do `CWD` aparece por último e prevalece. Existindo `AGENTS.override.md` na pasta, o `AGENTS.md` local é ignorado.
- **Limite físico crítico (`project_doc_max_bytes`):** **32.768 bytes (32 KiB) combinados** em toda a cadeia do projeto, com corte silencioso por byte da raiz para baixo. Audite com `codex --ask-for-approval never "Summarize the current instructions."` ou `codex -c log_dir=./.codex-log`.
- **Revisão no GitHub:** adicione a seção `## Code Review Rules` no `AGENTS.md` mais próximo do código, descrevendo o padrão esperado e a exceção segura.

## 4. Template Padrão em 6 Seções (`~100` linhas)

```markdown
# AGENTS.md

## 1. Princípios
## 2. Arquitetura
## 3. Padrões
### 3.1 Código
### 3.2 Design e motion
### 3.3 Segurança
### 3.4 Confirmações e avisos
### 3.5 Textos e idioma
## 4. Fronteiras e Limites
## 5. Execução
## 6. Registro
```

- **Fronteiras e Limites (§4):** escreva cada limite de forma afirmativa indicando o caminho permitido (ex.: "mantenha dados sensíveis apenas em variáveis de ambiente").
- **Registro (§6):** 1 linha por decisão aprovada apontando para a seção da regra; ao atualizar, preserve o valor anterior em `antes:`.
- **Manutenção:** atualize caminhos/comandos no mesmo passo da mudança e proteja o arquivo com `CODEOWNERS`.
