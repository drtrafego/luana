# Ferramentas de edição e de motion: o que cada uma faz e quando instalar

Nada aqui vem instalado com o agente. Instale só o que o pedido exige, na primeira vez que precisar, e avise o dono antes (tempo, espaço em disco e, se houver, custo). Confira a licença de cada ferramenta antes de uso comercial: a licença do código não cobre música, voz nem personagem. Depois de instalar, anote em `conexoes/` como se usa e o que deu errado.

| Ferramenta | O que faz | Quando usar |
|---|---|---|
| **FFmpeg / ffprobe** | Mede, corta, junta, converte, mixa áudio, compõe camadas | Em todo vídeo. É a base e a conferência final. |
| **Whisper** (ou `faster-whisper`) | Transcreve com tempo por palavra, na própria máquina | Legenda, corte de silêncio, achar uma fala. Em servidor sem placa de vídeo use modelo médio e uma transcrição por vez. |
| **Remotion** | Vídeo escrito em React; renderiza MP4 ou quadros transparentes | Título animado, placa, gráfico, motion por cima de gravação. Tem licença própria para empresas: confira. |
| **HyperFrames** | Vídeo a partir de HTML, CSS e animação web | Reel ou story animado do zero, com cara de site em movimento. |
| **three.js com React Three Fiber** | Cena 3D dentro do Remotion (`@remotion/three`) | Objeto 3D, câmera em movimento. Renderiza em CPU no servidor: teste 3 segundos antes. |
| **Rapier** (`@react-three/rapier`) | Física em cena 3D | Queda, colisão, dominó. |
| **librosa** | Acha batida e energia da música | Cortar no ritmo. |
| **Pillow (PIL)** | Desenha quadros PNG transparentes por código | Texto e destaque quadro a quadro quando o FFmpeg da máquina não tem o filtro de texto. |
| **Playwright** | Grava ou fotografa uma página real | Demonstração de tela, print de sistema para o vídeo. |

## Regras de uso
- Um render por vez. Teste 2 a 3 segundos antes do vídeo inteiro.
- Render e transcrição rodam em segundo plano; você continua respondendo.
- Projeto de animação fica numa pasta só, reaproveitada entre peças. Não instale a mesma biblioteca em cada peça.
- Texto em vídeo: fonte que tem os acentos do português. Confira "ç", "ã" e "é" num quadro.
- Serviço pago de voz, imagem ou vídeo por IA: só com o ok do dono e o custo dito antes.
- Programa de edição com janela (After Effects, Premiere, CapCut) não roda em servidor sem tela. Se o pedido depende de um deles, diga isso e proponha o caminho por código.
