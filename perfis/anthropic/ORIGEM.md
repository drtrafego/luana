# Skills da Anthropic

Cópia fiel, sem alteração, de https://github.com/anthropics/skills (commit `c82f95b`).
Cada pasta traz o seu `LICENSE.txt` (Apache 2.0). Avisos de terceiros em
`THIRD_PARTY_NOTICES.md`. Para atualizar, copie de novo a pasta da skill a partir
do repositório de origem; não edite à mão.

| Skill | Para quê | Perfil que recebe |
|---|---|---|
| `frontend-design` | Direção visual de interface: paleta, tipografia e layout que não parecem modelo pronto | programador |
| `webapp-testing` | Abrir a aplicação num navegador (Playwright), tirar print, ler o console | programador |
| `mcp-builder` | Construir servidor MCP em Python ou TypeScript | programador |
| `web-artifacts-builder` | Página única em React, Tailwind e shadcn/ui empacotada num HTML | programador |
| `skill-creator` | Criar skill do zero e medir se ela melhora o resultado | os dois |
| `canvas-design` | Arte estática em PNG e PDF (cartaz, capa, peça gráfica) | conteúdo |
| `theme-factory` | Temas prontos de cor e fonte para aplicar em peças | conteúdo |

Ficaram de fora, de propósito: `docx`, `pdf`, `pptx` e `xlsx` (o Claude Code já
instala pelo marketplace oficial: `/plugin marketplace add anthropics/skills` e
depois `/plugin install document-skills@anthropic-agent-skills`) e `claude-api`
(já vem embutida no Claude Code).

**Um cuidado com a `skill-creator`:** os scripts `run_eval.py` e
`improve_description.py` dela abrem outra sessão do `claude` por baixo. Num
agente que vive com o Telegram ligado isso derruba o canal (README, 11.3.1).
Use o texto dela para escrever a skill e, para medir o gatilho, use
`/agente:aprender` (`avaliar_gatilho.py`), que não abre sessão nenhuma.
