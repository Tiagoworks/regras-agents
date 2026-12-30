# Estruturar Instruções e AGENTS.md

Skill em português para criar, organizar, adaptar, converter e revisar **arquivos permanentes de regras de projeto** (`AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `.cursor/rules/*.mdc`, `copilot-instructions.md`, Windsurf, Devin, Cline, Roo Code, Kiro, Antigravity CLI, Aider, Junie, OpenCode e Zed) e **instruções fixas de sistema** (System Instructions / Custom Instructions) usadas em assistentes, APIs e ferramentas de código.

## Para que serve (e para que não serve)

- **Use para:** montar ou organizar os arquivos fixos que uma IA lê automaticamente toda vez que abre seu projeto ou ambiente (padrões do repositório, arquitetura, comandos de teste, limites de segurança e regras gerais de comportamento).
- **Não use para:** criar prompts avulsos de conversa, comandos pontuais para chat, textos de tarefas únicas ou prompts de imagem/vídeo. Ela atua apenas na camada permanente de configuração da IA.

## O que esta skill entrega

- **Regras diretas e claras:** escreve cada orientação dizendo exatamente como a IA deve agir, sem textos longos, rodeios ou regras repetidas entre arquivos.
- **Uso completo do contexto real:** lê o que já existe no projeto, na conversa e nas suas preferências antes de escrever, identificando arquivos antigos ou regras que entram em conflito.
- **Compacta com carregamento progressivo:** foi otimizada para manter apenas o essencial no `SKILL.md` e abrir os detalhes de cada ferramenta sob demanda, sem encher a janela de contexto.
- **Revisão automática (`scripts/audit_instructions.py`):** checa tamanho máximo por plataforma, cabeçalhos YAML, segredos expostos, marcadores esquecidos, caracteres invisíveis, tom/negações excessivas e arquivos fora do escopo antes da entrega final.

## Estrutura de arquivos

```text
regras-agents/
├── SKILL.md
├── README.md
├── LICENSE
├── references/
│   ├── system-instructions.md
│   ├── agents-md.md
│   ├── claude-md.md
│   ├── gemini-md.md
│   ├── cursor-e-copilot.md
│   └── outras-ides-e-agentes.md
└── scripts/
    └── audit_instructions.py
```

## Comando de revisão

```bash
python3 scripts/audit_instructions.py --system system_instructions.md --agents AGENTS.md --file CLAUDE.md --json
```

## Licença

MIT (`LICENSE`).
