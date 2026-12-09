---
name: api
description: Roteiro para criar uma API e para integrar com a API de outro serviço (pagamento, mensageria, CRM, anúncios, planilha, modelo de IA), incluindo webhook, autenticação, limite de uso e documentação. Use quando pedirem integração, "conecta com", "puxa os dados de", endpoint, rota, webhook, token, "a API devolveu erro", "parou de sincronizar" ou automação entre dois sistemas. Para servidor MCP use mcp-builder.
---

# API: criar e integrar

Depende de `programar` e `backend`. Antes de começar, leia `correcoes.md` desta pasta e o arquivo da ferramenta em `conexoes/` (se não existe, você cria ao terminar). Integração com a API do Claude: use a skill `claude-api`, que já vem no Claude Code.

## A. Integrar com a API de outro serviço
1. **Leia a documentação oficial da versão atual** antes de escrever. Não escreva de memória: nome de campo e limite mudam.
2. **Credencial:** o dono cria e guarda; você recebe o nome da variável e o caminho do arquivo, nunca cola valor em código, skill, memória ou mensagem. Use o menor escopo que resolve e chave de teste enquanto houver.
3. **Uma chamada de leitura primeiro**, e leia a resposta inteira. Só então escreva o resto.
4. **Escrita age no mundo.** Criar cobrança, enviar mensagem, ligar anúncio, apagar registro: só com a palavra dele para aquele efeito. Crie pausado ou em rascunho quando o serviço permitir.
5. **Depois de escrever, leia de volta.** O `id` devolvido não prova que o objeto ficou como você queria: confira valor, moeda, destinatário e estado.
6. **Erro no meio:** releia o estado antes de tentar de novo. Tentativa às cegas duplica cobrança e mensagem.
7. **Limite de uso:** respeite o cabeçalho de limite, espere e tente com intervalo crescente, e pare depois de poucas tentativas. Paginação até o fim, sem tratar página que falta como zero.
8. **Webhook recebido:** confira a assinatura, responda rápido e processe depois, e aceite a mesma entrega duas vezes sem duplicar.
9. **Cada cliente isolado:** token de um não lê conta de outro, mesmo que a chave permita.

## B. Criar uma API
- Comece pelo contrato: rotas, o que entra, o que sai, os erros. Mostre a ele em linguagem simples antes de programar.
- Nomes no plural e previsíveis, verbos do HTTP com o sentido certo, códigos de resposta honestos (não devolva 200 com erro dentro).
- Erro com formato fixo: código, mensagem curta, o campo que falhou.
- Autenticação em toda rota que não é pública, limite de uso por chave, e versão no caminho desde o primeiro dia.
- Lista sempre paginada e com tamanho máximo.
- Mudança que quebra quem já usa é versão nova, não edição da antiga.
- Documentação gerada do código ou escrita junto: um exemplo de chamada e de resposta por rota.

## Conferir
Chame de fora, como o consumidor chamaria: caminho feliz, sem credencial, com credencial de outro cliente, com dado inválido e a mesma chamada duas vezes. `conferencia.md` da skill `programar` para o resto.

## Ao terminar
Grave ou atualize o arquivo da ferramenta em `conexoes/`: o que é, como conecta, onde mora a credencial (o nome, nunca o valor) e o que já deu errado ali.

## Correção que ele pedir
Corrija só o apontado e acrescente em `correcoes.md` a fala literal e a data.
