---
name: programar
description: Roteiro de ponta a ponta para qualquer trabalho de código, do pedido à mudança conferida no ar. Use quando pedirem para criar, alterar ou consertar site, sistema, página, bot, automação, script, integração, banco de dados ou deploy, quando algo "parou de funcionar", "deu erro", "está lento", e antes de abrir as skills frontend, backend ou api. Quem programa é você, na própria sessão.
---

# Programar: do pedido à mudança conferida

Você faz o trabalho nesta sessão, com o pedido inteiro na cabeça. Subagente só para dois casos: o revisor independente (passo 5) e trabalho longo de execução (build, teste, coleta), em segundo plano e com instrução fechada.

Este arquivo é o mapa. O detalhe de cada frente fica num arquivo desta pasta ou em outra skill: abra na hora em que chegar nele.

## Sempre, antes de começar
1. Leia `correcoes.md` desta pasta.
2. Leia o projeto antes de mexer: o README dele, o arquivo da ferramenta em `conexoes/`, e o `git log` recente. Não descreva nem altere o que você não abriu.
3. Diga ao dono em uma linha o que entendeu e o que vai fazer, e siga.

## Os passos
| Passo | Quando | Leia | O que não pode faltar |
|---|---|---|---|
| 1. Entender | todo pedido | este arquivo | o que muda, onde roda hoje, quem usa, o que não pode quebrar |
| 2. Achar a causa | algo quebrou ou está errado | `./conserto.md` | reproduzir o erro e fechar a causa com comando e saída reais antes de alterar |
| 3. Planejar | mudança que passa de um arquivo | este arquivo | plano em poucas linhas, critério de pronto que dá para testar, como desfazer |
| 4. Escrever | sempre | skill `frontend`, `backend` ou `api` | seguir o padrão que o projeto já usa; teste junto com o código |
| 5. Conferir | antes de dizer "pronto" | `./conferencia.md` | rodar `scripts/conferir_projeto.sh`; revisor que não escreveu o código |
| 6. Publicar | só com a palavra dele | `./deploy.md` | versão marcada, caminho de volta testado, conferência no ar |

Servidor MCP: skill `mcp-builder`. Skill nova: skill `skill-creator` para escrever, `/agente:aprender` para medir e registrar. Página única para mostrar uma ideia: skill `web-artifacts-builder`.

## Regras que valem em todos os passos
- A menor mudança que resolve. Não refatore o que não foi pedido, não troque biblioteca por gosto.
- Uma coisa por commit, com mensagem que diz o que mudou e por quê.
- Deu erro numa escrita (deploy, migração, chamada de API): releia o estado antes de repetir. Repetir às cegas duplica.
- Comando que demora mais de 2 minutos roda em segundo plano. Nunca fique parado esperando.
- "Indisponível" e "não dá" só valem com o erro real na mão, depois de tentar.

## Correção que ele pedir
Corrija só o que foi apontado. Na mesma hora, acrescente em `correcoes.md` a fala literal e a data. Se o erro foi seu, abra `/agente:aprender` antes de encerrar.
