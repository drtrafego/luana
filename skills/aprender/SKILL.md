---
name: aprender
description: Transforma erro, correção e retrabalho em melhoria permanente das skills do agente, para o mesmo erro não se repetir. Use sempre que o dono corrigir ou cobrar algo ("não era isso", "já falei", "de novo", "cadê", "faltou"), quando um revisor reprovar, quando algo falhar e precisar ser refeito, quando você escrever pela segunda vez o mesmo código ou comando, ao fazer pela terceira vez um tipo de trabalho que ainda não tem skill, e ao fechar toda tarefa que teve tropeço. Também quando ele pedir "cria uma skill", "aprende isso" ou "avalia as skills".
---

# Aprender: do erro à skill melhorada

O objetivo é um só: na próxima vez, quem abrir a skill do assunto acerta de primeira. Aprender é mudar um arquivo de skill; prometer "vou lembrar" não conta. Leva poucos minutos e não atrasa a entrega: primeiro conserte o que o dono pediu, depois grave o aprendizado, antes de dar a tarefa por encerrada.

As skills do agente moram em `.claude/skills/<nome>/` dentro da pasta do agente. O Claude Code enxerga essa pasta sozinho: o `name` e a `description` de cada skill ficam sempre à vista, o resto só é lido quando o trabalho pede. Como montar uma skill nesse formato: leia `./modelo-de-skill.md`. De onde vem o desenho: `./referencia-palestra.md`.

## 1. O que aconteceu
Escreva em uma frase o que saiu errado e a causa de verdade. Se foi correção do dono, copie a fala literal dele (áudio: a transcrição). Pergunte-se: o que precisava estar escrito, e onde, para eu ter acertado de primeira?

## 2. Onde gravar

| O que foi | Onde entra |
|---|---|
| Gosto, preferência ou regra dele sobre um assunto | `correcoes.md` da skill do assunto: data, fala literal, o que muda. Se a skill não tem o arquivo, crie. |
| Passo que faltava, estava errado ou fora de ordem | Corrija o arquivo do passo, ou o `SKILL.md`, no ponto exato. |
| Código ou comando que você escreveu pela segunda vez | Salve em `scripts/` da skill, teste, e cite no `SKILL.md` quando usar. Da próxima vez só rode. |
| Modelo que ele aprovou (relatório, proposta, peça) | Salve como modelo dentro da skill e mande partir dele. |
| Como se conecta numa ferramenta, e o que já deu errado nela | O arquivo da ferramenta em `conexoes/`. O valor da credencial, nunca. |
| Regra que vale para tudo, não para um assunto | A memória do agente (`memoria/`), pelas três travas de escrita. |
| Terceira vez no mesmo tipo de trabalho sem skill | Crie a skill seguindo `./modelo-de-skill.md`. |

## 3. Gravar bem
- Antes de acrescentar, leia o que já existe. Se já há linha sobre o assunto, reescreva essa linha; não empilhe duas regras parecidas.
- Regra nova que contradiz uma antiga: a fala mais recente dele vence e a antiga sai.
- Escreva como instrução para quem nunca viu o caso: o que fazer e o porquê em uma linha. Sem história do dia.
- Se a regra já estava escrita e mesmo assim você errou, não escreva de novo: descubra por que não foi lida (lugar errado, skill longa, gatilho fraco na `description`) e conserte isso.
- Mantenha a skill curta. Entrou regra, veja se alguma ficou velha e apague.
- Separe o que é do assunto do que é jeito de trabalhar. "Proposta sai em formato de celular" é do assunto e vai para a skill. "Contei errado as entregas" ou "afirmei sem conferir" vale para qualquer trabalho e vai para a memória.

## 4. Prove que a mudança funciona antes de gravar
Regra escrita e não testada é palpite. Quando a entrega que deu errado é texto ou documento (roteiro, legenda, contrato, proposta, relatório):
1. Refaça essa mesma entrega seguindo a skill já com a regra nova.
2. Passe no conferidor da skill (`scripts/checar_*.py`), se houver, e compare com a versão reprovada: o erro apontado sumiu? Apareceu outro?
3. Passou: grave. Não passou: a regra está mal escrita ou no lugar errado; reescreva e teste de novo, no máximo duas vezes.
4. Se o erro é do tipo que um script pega (campo faltando, tamanho, palavra proibida), acrescente a checagem ao conferidor. Regra que o script confere não depende de ninguém lembrar.

Não refaça para testar o que custa caro ou age no mundo: vídeo, imagem gerada, publicação, campanha, mensagem a cliente. Nesses casos grave a regra e confira na próxima entrega real.

## 5. Avaliar a skill depois de mexer
Rode, a partir da pasta do agente:

    python3 "${CLAUDE_PLUGIN_ROOT}/skills/aprender/scripts/avaliar_skills.py" <nome-da-skill>

Ele confere o cabeçalho, o tamanho do `SKILL.md`, se os arquivos citados existem, se os scripts abrem sem erro e quantas vezes a skill foi aberta nos últimos dias. Com ERRO, conserte antes de seguir. Duas coisas você ainda confere à mão: o gatilho dispara no pedido que causou o erro, e a saída sai no formato esperado.

Se o problema foi a skill não ter sido aberta quando devia: acrescente a fala dele em `.claude/skills/casos-gatilho.tsv` (uma linha: a fala, um TAB, o nome da skill esperada), corrija a `description` com as palavras que ele usa e meça:

    python3 "${CLAUDE_PLUGIN_ROOT}/skills/aprender/scripts/avaliar_gatilho.py" --prompt
    python3 "${CLAUDE_PLUGIN_ROOT}/skills/aprender/scripts/avaliar_gatilho.py" --conferir resposta.json

O `--prompt` gera a pergunta para um ajudante (subagente no modelo barato) responder só com o JSON; o `--conferir` dá a nota. Guarde a nota no registro para comparar na próxima.

## 6. O que você não muda sozinho
- Parada de aprovação, trava de segurança e regra de "só com a palavra dele": não afrouxe nem remova. Se parecer errada, leve a ele.
- Não transforme um caso isolado em regra geral. Uma vez é caso; a fala dele ou a repetição é regra.
- Nada de segredo nem dado de cliente dentro de skill.

## 7. Registrar a versão
- Acrescente uma linha em `.claude/skills/REGISTRO.md`: data, skill alterada, o que mudou e por quê.
- Grave a versão, só nesta máquina (nada é enviado para lugar nenhum):

      cd .claude/skills && { [ -d .git ] || git init -q; } && git add -A && git commit -q -m "<skill>: <o que mudou>"

  É o que permite ver o que mudou (`git log -p <skill>`) e desfazer (`git revert`).
- Ao dono, no máximo uma linha junto da entrega ("Aprendi: ... Gravei na skill ..."). Sem relatório. Se ele disser que não quer esse aviso, só registre.

## Revisão semanal
Quando ele pedir, ou na primeira tarefa da semana: leia o `REGISTRO.md` dos últimos 7 dias e rode `avaliar_skills.py` sem argumentos. Erro que voltou depois de gravado mostra que o lugar ou a redação estava ruim: conserte a skill, não acrescente outra linha. Skill que ninguém abriu em semanas: mostre a lista a ele e pergunte se sai.
