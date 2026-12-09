# Como montar uma skill do agente

Uma skill é uma pasta. Quem não programa consegue criar e corrigir: são arquivos de texto, mais um script quando algo se repete.

## A pasta

    .claude/skills/<nome>/
      SKILL.md          o mapa: curto, lido toda vez que a skill abre
      correcoes.md      o que o dono já corrigiu neste assunto
      <passo>.md        o detalhe de um passo ou de um tipo de trabalho
      scripts/          o que se repete e o que confere a entrega
      modelos/          a entrega que ele aprovou, para partir dela

Nome da pasta em minúsculas, com hífen, igual ao `name` do cabeçalho.

## O `SKILL.md` é um mapa, não um manual

    ---
    name: propostas
    description: Monta proposta comercial do começo ao PDF final. Use quando pedirem proposta, orçamento, "manda o valor para o cliente" ou ajuste numa proposta já enviada.
    ---

    # Propostas: do pedido ao PDF

    Duas ou três linhas: o que a skill entrega e quem executa.

    ## Sempre, antes de começar
    1. Leia `correcoes.md` desta pasta.
    2. Releia as falas literais do dono e conte as entregas.

    ## Os passos
    | Passo | Quando | Leia | O que não pode faltar |
    |---|---|---|---|
    | 1. Levantar dados | todo pedido | `./dados.md` | nome, escopo e prazo confirmados |
    | 2. Escrever | proposta nova | `./texto.md` | partir de `modelos/aprovada.md` |
    | 3. Conferir e entregar | antes de mostrar | `./entrega.md` | rodar `scripts/checar_proposta.py` |

    ## Correção que ele pedir
    Corrija só o que foi apontado. Na mesma hora, acrescente em `correcoes.md` a fala literal e a data.

As três camadas, que é o que mantém o agente leve mesmo com dezenas de skills:
1. **Sempre à vista:** só o `name` e a `description`. A `description` é o gatilho: diga o que a skill faz e quando usar, com as palavras que o dono usa.
2. **Lido quando a skill abre:** o `SKILL.md`. Mantenha abaixo de 8 mil caracteres. Passou disso, mova o detalhe para um arquivo do passo.
3. **Lido só quando o trabalho pede:** os arquivos de passo, citados entre crases e começando por `./`.

## O `correcoes.md`

    # Correções do dono: propostas

    - 2026-03-14 · "pdf é formato celular, não impressão" → proposta sai em página estreita, letra grande, uma coluna.

Uma linha por correção: data, fala literal entre aspas, o que muda. Correção nova sobre o mesmo ponto substitui a antiga.

## Scripts são ferramentas
- Código ou comando escrito pela segunda vez vira arquivo em `scripts/`, e o `SKILL.md` passa a dizer "rode `scripts/x.py`" em vez de explicar como se faz.
- Toda skill que entrega texto ou documento merece um conferidor (`scripts/checar_<coisa>.py`): recebe o arquivo, confere o que dá para conferir por regra (campos obrigatórios, tamanho, palavra proibida, contagem de itens) e responde COMPLETO ou a lista do que falta. Reprovou, a entrega não sai.
- Script sai com código 0 quando passa e diferente de 0 quando reprova.

## Dependências
Se a skill depende de outra skill, de uma ferramenta conectada ou de um programa instalado, escreva isso nela, com o nome exato.

## Depois de criar ou mexer
1. `python3 "${CLAUDE_PLUGIN_ROOT}/skills/aprender/scripts/avaliar_skills.py" <nome>` até sair sem ERRO.
2. Uma linha em `.claude/skills/REGISTRO.md` e o `git commit` (passo 7 do `SKILL.md` desta pasta).
3. Skill criada no meio da sessão pode só aparecer na lista depois que a sessão reabrir. Até lá, abra o `SKILL.md` dela pelo caminho.
