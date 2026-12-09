# Perfis de agente

Cada perfil é um bloco de função para o `CLAUDE.md` (`PERFIL.md`), um conjunto de
skills próprias (`skills/`) e a lista das skills da Anthropic que ele recebe
(`anthropic.txt`, tiradas de `anthropic/`). O `instalar.sh` e o `/agente:setup`
perguntam qual perfil montar e copiam tudo para `<pasta do agente>/.claude/skills/`.

| Pasta | Agente |
|---|---|
| `programador/` | programação e todas as ramificações: frontend, backend, API, banco, deploy, MCP, skills |
| `conteudo/` | conteúdo e marketing: pauta, roteiro, peça, edição de vídeo, design de motion, arte, tráfego pago |
| `anthropic/` | cópia fiel das skills da Anthropic usadas pelos perfis (origem e licença em `ORIGEM.md`) |

O manual está na Parte 4.6 do README da raiz. Para criar um perfil novo, copie a
estrutura de uma pasta e escreva as skills no formato de
`skills/aprender/modelo-de-skill.md`.
