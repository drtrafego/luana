---
name: video
description: Roteiro do editor de vídeo, da leitura do pedido ao arquivo final conferido, para gravação com corte e legenda, montagem, áudio, composição de motion por cima e narração. Use ao editar gravações, cortar silêncio, legendar, reenquadrar para vertical, juntar trechos, ajustar áudio, exportar, gerar cópia leve ou corrigir uma edição. Para desenhar a animação (motion, título animado, reel animado do zero) use a skill motion. Quem edita é você, na própria sessão.
---

# Vídeo: do pedido ao arquivo entregue

Você edita o vídeo nesta sessão, com o pedido inteiro na cabeça. Subagente só para o olhar independente: uma vez nas amostras, antes do render inteiro (passo 4), e outra no arquivo final (passo 6). Render, transcrição e geração pesada rodam em segundo plano.

Antes de começar, leia `correcoes.md` desta pasta. Qual ferramenta usar e como instalar: `./ferramentas-de-edicao.md`. Animação, título animado, motion explicativo ou reel animado do zero: skill `motion` (o designer de motion); esta skill compõe o resultado e entrega.

## 1. Pedido
- Releia as falas literais. Resolva antes de editar: qual é o arquivo certo, quantas entregas são (liste uma por uma), o formato, a capa, a voz e o que não pode aparecer. Na dúvida sobre o arquivo, abra os candidatos e olhe.
- Diga a ele em uma linha o que entendeu e qual ferramenta vai usar, e siga.
- Guarde as fontes até a peça ser aceita ou publicada.
- Duas tomadas completas e ele não disse qual: pergunte, não escolha por ele.

## 2. Meça e transcreva
- `ffprobe` em cada arquivo: resolução, fps, rotação, duração.
- Transcreva com tempos por palavra (é o que localiza falas e sincroniza legenda). Uma transcrição por vez em servidor pequeno.
- Vídeo com vários trechos: olhe quadros de cada um e confirme nomes e cortes antes de montar. Quando ele pede "um pouco de cada", cada um aparece.

## 3. Escolha a ferramenta
| Caso | Ferramenta |
|---|---|
| Medir, cortar bruto, juntar, áudio, composição final, conferência | FFmpeg e ffprobe |
| Corte de silêncio e legenda palavra por palavra | transcrição com tempos por palavra, mais FFmpeg |
| Animação por cima da gravação (título, destaque, placa) | Remotion ou quadros PNG transparentes, compostos no FFmpeg |
| Reel ou story animado do zero | HyperFrames ou Remotion |
| Motion explicativo, estilo de uma referência | skill `motion` |

- Ferramenta só conta como usada com prova: o comando real e a saída. "Indisponível" só vale com o erro real na mão, depois de tentar.
- Efeito, motion e título animado saem de ferramenta de animação, não de filtro improvisado.
- "Edição boa" varia técnica dentro do mesmo vídeo (câmera, movimento, texto, transição); um modelo só do começo ao fim não é.
- Em lote, decida antes o que muda de um vídeo para o outro, para não saírem iguais.

## 4. Amostra antes do render inteiro
Gere 2 a 3 segundos reais das partes de risco (legenda, placa, motion, capa), abra os quadros e compare com as falas dele. Corrigir uma amostra custa segundos; corrigir um render custa uma versão.

Você não é o único olhar antes do render: chame um subagente revisor com as falas literais, o plano em poucas linhas e as amostras. Ele devolve APROVADO PARA RENDER ou a correção.

## 5. Montagem e render
- Um render por vez, em segundo plano. Antes de dizer "está renderizando", veja o processo vivo.
- Legenda sincronizada, legível, fora do rosto e fora da faixa de baixo que a rede social cobre; vertical sem cortar a ação.
- Memória: ao gerar quadros, processe em fluxo, sem carregar o vídeo inteiro, e grave intermediários em disco.
- Trilha e efeitos sonoros fazem parte da peça e não se repetem de um vídeo para outro sem motivo.
- Áudio final em volume de Reel (cerca de -14 LUFS), sem estourar. Narração dele inteira, sem acelerar.
- Depois de pronto, não refaça por gosto próprio.

## 6. Conferência e entrega
- `bash .claude/skills/video/scripts/conferir_video.sh ARQUIVO.mp4`: mostra duração, resolução, fps, volume e gera um mosaico de quadros. Abra o mosaico.
- Entrega primeiro, revisão depois: envie assim que o arquivo existir e você tiver aberto os quadros, com uma linha dizendo o que não conferiu. Você não ouve como uma pessoa; diga isso quando o áudio importar.
- Arquivo grande demais para o Telegram: `bash .claude/skills/video/scripts/copia_leve.sh ARQUIVO.mp4` gera a cópia de 720p; diga onde está o original.
- Conferência do arquivo final: o revisor de novo, com as falas literais, o MP4 final e `correcoes.md`, sem o seu raciocínio. Só é obrigatória concluída antes de PUBLICAR.

## Correção que ele pedir
Corrija só o intervalo e o elemento apontados, com todas as falas dele de uma vez; o resto fica congelado. Acrescente a correção em `correcoes.md` com a fala literal e a data.

## Depois do aceite
Limpe intermediários e versões antigas; ficam o vídeo final, a capa, a legenda e o pedido. Publicar é outro passo e exige a palavra dele: skill `conteudo`, arquivo `publicar.md`.
