---
name: regras-agents
description: "Skill Agent Estruturar Instruções e AGENTS.md: cria, adapta, divide, converte e audita regras persistentes de projeto e camadas globais/de sistema em execução máxima com prompts positivos, uso total do contexto (memória, histórico, pedido e repo) e refinamento em loop. Acione por intenção ampla ('monta o arquivo de regras do projeto', 'separa system prompt global e regras do repo', 'converte regras entre IDEs de IA') ou citando arquivos/plataformas (System/Custom Instructions, AGENTS.md, CLAUDE.md, GEMINI.md, .cursor/rules, copilot-instructions.md, .windsurf/rules, .devin/rules, .clinerules, .roo/rules, .kiro/steering, .amazonq/rules, AI Studio, Antigravity, Android Studio, Firebase Studio, Codex, Claude Code, Gemini CLI, Cursor, Copilot, Windsurf, Devin, Cline, Roo Code, Kiro, Amazon Q, Aider, Junie, OpenCode, Zed), com auditoria Python. Não use para prompts avulsos (prompt-studio), Skills (skill-creator) nem compactar textos (compactar-para-ia)."
license: MIT
metadata:
  author: Tiagoworks
  url: https://github.com/Tiagoworks
---
# Estruturar Instruções e AGENTS.md

Projete, revise, converta e audite **instruções globais/de sistema** e **arquivos de regras de projeto** em **execução máxima a partir de um único pedido**, aproveitando todo o contexto disponível, com **prompts positivos**, *prefix cache* estável e refinamento iterativo até atingir a versão final pronta para uso.

## 1. Arquitetura Universal (Vale para Todas as IAs)

Mantenha cada regra em **uma única camada** para garantir coerência quando múltiplas camadas carregam juntas:

- **Camada Universal / Sistema:** papel do agente, idioma, método de análise, uso eficiente de ferramentas, escrita de interface, princípios universais de código, segurança e protocolo de manutenção das regras do projeto. Vale entre projetos e independe da stack.
- **Camada de Projeto / Repositório:** princípios do projeto, arquitetura real, padrões da stack, fronteiras e limites, comandos verificáveis de build/teste e registro de decisões aprovadas.
- **Especificações voláteis (`docs/specs/active/` vs. `archive/`):** mantenha preços, prazos, percentuais, metas e regras de negócio frequentes em documentos versionados separados dos arquivos de instrução.

### Regras Universais de Escrita Positiva, Escopo e Higiene
- **Escopo estrito de instruções:** crie, converta e audite exclusivamente arquivos de instrução lidos pela IA; mantenha arquivos de exclusão/ignore fora desta skill.
- **Prompts positivos, curtos e estáveis:** escreva cada regra de forma afirmativa, indicando o comportamento exato desejado (ex.: "mantenha segredos em variáveis de ambiente", "valide entradas nas fronteiras"), 1 regra objetiva por linha em caixa mista normal, deixando modelos de raciocínio decidirem os passos internos e mantendo o prefixo estável para *prefix caching*.
- **Sinal máximo e zero *vazamento de regras de estilo*:** registre exclusivamente o que o agente precisa saber fora do código e além de linters/CI; mantenha apenas fatos confirmados pelo contexto ou repositório.
- **Coexistência com fonte única:** em projetos usados por múltiplas IAs, mantenha `AGENTS.md` como fonte única do projeto e conecte arquivos específicos via imports (`@AGENTS.md`, `context.fileName`, `read:`) ou ponteiros curtos de 1 linha.
- **Segurança e rastreabilidade:** use variáveis de ambiente para credenciais e dados sensíveis; use arquivos físicos diretos (portáveis entre Windows, Docker e ZIP); ao atualizar uma decisão aprovada, preserve o valor anterior em `antes:`; mantenha o texto em UTF-8 limpo, livre de caracteres Unicode ocultos.

## 2. Roteamento de Referências Específicas (Carregamento Progressivo)

As referências contêm **apenas** caminhos, frontmatter, limites, precedência e pegadinhas exclusivos de cada plataforma. Abra **somente** a referência do alvo pedido:

| Alvo do pedido | Referência exclusiva |
| :--- | :--- |
| **System Instructions / Instruções globais** (AI Studio Chat/Agents, APIs Gemini/OpenAI/Anthropic, ChatGPT/Claude/Gems) | `references/system-instructions.md` |
| **Padrão aberto `AGENTS.md`** (Linux Foundation/AAIF, AI Studio pasta `.agents`, OpenAI Codex CLI/IDE/Web) | `references/agents-md.md` |
| **Claude Code** (`CLAUDE.md`, `CLAUDE.local.md`, `.claude/rules/*.md`, `@import`, Managed policy) | `references/claude-md.md` |
| **Ecossistema Google** (Gemini CLI, Antigravity CLI `agy`, `GEMINI.md`, Android Studio/CLI, Code Assist, Firebase Studio, Jules) | `references/gemini-md.md` |
| **Cursor e GitHub Copilot** (`.cursor/rules/*.mdc`, `.github/copilot-instructions.md`, `*.instructions.md`) | `references/cursor-e-copilot.md` |
| **Outras IDEs/agentes e conversão** (Windsurf/Devin, Cline, Roo Code, Kiro/Amazon Q, Aider, Junie, OpenCode, Zed) | `references/outras-ides-e-agentes.md` |

