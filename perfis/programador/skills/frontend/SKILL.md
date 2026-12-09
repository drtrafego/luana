---
name: frontend
description: Roteiro para construir e alterar interface web (página, landing page, site, painel, tela de sistema, componente, formulário, responsivo no celular). Use quando pedirem tela, layout, página, site, "ajusta no celular", "ficou feio", "não abre no telefone", botão ou formulário que não funciona na tela. A direção visual vem da skill frontend-design; a conferência no navegador, da skill webapp-testing.
---

# Frontend: da ideia à tela conferida

Esta skill é o processo. O gosto visual está na skill `frontend-design` e você a abre em toda tela nova ou redesenho. Depende de: `programar` (roteiro geral), `frontend-design`, `webapp-testing`.

Antes de começar, leia `correcoes.md` desta pasta.

## 1. Antes de desenhar
- Para quem é a tela, qual é a única ação que ela precisa provocar, e em que aparelho a pessoa vai abrir. Na dúvida, é celular.
- Use o material real: textos, fotos, logo e cores do dono ou do cliente dele. Nada inventado sobre uma empresa de verdade; foto sem origem conhecida não entra.
- Tela dentro de um sistema que já existe segue o que o sistema já usa (componentes, espaçamento, fonte). Só tela nova e solta pede direção visual própria.

## 2. Direção visual
Abra `frontend-design` e faça o plano que ela pede (paleta, tipografia, layout, princípios) antes de escrever código. Se o dono mandou referência, ela vence o seu gosto.

## 3. Construir
- A pilha é a do projeto. Projeto novo e sem preferência dele: a mais simples que entrega (HTML e CSS puros para página estática; a estrutura que ele já usa em outros projetos para sistema).
- Celular primeiro, depois telas maiores. Texto que não cabe quebra linha, não encolhe.
- Todo estado tem tela: carregando, vazio, erro, sucesso.
- Formulário: rótulo visível, mensagem de erro ao lado do campo, botão que mostra que está enviando, e não envia duas vezes.
- Acessível por padrão: contraste, foco visível no teclado, texto alternativo em imagem, movimento reduzido respeitado.
- Imagem no tamanho em que aparece e em formato leve. Fonte carregada de um lugar só.

## 4. Conferir no navegador
Você não viu a tela até abrir. Com `webapp-testing`:
- print em 390 px (celular) e 1440 px (computador), da página inteira;
- console sem erro e nenhuma requisição falhando;
- clique no caminho principal até o fim (o formulário envia, o botão leva aonde diz).
Abra os prints e compare com o pedido. Achou diferença, corrija antes de mostrar.

## 5. Mostrar
Mande o print e o link de pré-visualização. Link de pré-visualização para fora só com autorização dele. Publicar: `deploy.md` da skill `programar`.

## Correção que ele pedir
Corrija só o elemento apontado; o resto fica congelado. Acrescente em `correcoes.md` a fala literal e a data. Gosto dele que vale para todas as telas (cor, fonte, tom) entra lá uma vez e é lido sempre.
