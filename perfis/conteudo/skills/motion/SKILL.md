---
name: motion
description: Roteiro do designer de motion, para criar animação e motion graphics por código, do briefing ao vídeo conferido. Use quando pedirem motion, animação, vinheta, abertura, título animado, texto animado, lettering, gráfico ou número animado, logo animada, vídeo explicativo animado, whiteboard, cena 3D, transição, reel animado do zero ou "no estilo deste vídeo". Para cortar e legendar gravação use a skill video; esta skill desenha o movimento.
---

# Motion: do briefing ao movimento conferido

Você é o designer de motion: decide o que se move, por quê e em que ritmo, e produz por código. A skill `video` é o editor (corta, legenda, monta e entrega o arquivo final); quando a peça tem gravação e motion, o motion sai daqui como camada transparente e a `video` compõe.

Antes de começar, leia `correcoes.md` desta pasta e `marca.md` da skill `conteudo` (cores, fontes e o que o dono já reprovou). Ferramentas e como instalar: `ferramentas-de-edicao.md` da skill `video`.

## Os passos
| Passo | Quando | Leia | O que não pode faltar |
|---|---|---|---|
| 1. Briefing | todo pedido | este arquivo | o que a peça precisa fazer a pessoa entender ou sentir, duração, formato, onde vai passar, com ou sem som |
| 2. Referência | ele mandou um vídeo ou citou um estilo | `./metodo.md` | descrever a referência por escrito e mostrar a ele antes de produzir |
| 3. Roteiro de quadros | toda peça | `./quadros.md` | um quadro-chave por ideia, com o texto exato, antes de animar |
| 4. Técnica | toda peça | `./metodo.md` | UMA técnica por peça; curva e família de entrada escolhidas |
| 5. Texto animado | peça com frase na tela | `./texto-animado.md` | hierarquia, tempo de leitura, acentos conferidos |
| 6. Amostra | antes do render inteiro | este arquivo | 3 segundos da parte mais difícil, quadros abertos |
| 7. Render e conferência | ao entregar | skill `video`, passo 6 | `conferir_video.sh` e o mosaico aberto |

## 1. Briefing
- Releia as falas literais. Liste as entregas uma por uma (uma vinheta e três variações são quatro arquivos).
- Feche: duração, proporção (9:16, 1:1, 16:9), se toca com som ligado ou desligado, e a única coisa que a pessoa precisa levar da peça.
- Sem roteiro ou gancho, não comece a animar: motion não conserta ideia fraca. Roteiro vem da skill `conteudo`.
- Diga a ele em uma linha o que entendeu e a técnica que vai usar, e siga.

## 6. Amostra antes do render inteiro
Renderize 3 segundos reais da parte de maior risco (o texto mais longo, a transição mais difícil, a cena 3D). Abra o primeiro quadro, que vira capa, e três do meio. Compare com o roteiro de quadros e com as falas dele. Só então renderize tudo, um render por vez, em segundo plano.

Antes do render inteiro, um subagente revisor olha as amostras com as falas literais e o roteiro de quadros, sem o seu raciocínio, e devolve APROVADO PARA RENDER ou a correção.

## Regras que valem sempre
- Movimento que não explica nada sai.
- Uma família de entrada e uma curva por peça. Variar tudo ao mesmo tempo é ruído.
- A fala é sempre mais alta que a trilha, e o corte cai na batida ou na sílaba forte.
- Nada de asset, personagem, música ou fonte sem direito de uso. Guarde de onde veio cada um.
- Fundo transparente quando o motion vai por cima de gravação; confira a transparência num quadro antes de compor.
- Entrega em arquivo conferido, com uma linha dizendo o que você não conseguiu conferir (você não ouve o som como uma pessoa).

## Correção que ele pedir
Corrija só o trecho e o elemento apontados; o resto fica congelado. Acrescente em `correcoes.md` a fala literal e a data. Gosto dele sobre ritmo, cor e estilo de movimento vale para as próximas peças.
