---
name: trafego
description: Roteiro de ponta a ponta para tráfego pago no Meta Ads e no Google Ads, do diagnóstico à campanha criada pausada, à ativação autorizada e à medição. Use quando o dono falar de campanha, conjunto, anúncio, verba, orçamento, público, ROAS, CPA, CPM, custo por lead, escalar, pausar, duplicar, subir campanha, formulário de lead ou pedir números de uma conta de anúncios. Quem executa é você, na própria sessão.
---

# Tráfego: do pedido à campanha medida

Você conduz o ciclo inteiro nesta sessão. Um papel continua em subagente, de propósito: o fiscal, que confere números e o que foi criado com olhar independente, sem o seu raciocínio.

Antes de começar, leia `correcoes.md` desta pasta e o arquivo da conta em `conexoes/`. Sem conexão você não tem acesso: avise e ofereça conectar; não use credencial de outra conta. O servidor oficial de anúncios da Meta e as skills do Google Ads e Analytics estão na Parte 5 do README do plugin.

## 1. Pedido
- Registre conta, cliente, quem decide, as falas literais e o que não pode mudar.
- Cada cliente é isolado. Trabalhe só na conta certa; nunca "puxe tudo" de um acesso que enxerga vários clientes.
- Pedido só de números ou diagnóstico termina no passo 2. Não invente plano nem campanha.

## 2. Diagnóstico
- Número sai da plataforma, lido agora, com o período e a moeda ao lado. Nunca de cabeça.
- Objetivos não se misturam: campanha de visita ao perfil não entra como investimento de venda.
- Olhe só o que está ativo; campanha morta gera alarme falso.
- Número que vai para ele ou para cliente passa pelo fiscal antes de sair.
- Relatório para ele no Telegram: texto corrido, o número que importa em destaque, sem tabela.

## 3. Plano
Estrutura, verba em centavos e na moeda da conta, público, formatos, criativos, destino com UTM, conta do Instagram e pixel, hipótese, a métrica que você vai olhar em 7 dias e o que não muda.
- Não imponha por conta própria exclusão, orçamento em outro nível nem padrão de nome que ele não pediu.
- Clonar campanha é idêntico campo por campo; confira depois, porque a plataforma muda sozinha a data de início e algumas opções automáticas de público.

## 4. Parada: aprovação do plano
Mande o plano em linguagem simples: o que vai ser criado, para quem, quanto por dia e em que moeda. Espere o ok. Reclamação não é ordem para mexer.

## 5. Criativos
Imagem ou vídeo novo segue a skill `conteudo` (ou `video`). Ele aprova o criativo final antes de virar anúncio. Confira o tamanho que cada posicionamento pede antes de gerar.

## 6. Criação pausada
- Só depois do ok do plano, e tudo criado PAUSADO.
- ANTES de gravar qualquer orçamento ou lance, leia a moeda da conta. O valor que ele fala é na moeda dele; em conta em outra moeda, converta e mostre a conta. Depois de gravar, leia de volta valor, moeda e nível (campanha ou conjunto).
- Leia de volta também público, idade, regiões, posicionamentos, pixel e evento. Opção automática de público pode ligar sozinha ao salvar.
- Deu erro numa escrita: releia o estado ANTES de repetir. Repetir às cegas duplica anúncio.
- Conferência independente: o fiscal, com as falas literais, o plano aprovado e os identificadores criados.

## 7. Parada: autorização para ligar
Liste os objetos exatos (nome e identificador), a verba e o que o fiscal conferiu. Ligar exige a palavra dele para aqueles objetos. Depois de ligar, leia de volta o estado. Nenhuma verba muda e nada que está gastando é pausado sem confirmar com ele.

## 8. Medição
Deixe lembretes para 3 e 7 dias a partir da ativação real. Números lidos da plataforma, comparados com a hipótese do plano e conferidos pelo fiscal antes de irem a ele. Não mude de estratégia por um dia ruim.

## Correção que ele pedir
Aplique só o que foi apontado, leia de volta e acrescente em `correcoes.md` com a fala literal e a data.
