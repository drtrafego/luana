# Conteúdo, passo 4: produção

- Vídeo: siga a skill `video`. Arte estática: skill `canvas-design`. Se ele pediu um estilo, a peça sai nele.
- Trabalho de mais de 2 minutos (render, geração de imagem, transcrição) roda em segundo plano. Um render por vez.
- Guarde na pasta da peça o inventário de mídia: de onde veio cada imagem, vídeo, música, efeito e voz, e com que direito. Licença de código não cobre música nem voz. Trilha e efeitos não se repetem de uma peça para outra sem motivo.
- Nunca troque para API ou serviço pago sem ele saber; diga o custo antes. Chave de rede social não entra em prompt de subagente.
- Antes de mostrar, rode `scripts/checar_peca.py` (comando no `SKILL.md`). Ele confere começo e fim da legenda, travessão, a palavra do CTA e as expressões de `proibidos.txt`.
- Uma pasta por peça, com data no nome (`entregas/AAAA-MM-DD_<nome>/`). Versão aprovada ou publicada não é sobrescrita.

## Armadilhas que já custaram caro
1. Estilo não se adivinha. Se ele citou uma peça como referência, abra a peça e descreva o que ela tem antes de gerar. Uma referência de rosto só; se o resultado parecer foto quando devia ser desenho, está errado.
2. Foto de pessoa real: só com autorização dela, nunca foto com criança.
3. Dado de cliente em tela: só tampe quando ele pedir, e só e-mail, telefone e documento. A tela inteira borrada tira a prova do vídeo.
4. Não invente número, retenção, venda ou ganho de tempo, e não atribua a uma ferramenta um resultado feito de outro jeito.
5. Texto dentro de imagem gerada por IA sai errado com frequência: confira letra por letra ou componha o texto por código por cima.
