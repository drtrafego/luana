# Pacote para o dono gravar

Vale para Reel narrado e para ele em cena. Roteiro curto demais ou sem gancho é o erro mais comum.

Cada peça vai completa, nesta ordem e com estes rótulos:

- `REEL <id>`: dia, hora e a palavra do CTA.
- `GANCHO 1` (pelo problema), `GANCHO 2` (pelo resultado), `GANCHO 3` (quebra de expectativa): cada um com a primeira frase falada e o que aparece na tela nos 3 primeiros segundos.
- `GANCHO ESCOLHIDO`: qual e o porquê em uma linha.
- `ROTEIRO`: o texto inteiro para ler, começando pelo gancho escolhido, com problema, prova, virada e resultado. Não corte conteúdo para caber num tempo fixo: o tamanho é o que a história pede.
- `NA TELA`: cena a cena, o que aparece enquanto ele fala.
- `FECHO E CTA`: a frase final com a palavra.
- `DURAÇÃO`: estimativa.
- `LEGENDA`: pronta para postar.
- `DIRECT`: a mensagem que a pessoa recebe ao responder ao CTA.
- `TÓPICOS`: o resumo em pontos, para quem prefere falar de improviso. É um extra, nunca o lugar do roteiro.

Antes de enviar: grave o pacote em `.txt` e rode `python3 .claude/skills/conteudo/scripts/checar_roteiro.py <arquivo>`. Só envie com COMPLETO. Vai em arquivo, não em mensagem solta.
