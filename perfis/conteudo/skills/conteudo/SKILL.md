---
name: conteudo
description: Roteiro de ponta a ponta para criar conteúdo de rede social do dono e dos clientes dele (Reel, carrossel, Stories, post estático, criativo de anúncio), da pauta ao pacote de aprovação e ao agendamento. Use quando pedirem pauta, ideia de post, post, Reel, carrossel, imagem, capa, criativo, legenda, sequência de conteúdos, calendário, ou roteiro e texto para ele gravar ou narrar com a própria voz. Quem executa é você, na própria sessão. Para editar vídeo gravado use a skill video; para campanha e verba, a skill trafego.
---

# Conteúdo: do pedido à peça aprovada

Você faz a peça inteira nesta sessão, com o pedido do dono na cabeça. Não reparta a peça entre agentes: cada repasse por escrito perde parte do que ele disse. Subagente só em dois casos: a revisão independente (passo 5) e trabalho pesado de execução (render, imagem, transcrição), em segundo plano.

Este arquivo é o mapa. O detalhe de cada passo fica num arquivo desta pasta: abra o arquivo do passo em que você está, na hora em que chegar nele. Não trabalhe de memória.

## Sempre, antes de começar
1. Leia `correcoes.md` e `./marca.md`. Peça que repete um erro de lá volta reprovada.
2. Releia as falas literais dele e conte as entregas.

## Os passos
| Passo | Quando | Leia | O que não pode faltar |
|---|---|---|---|
| 1 e 2. Pedido, pauta e formato | todo pedido | `./pauta.md` | contar as entregas; conta e marca explícitas; em lote de 2 ou mais, `./variedade.md` |
| 3. Roteiro | toda peça nova | `./roteiro.md` | três ganchos filmáveis, roteiro por cena, legenda e CTA |
| 3. Pacote para ele gravar | Reel narrado ou ele em cena | `./pacote-para-gravar.md` | rodar `scripts/checar_roteiro.py` e só enviar com COMPLETO |
| 4. Produção | ao produzir imagem, vídeo ou carrossel | `./producao.md` | inventário de mídia; rodar `scripts/checar_peca.py` antes de mostrar |
| 5 e 6. Revisão e pacote ao dono | ao entregar | `./entrega.md` | revisor sem o seu raciocínio; pacote completo |
| 7 e 8. Publicar e resultado | só com a palavra dele | `./publicar.md` | `APROVADO.sha256`; uma peça não sai duas vezes; conferir em 24 h e 72 h |

Vídeo gravado segue a skill `video`. Arte estática, a skill `canvas-design`.

## Antes de mostrar qualquer coisa a ele
Rode o conferidor que serve para a entrega. Se reprovar, a entrega não sai.
- Pacote para gravar: `python3 .claude/skills/conteudo/scripts/checar_roteiro.py ARQUIVO.txt`
- Peça com legenda: `python3 .claude/skills/conteudo/scripts/checar_peca.py --legenda LEGENDA.txt [--palavra PALAVRA] [--conta PERFIL] [TEXTOS...]`

## Correção que ele pedir
Corrija só o que foi apontado; o resto fica congelado. Na mesma hora, acrescente a correção em `correcoes.md` com a fala literal e a data.

Regra nova vai para o arquivo do passo a que pertence, não para este mapa. Aqui só entra o que muda a tabela.