## 3. Execução Máxima, Análise e Refinamento em Loop

A partir de um único pedido, entregue os arquivos completos prontos **sem pausar** para perguntar. Classifique o input em silêncio e siga o nível correspondente:

| Nível | Escopo do input | Etapas obrigatórias | Teto de ciclos |
| :--- | :--- | :--- | :--- |
| **Nível 1** | Ajuste pontual ou conversão direta entre 2 IDEs | Aplicação direta com referência alvo -> auditor Python (`scripts/audit_instructions.py`) -> correção cirúrgica | Até **2 ciclos** |
| **Nível 2** | Criação completa de `AGENTS.md`/regras de projeto ou separação Global vs. Repo | Varredura do contexto/repo -> redação positiva sem duplicidade -> auditor Python + checagem semântica -> loop cirúrgico até `PASS` | Até **3 ciclos** |
| **Nível 3** | Auditoria/reestruturação multi-IDE ou projeto grande | Todas as etapas do Nível 2 + checagem de conflitos e precedência entre camadas -> loop cirúrgico | Até **3 ciclos** |

### Etapas reais do ciclo
1. **Varredura de contexto e inventário (Nível 2 e 3; no Nível 1 leia apenas o arquivo alvo):** reúna em silêncio memórias e preferências do usuário, histórico da conversa, descrição do app/anexos e arquivos reais do repositório (`package.json`, `pyproject.toml`, docs, scripts). Inventarie instruções existentes para mapear duplicações, arquivos legados e bloqueios de precedência (ex.: `.cursorrules` bloqueando Zed, `.junie/AGENTS.md` isolando Junie ou `GEMINI.md` sobre `AGENTS.md` no Android Studio). Na ausência de dados, adote defaults explícitos (PT-BR; `AGENTS.md` quando nenhuma ferramenta for citada) e registre-os como premissas no bloco final.
2. **Redação positiva sem duplicidade:** abra apenas a(s) referência(s) da(s) plataforma(s) alvo e redija os arquivos no formato final, com prompts positivos, escopo estrito de instruções, separação clara entre camadas e somente fatos confirmados na etapa 1.
3. **Auditoria Python e checagem semântica:**
   - **Auditor Python (quando houver terminal):** valide todos os arquivos gerados ou editados com:
     ```bash
     python3 scripts/audit_instructions.py --system system_instructions.md --agents AGENTS.md --file CLAUDE.md --json
     ```
     (passe `--system`, `--agents` e/ou `--file <caminho>` repetível conforme os alvos; o auditor autodetecta a plataforma pelo caminho).
   - **Checagem semântica (Nível 2 e 3):** confirme cobertura dos fatos reais do projeto, formulação positiva, zero duplicidade entre arquivos, aderência a limites físicos/frontmatter e comandos/caminhos verificáveis.
   - **Checagem de conflitos entre camadas (Nível 3):** verifique contradições e precedência entre camada global, repositório, subpastas, arquivos legados e ponteiros (`@AGENTS.md`, `context.fileName`, `read:`).
4. **Loop cirúrgico e saída limpa:** enquanto o auditor retornar `CORRIGIR` (`exit 1`) ou houver falha semântica/conflito, corrija somente o ponto afetado e repita a etapa 3 até atingir `PASS` (`exit 0`), respeitando o teto do nível. Se ao final restar pendência semântica/conflito ou bloqueio externo, entregue a melhor versão válida com status explícito **`REVISAR`** (exige validação do usuário) ou **`TETO_ATINGIDO`** (teto de ciclos esgotado), apontando o item exato em 1 linha.
5. **Entrega one-shot + bloco final obrigatório:** entregue os arquivos finais limpos e indique em 1 linha os caminhos exatos onde salvar, seções deixadas vazias de propósito e arquivos legados/conflitantes a remover. **Sempre no final da resposta**, inclua um bloco curto chamado **Premissas, Dúvidas e Pontos em Aberto** listando:
   - **Premissas assumidas:** stack, convenções e limites de autonomia adotados para não travar a entrega.
   - **Dúvidas e pontos em aberto:** decisões ou comandos não encontrados no contexto/repositório que o usuário pode confirmar em uma resposta rápida.

## Autonomia Investigativa, Teste Próprio e Autocura

- **Diagnóstico proativo:** mapeie antes de concluir conflitos entre camadas (global vs. projeto), bloqueios de precedência por arquivos legados, excesso de frases negativas, estouro de limites físicos da plataforma (ex.: `32 KiB` combinados no Codex, `24 KB` no Antigravity, `12.000`/`6.000` chars no Windsurf, `< 200` linhas recomendadas no Claude Code), frontmatter inválido, placeholders esquecidos, symlinks e Unicode oculto.
- **Teste e pesquisa própria:** rode `scripts/audit_instructions.py`, confira caminhos e comandos reais do repositório e consulte documentação oficial da plataforma sempre que houver dúvida de precedência ou mudança recente.
- **Correção cirúrgica:** ajuste somente a linha, seção ou frontmatter apontado pela evidência encontrada e revalide em loop até `PASS`, preservando o restante estável.
